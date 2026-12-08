"""Black-box behavior tests for foundry iter 589: `undo --iter N`'s CLEAN recipe pins every
printed `git` as `git -C <shell-quoted absolute repo>`, so the recipe run as one `sh -e`
script gives the root-run end state from ANY cwd -- the repo root, a subdirectory, or a
directory outside the repo (OPERATOR pin 2026-12-08: `git apply` silently skips patch paths
outside the cwd, which committed a partial back-out from a subdirectory).

Every fixture is a real tmp git repo built in tmp_path; the user's global/system git config
is neutralised (GIT_CONFIG_GLOBAL=/dev/null, GIT_CONFIG_NOSYSTEM=1).
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import pathlib
import shlex
import subprocess
import sys
import tempfile

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

JSON_KEYS = {"product", "iter", "commits", "code_files", "ledger_files", "conflicts",
             "verdict", "commands", "detail"}
OLD_APPLY = ("git show --format= --binary --no-color abc | git apply -R --index"
             " --exclude=DIRECTIONS.md --exclude=PLATFORM_ROADMAP.md")
OLD_COMMIT = 'git commit -m "revert: back out foundry iter 7"'

BASE_README = "# readme\nline two\n"
BASE_M = "def f():\n    return 1\n"
BASE_D = "# D\n"


def _env():
    return dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e",
                GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e",
                GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch):
    for k, v in _env().items():
        monkeypatch.setenv(k, v)


def _g(repo, *args):
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=_env())
    assert r.returncode == 0, (args, r.stderr)
    return r.stdout


def _commit(repo, files, msg):
    for rel, text in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    _g(repo, "add", "-A")
    _g(repo, "commit", "-q", "-m", msg)
    return _g(repo, "rev-parse", "HEAD").strip()


def _init(repo):
    repo.mkdir(parents=True)
    _g(repo, "init", "-q")


def _setup(cfg_dir, repo):
    cfg_dir.mkdir(parents=True, exist_ok=True)
    data = {
        "name": "demo",
        "repo": str(repo),
        "allowed_push_repo": "demo",
        "vision": str(cfg_dir / "VISION.md"),
        "work_root": str(cfg_dir / "work"),
    }
    cfgp = cfg_dir / "config.json"
    cfgp.write_text(json.dumps(data))
    return cfgp


def _run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = foundry.main(argv)
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def _undo(cfgp, n, *extra):
    return _run(["undo", "--config", str(cfgp), "--iter", str(n), *extra])


def _recipe(out):
    lines = out.splitlines()
    vi = [i for i, l in enumerate(lines) if l.startswith("verdict: ")]
    assert len(vi) == 1, out
    return [l[2:] for l in lines[vi[0] + 1:] if l.startswith("  ") and l.strip()]


def _clone(src, dst):
    r = subprocess.run(["git", "clone", "-q", str(src), str(dst)], capture_output=True,
                       text=True, env=_env())
    assert r.returncode == 0, r.stderr
    return dst


def _run_script(cwd, cmds, script_dir, name="recipe.sh"):
    script = script_dir / name
    script.write_text("".join(c + "\n" for c in cmds))
    return subprocess.run(["sh", "-e", str(script)], cwd=cwd, capture_output=True,
                          text=True, env=_env())


def _run_lines(cwd, cmds):
    return [subprocess.run(["sh", "-c", c], cwd=cwd, capture_output=True, text=True,
                           env=_env()).returncode for c in cmds]


def _blob(repo, rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=repo, capture_output=True,
                       env=_env())
    assert r.returncode == 0, r.stderr
    return r.stdout


def _q(repo):
    return shlex.quote(os.path.abspath(os.fspath(repo)))


def _pin(line, repo):
    return line.replace("git ", f"git -C {_q(repo)} ")


def _plan_in(cfg_dir, clone, n):
    code, out, err = _undo(_setup(cfg_dir, clone), n)
    assert code == 0, out + err
    assert "verdict: CLEAN" in out, out
    return _recipe(out)


def _split_repo(tmp_path):
    """Iteration 7 touches README.md (root), src/m.py (subdir) and the ledger."""
    repo = tmp_path / "repo"
    _init(repo)
    base = _commit(repo, {"README.md": BASE_README, "src/m.py": BASE_M,
                          "DIRECTIONS.md": BASE_D}, "base")
    head = _commit(repo, {"README.md": "# readme\nline TWO changed\n",
                          "src/m.py": "def f():\n    return 2\n",
                          "DIRECTIONS.md": BASE_D + "- row 7\n"},
                   "feat: split change (foundry iter 7)")
    return repo, base, head


# ---------------------------------------------------------------- behavior 1
def test_b1_no_repo_is_byte_identical_to_previous_shape():
    got = foundry.undo_commands([("abc", "s")], ["PLATFORM_ROADMAP.md", "DIRECTIONS.md"], 7)
    assert got == (OLD_APPLY, OLD_COMMIT)
    assert "-C" not in got[0] and "-C" not in got[1]


def test_b1_repo_none_explicit_equals_default():
    a = foundry.undo_commands([("abc", "s")], ["DIRECTIONS.md"], 7)
    b = foundry.undo_commands([("abc", "s")], ["DIRECTIONS.md"], 7, repo=None)
    assert a == b


# ---------------------------------------------------------------- behavior 2
def test_b2_spec_example_exact(tmp_path):
    r = str(tmp_path / "plainrepo")
    got = foundry.undo_commands([("abc", "s")], ["PLATFORM_ROADMAP.md", "DIRECTIONS.md"], 7,
                                repo=r)
    assert got == (
        f"git -C {r} show --format= --binary --no-color abc | git -C {r} apply -R --index"
        " --exclude=DIRECTIONS.md --exclude=PLATFORM_ROADMAP.md",
        f'git -C {r} commit -m "revert: back out foundry iter 7"')


@pytest.mark.parametrize("commits", [[("a1", "x")], [("b2", "y"), ("a1", "x")],
                                     [("c3", "z"), ("b2", "y"), ("a1", "x")]])
@pytest.mark.parametrize("ledger", [(), ("DIRECTIONS.md",), ("DIRECTIONS.md", "R.md")])
def test_b2_general_rule_and_token_counts(tmp_path, commits, ledger):
    r = tmp_path / "r"
    base = foundry.undo_commands(commits, ledger, 4)
    got = foundry.undo_commands(commits, ledger, 4, repo=r)
    assert len(got) == len(base) == len(commits) + 1
    for b, g in zip(base, got):
        assert g == _pin(b, r)
    for line in got[:-1]:
        assert line.count("git -C ") == 2
        assert line.count("git ") == 2
    assert got[-1].count("git -C ") == 1 and got[-1].count("git ") == 1


def test_b2_keyword_only():
    with pytest.raises(TypeError):
        foundry.undo_commands([("abc", "s")], ["DIRECTIONS.md"], 7, "/x")  # noqa


# ---------------------------------------------------------------- behavior 3
def test_b3_space_in_path_single_quoted(tmp_path):
    r = tmp_path / "my repo"
    got = foundry.undo_commands([("abc", "s")], ["DIRECTIONS.md"], 7, repo=r)
    absr = os.path.abspath(str(r))
    assert f"git -C '{absr}' " in got[0]
    left, right = got[0].split(" | ")
    for half in (left, right):
        toks = shlex.split(half)
        assert toks[0] == "git" and toks[1] == "-C" and toks[2] == absr
    toks = shlex.split(got[1])
    assert toks[:3] == ["git", "-C", absr]


def test_b3_relative_repo_printed_absolute(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    got = foundry.undo_commands([("abc", "s")], ["DIRECTIONS.md"], 7, repo="rel")
    want = os.path.abspath("rel")
    assert os.path.isabs(want)
    for line in got:
        assert f"git -C {shlex.quote(want)} " in line
        assert "git -C rel " not in line


# ---------------------------------------------------------------- behavior 4
def test_b4_cli_clean_prints_pinned_lines_and_json_equal(tmp_path):
    repo, base, head = _split_repo(tmp_path)
    cfgp = _setup(tmp_path / "cfg", repo)
    code, out, err = _undo(cfgp, 7)
    assert code == 0, out + err
    assert "verdict: CLEAN" in out
    cmds = _recipe(out)
    want = list(foundry.undo_commands([(head, "s")], ["DIRECTIONS.md"], 7, repo=repo))
    assert cmds == want
    q = _q(repo)
    assert cmds[0].startswith(f"git -C {q} show --format= --binary --no-color {head} | "
                              f"git -C {q} apply -R --index")
    assert "--exclude=DIRECTIONS.md" in cmds[0]
    assert cmds[-1] == f'git -C {q} commit -m "revert: back out foundry iter 7"'
    assert any(l.startswith("code:") for l in out.splitlines()), out
    assert any(l.startswith("ledger kept:") for l in out.splitlines()), out
    jcode, jout, _ = _undo(cfgp, 7, "--json")
    assert jcode == 0
    doc = json.loads(jout)
    assert set(doc) == JSON_KEYS
    assert doc["verdict"] == "CLEAN"
    assert doc["commands"] == cmds


def test_b4_relative_config_repo_printed_absolute(tmp_path, monkeypatch):
    repo, base, head = _split_repo(tmp_path)
    monkeypatch.chdir(tmp_path)
    cfgp = _setup(tmp_path / "cfg", pathlib.Path("repo"))
    code, out, err = _undo(cfgp, 7)
    assert code == 0, out + err
    cmds = _recipe(out)
    absr = os.path.abspath("repo")
    assert cmds and all(f"git -C {shlex.quote(absr)} " in c for c in cmds)


def test_b4_other_verdicts_print_no_commands(tmp_path):
    repo, base, head = _split_repo(tmp_path)
    _commit(repo, {"DIRECTIONS.md": BASE_D + "- row 7\n- row 8\n"}, "docs (foundry iter 8)")
    cfgp = _setup(tmp_path / "cfg", repo)
    code, out, _ = _undo(cfgp, 99)
    assert code == 2 and "verdict: NOT-FOUND" in out
    assert "git -C" not in out
    code, out, _ = _undo(cfgp, 8)
    assert code == 2 and "verdict: NOTHING" in out
    assert "git -C" not in out
    _commit(repo, {"src/m.py": "def f():\n    return 3\n"}, "feat: same line")
    code, out, _ = _undo(cfgp, 7)
    assert code == 1 and "verdict: CONFLICT" in out
    assert "git -C" not in out
    for n, want in ((7, 1), (8, 2), (99, 2)):
        jcode, jout, _ = _undo(cfgp, n, "--json")
        assert jcode == want
        doc = json.loads(jout)
        assert set(doc) == JSON_KEYS
        assert doc["commands"] == []


# ---------------------------------------------------------------- behavior 5
def _end_state(clone, base, head):
    assert not (clone / ".git" / "REVERT_HEAD").exists()
    assert _g(clone, "status", "--porcelain") == ""
    assert _g(clone, "rev-list", "--count", "HEAD").strip() == "3"
    assert _g(clone, "log", "-1", "--format=%s").strip() == "revert: back out foundry iter 7"
    assert _g(clone, "rev-parse", "HEAD^").strip() == head
    assert (clone / "README.md").read_bytes() == _blob(clone, base, "README.md")
    assert (clone / "src" / "m.py").read_bytes() == _blob(clone, base, "src/m.py")
    assert (clone / "DIRECTIONS.md").read_bytes() == _blob(clone, head, "DIRECTIONS.md")
    return _g(clone, "rev-parse", "HEAD^{tree}").strip()


def _run_at(tmp_path, repo, base, head, where):
    clone = _clone(repo, tmp_path / f"clone-{where}")
    cmds = _plan_in(tmp_path / f"cfg-{where}", clone, 7)
    outside = tmp_path / "outside"
    outside.mkdir(exist_ok=True)
    cwd = {"root": clone, "subdir": clone / "src", "outside": outside}[where]
    r = _run_script(cwd, cmds, tmp_path, name=f"recipe-{where}.sh")
    assert r.returncode == 0, (where, r.stdout + r.stderr)
    return _end_state(clone, base, head)


def test_b5_root_run(tmp_path):
    repo, base, head = _split_repo(tmp_path)
    assert _run_at(tmp_path, repo, base, head, "root")


@pytest.mark.parametrize("where", ["subdir", "outside"])
def test_b5_non_root_run_equals_root(tmp_path, where):
    repo, base, head = _split_repo(tmp_path)
    root_tree = _run_at(tmp_path, repo, base, head, "root")
    assert _run_at(tmp_path, repo, base, head, where) == root_tree


def test_b5_space_path_from_subdir(tmp_path):
    repo, base, head = _split_repo(tmp_path)
    clone = _clone(repo, tmp_path / "my repo")
    cmds = _plan_in(tmp_path / "cfg", clone, 7)
    assert f"'{os.path.abspath(str(clone))}'" in cmds[0]
    r = _run_script(clone / "src", cmds, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    _end_state(clone, base, head)


# ---------------------------------------------------------------- behavior 6
def test_b6_root_end_state_matches_unpinned_recipe(tmp_path):
    repo, base, head = _split_repo(tmp_path)
    new = _clone(repo, tmp_path / "new")
    cmds = _plan_in(tmp_path / "cfg-new", new, 7)
    r = _run_script(new, cmds, tmp_path, name="new.sh")
    assert r.returncode == 0, r.stdout + r.stderr
    new_tree = _end_state(new, base, head)

    old = _clone(repo, tmp_path / "old")
    old_cmds = foundry.undo_commands([(head, "s")], ["DIRECTIONS.md"], 7)
    assert all("-C" not in c for c in old_cmds)
    r = _run_script(old, list(old_cmds), tmp_path, name="old.sh")
    assert r.returncode == 0, r.stdout + r.stderr
    assert _end_state(old, base, head) == new_tree


# ---------------------------------------------------------------- behavior 7
BASE_A = "one\ntwo\nthree\n"
BASE_B = "b1\nb2\n"


def _older_ship_repo(tmp_path):
    repo = tmp_path / "repo"
    _init(repo)
    _commit(repo, {"pkg/a.py": BASE_A, "DIRECTIONS.md": "# D\n", "b.py": BASE_B}, "base")
    _commit(repo, {"pkg/a.py": "one\nTWO\nthree\n", "README.md": "readme\n",
                   "DIRECTIONS.md": "# D\n- row 2\n"}, "feat: x (foundry iter 2)")
    head = _commit(repo, {"DIRECTIONS.md": "# D\n- row 2\n- row 3\n", "b.py": "b1\nB2-new\n"},
                   "feat: y (foundry iter 3)")
    return repo, head


def _older_end(clone, head):
    assert not (clone / ".git" / "REVERT_HEAD").exists()
    assert _g(clone, "status", "--porcelain") == ""
    assert (clone / "pkg" / "a.py").read_bytes() == BASE_A.encode()
    assert not (clone / "README.md").exists()
    assert (clone / "DIRECTIONS.md").read_bytes() == _blob(clone, head, "DIRECTIONS.md")
    assert (clone / "b.py").read_bytes() == _blob(clone, head, "b.py")
    assert _g(clone, "rev-parse", "HEAD^").strip() == head
    assert _g(clone, "log", "-1", "--format=%s").strip() == "revert: back out foundry iter 2"
    return _g(clone, "rev-parse", "HEAD^{tree}").strip()


@pytest.mark.parametrize("mode", ["lines", "script"])
def test_b7_older_ship_root_and_subdir_same_end(tmp_path, mode):
    repo, head = _older_ship_repo(tmp_path)
    trees = []
    for where in ("root", "subdir"):
        clone = _clone(repo, tmp_path / f"{mode}-{where}")
        cmds = _plan_in(tmp_path / f"cfg-{mode}-{where}", clone, 2)
        cwd = clone if where == "root" else clone / "pkg"
        if mode == "lines":
            assert _run_lines(cwd, cmds) == [0] * len(cmds)
        else:
            r = _run_script(cwd, cmds, tmp_path, name=f"{mode}-{where}.sh")
            assert r.returncode == 0, r.stdout + r.stderr
        trees.append(_older_end(clone, head))
    assert trees[0] == trees[1]


# ---------------------------------------------------------------- behavior 8
def _undo_temps():
    return {p for p in os.listdir(tempfile.gettempdir()) if p.startswith("foundry-undo-")}


def _snap(repo):
    return (_g(repo, "rev-parse", "HEAD"), _g(repo, "write-tree"),
            _g(repo, "status", "--porcelain"))


def test_b8_planner_writes_nothing(tmp_path, monkeypatch):
    # a private temp dir, so parallel xdist workers' own undo temps cannot race the census
    private = tmp_path / "tmpdir"
    private.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(private))
    repo, base, head = _split_repo(tmp_path)
    cfg_dir = tmp_path / "cfg"
    cfgp = _setup(cfg_dir, repo)
    temps = _undo_temps()
    before = _snap(repo)
    code, out, _ = _undo(cfgp, 7)
    assert code == 0 and "verdict: CLEAN" in out
    code, out, _ = _undo(cfgp, 7, "--json")
    assert code == 0
    assert _snap(repo) == before
    assert not (cfg_dir / "work").exists()
    _commit(repo, {"src/m.py": "def f():\n    return 3\n"}, "feat: same line")
    before = _snap(repo)
    code, out, _ = _undo(cfgp, 7)
    assert code == 1 and "verdict: CONFLICT" in out
    assert _snap(repo) == before
    assert not (cfg_dir / "work").exists()
    assert _undo_temps() <= temps
    assert not any(p.startswith("foundry-undo-") for p in os.listdir(private))


# ---------------------------------------------------------------- behavior 9
@pytest.mark.parametrize("whole_recipe", [False, True])
def test_b9_bad_sha_fails_closed_from_subdir(tmp_path, whole_recipe):
    repo = tmp_path / "repo"
    _init(repo)
    head = _commit(repo, {"README.md": BASE_README, "src/m.py": BASE_M,
                          "DIRECTIONS.md": BASE_D}, "base")
    cmds = foundry.undo_commands([("0" * 40, "ghost")], ["DIRECTIONS.md"], 9, repo=repo)
    run = list(cmds) if whole_recipe else [cmds[0]]
    r = _run_script(repo / "src", run, tmp_path)
    assert r.returncode != 0
    assert _g(repo, "rev-parse", "HEAD").strip() == head
    assert _g(repo, "status", "--porcelain") == ""
    assert _g(repo, "rev-list", "--count", "HEAD").strip() == "1"
