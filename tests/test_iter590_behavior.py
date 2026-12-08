"""Black-box behavior tests for foundry iter 590: re-land of the cwd-proof `undo` CLEAN
recipe (every printed `git` is `git -C <shell-quoted absolute repo>`) plus the flake fix
that reverted iter 589: the `foundry-undo-*` temp census in test_iter588 b7 / test_iter589 b8
must read a PRIVATE `tempfile.tempdir`, never the global temp dir other xdist workers'
`undo` runs write to.

Every git fixture is a real tmp repo built in tmp_path; the user's git config is neutralised.
"""
from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import pathlib
import shlex
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

THIS_ITER = 590
TESTS = ROOT / "tests"
ROADMAP = ROOT / "PLATFORM_ROADMAP.md"
ARCHIVE = ROOT / "PLATFORM_ROADMAP_ARCHIVE.md"
JSON_KEYS = {"product", "iter", "commits", "code_files", "ledger_files", "conflicts",
             "verdict", "commands", "detail"}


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


def _repo(tmp_path):
    """Iteration 5 changes README.md (root), src/m.py (subdir) and the ledger DIRECTIONS.md."""
    repo = tmp_path / "origin"
    repo.mkdir()
    _g(repo, "init", "-q")
    base = _commit(repo, {"README.md": "hello\nworld\n", "src/m.py": "X = 1\n",
                          "DIRECTIONS.md": "# D\n"}, "base")
    head = _commit(repo, {"README.md": "hello\nWORLD\n", "src/m.py": "X = 2\n",
                          "DIRECTIONS.md": "# D\n- row 5\n"}, "feat: w (foundry iter 5)")
    return repo, base, head


def _cfg(cfg_dir, repo):
    cfg_dir.mkdir(parents=True, exist_ok=True)
    p = cfg_dir / "config.json"
    p.write_text(json.dumps({"name": "demo", "repo": str(repo), "allowed_push_repo": "demo",
                             "vision": str(cfg_dir / "VISION.md"),
                             "work_root": str(cfg_dir / "work")}))
    return p


def _undo(cfgp, n, *extra):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = foundry.main(["undo", "--config", str(cfgp), "--iter", str(n), *extra])
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def _recipe(out):
    lines = out.splitlines()
    vi = [i for i, l in enumerate(lines) if l.startswith("verdict: ")]
    assert len(vi) == 1, out
    return [l[2:] for l in lines[vi[0] + 1:] if l.startswith("  ") and l.strip()]


def _sh_e(cwd, cmds, script):
    script.write_text("".join(c + "\n" for c in cmds))
    return subprocess.run(["sh", "-e", str(script)], cwd=cwd, capture_output=True,
                          text=True, env=_env())


# ---------------------------------------------------------------- behavior 1
def test_b1_repo_none_exact_previous_tuple():
    got = foundry.undo_commands([("abc", "s")], ["PLATFORM_ROADMAP.md", "DIRECTIONS.md"], 7)
    assert got == (
        "git show --format= --binary --no-color abc | git apply -R --index"
        " --exclude=DIRECTIONS.md --exclude=PLATFORM_ROADMAP.md",
        'git commit -m "revert: back out foundry iter 7"')


# ---------------------------------------------------------------- behaviors 2 + 3
@pytest.mark.parametrize("name", ["plain", "with space"])
def test_b2_b3_pinned_lines_follow_rule(tmp_path, name):
    r = tmp_path / name
    q = shlex.quote(os.path.abspath(str(r)))
    commits = [("b2", "y"), ("a1", "x")]
    base = foundry.undo_commands(commits, ["DIRECTIONS.md"], 3)
    got = foundry.undo_commands(commits, ["DIRECTIONS.md"], 3, repo=str(r))
    assert list(got) == [b.replace("git ", f"git -C {q} ") for b in base]
    assert [l.count("git -C ") for l in got] == [2, 2, 1]
    for line in got:
        for half in line.split(" | "):
            assert shlex.split(half)[:3] == ["git", "-C", os.path.abspath(str(r))]


def test_b3_relative_repo_absolute(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    got = foundry.undo_commands([("abc", "s")], (), 1, repo="sub")
    for line in got:
        assert f"git -C {shlex.quote(str(tmp_path / 'sub'))} " in line
        assert "-C sub " not in line


# ---------------------------------------------------------------- behavior 4
def test_b4_cli_clean_pinned_and_json_equal_others_no_commands(tmp_path):
    repo, base, head = _repo(tmp_path)
    cfgp = _cfg(tmp_path / "cfg", repo)
    code, out, err = _undo(cfgp, 5)
    assert code == 0 and "verdict: CLEAN" in out, out + err
    cmds = _recipe(out)
    q = shlex.quote(os.path.abspath(str(repo)))
    assert len(cmds) == 2
    assert cmds[0].startswith(f"git -C {q} show ") and f"| git -C {q} apply -R --index" in cmds[0]
    assert cmds[1] == f'git -C {q} commit -m "revert: back out foundry iter 5"'
    jc, jo, _ = _undo(cfgp, 5, "--json")
    doc = json.loads(jo)
    assert jc == 0 and set(doc) == JSON_KEYS and doc["commands"] == cmds
    # NOT-FOUND
    code, out, _ = _undo(cfgp, 77)
    assert code == 2 and "verdict: NOT-FOUND" in out and "git -C" not in out
    # NOTHING (ledger-only iteration)
    _commit(repo, {"DIRECTIONS.md": "# D\n- row 5\n- row 6\n"}, "docs (foundry iter 6)")
    code, out, _ = _undo(cfgp, 6)
    assert code == 2 and "verdict: NOTHING" in out and "git -C" not in out
    # CONFLICT
    _commit(repo, {"src/m.py": "X = 3\n"}, "feat: later edit")
    code, out, _ = _undo(cfgp, 5)
    assert code == 1 and "verdict: CONFLICT" in out and "git -C" not in out
    for n, want in ((5, 1), (6, 2), (77, 2)):
        jc, jo, _ = _undo(cfgp, n, "--json")
        doc = json.loads(jo)
        assert jc == want and set(doc) == JSON_KEYS and doc["commands"] == []


# ---------------------------------------------------------------- behaviors 5 + 6
def test_b5_b6_same_end_state_from_root_subdir_outside_and_old_recipe(tmp_path):
    repo, base, head = _repo(tmp_path)
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    trees = {}
    for where in ("root", "subdir", "outside", "old-root"):
        clone = tmp_path / f"c-{where}"
        _g(tmp_path, "clone", "-q", str(repo), str(clone))
        if where == "old-root":
            cmds = list(foundry.undo_commands([(head, "s")], ["DIRECTIONS.md"], 5))
        else:
            code, out, err = _undo(_cfg(tmp_path / f"cfg-{where}", clone), 5)
            assert code == 0, out + err
            cmds = _recipe(out)
        cwd = {"root": clone, "subdir": clone / "src", "outside": outside,
               "old-root": clone}[where]
        r = _sh_e(cwd, cmds, tmp_path / f"{where}.sh")
        assert r.returncode == 0, (where, r.stdout + r.stderr)
        assert _g(clone, "rev-list", "--count", "HEAD").strip() == "3", where
        assert _g(clone, "log", "-1", "--format=%s").strip() == \
            "revert: back out foundry iter 5"
        assert _g(clone, "rev-parse", "HEAD^").strip() == head
        assert _g(clone, "status", "--porcelain") == "", where
        assert (clone / "README.md").read_text() == "hello\nworld\n", where
        assert (clone / "src" / "m.py").read_text() == "X = 1\n", where
        assert (clone / "DIRECTIONS.md").read_text() == "# D\n- row 5\n", where
        trees[where] = _g(clone, "rev-parse", "HEAD^{tree}").strip()
    assert len(set(trees.values())) == 1, trees


# ---------------------------------------------------------------- behavior 8
@pytest.mark.parametrize("where", ["subdir", "outside"])
def test_b8_bad_sha_fails_closed(tmp_path, where):
    repo, base, head = _repo(tmp_path)
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    cmds = foundry.undo_commands([("0" * 40, "ghost")], ["DIRECTIONS.md"], 9, repo=repo)
    r = _sh_e(repo / "src" if where == "subdir" else outside, list(cmds), tmp_path / "bad.sh")
    assert r.returncode != 0
    assert _g(repo, "rev-parse", "HEAD").strip() == head
    assert _g(repo, "status", "--porcelain") == ""
    assert _g(repo, "rev-list", "--count", "HEAD").strip() == "2"


# ---------------------------------------------------------------- behaviors 7 + 9 (structure)
CENSUS_TARGETS = [("test_iter588_behavior.py", "test_b7_planner_writes_nothing_clean_and_conflict"),
                  ("test_iter589_behavior.py", "test_b8_planner_writes_nothing")]


def _tempdir_patch_line(fn):
    for node in ast.walk(fn):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "setattr" and len(node.args) >= 2
                and isinstance(node.args[0], ast.Name) and node.args[0].id == "tempfile"
                and isinstance(node.args[1], ast.Constant) and node.args[1].value == "tempdir"):
            return node.lineno
    return None


@pytest.mark.parametrize("fname", ["test_iter587_behavior.py", "test_iter588_behavior.py",
                                   "test_iter589_behavior.py"])
def test_b9_every_tempdir_reader_runs_under_a_private_tempdir(fname):
    tree = ast.parse((TESTS / fname).read_text(encoding="utf-8"))
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    readers = {name for name, fn in funcs.items()
               if any(isinstance(c, ast.Attribute) and c.attr == "gettempdir"
                      for c in ast.walk(fn))}
    for name, fn in funcs.items():
        if not name.startswith("test_"):
            continue
        calls = [c.lineno for c in ast.walk(fn)
                 if (isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
                     and c.func.id in readers)
                 or (isinstance(c, ast.Attribute) and c.attr == "gettempdir")]
        if calls:
            patched = _tempdir_patch_line(fn)
            assert patched is not None and patched < min(calls), \
                f"{fname}::{name} reads the temp dir without a private tempfile.tempdir first"


@pytest.mark.parametrize("fname,test", CENSUS_TARGETS)
def test_b7_census_targets_are_scoped(fname, test):
    tree = ast.parse((TESTS / fname).read_text(encoding="utf-8"))
    fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == test]
    assert len(fn) == 1, f"{fname}::{test} is missing"
    assert _tempdir_patch_line(fn[0]) is not None
    src = ast.get_source_segment((TESTS / fname).read_text(encoding="utf-8"), fn[0])
    assert "foundry-undo-" in src or "_undo_temps" in src, "the census itself was deleted"


# ---------------------------------------------------------------- behaviors 7 + 9 (race)
RACE_PLUGIN = '''
import os, uuid
AMBIENT = os.environ["UNDO_RACE_DIR"]

def _drop():
    with open(os.path.join(AMBIENT, "foundry-undo-race-%s.patch" % uuid.uuid4().hex), "w"):
        pass

def pytest_configure(config):
    import foundry
    orig = foundry.main
    def wrapped(*a, **k):
        _drop()
        return orig(*a, **k)
    foundry.main = wrapped
'''


def test_b7_b9_censuses_survive_a_simulated_parallel_undo_race(tmp_path):
    """Run the two census tests in a child pytest whose AMBIENT temp dir already holds a
    `foundry-undo-*` file and gains a new one on every `foundry.main` call -- what other
    xdist workers' undo runs do to the global temp dir. A census that read the ambient
    dir would go red; a private-tempdir census stays green."""
    ambient = tmp_path / "ambient"
    ambient.mkdir()
    (ambient / "foundry-undo-preexisting.patch").write_text("x")
    plugdir = tmp_path / "plug"
    plugdir.mkdir()
    (plugdir / "undo_race_plugin.py").write_text(RACE_PLUGIN)
    env = dict(_env(), TMPDIR=str(ambient), TEMP=str(ambient), TMP=str(ambient),
               UNDO_RACE_DIR=str(ambient),
               PYTHONPATH=os.pathsep.join([str(plugdir), str(ROOT)]))
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("PYTEST_XDIST_WORKER", None)
    ids = [f"tests/{f}::{t}" for f, t in CENSUS_TARGETS]
    r = subprocess.run([sys.executable, "-m", "pytest", "-n", "0", "-q",
                        "-p", "no:cacheprovider", "-p", "undo_race_plugin",
                        "--basetemp", str(tmp_path / "bt"), *ids],
                       cwd=ROOT, capture_output=True, text=True, env=env, timeout=300)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    assert "2 passed" in r.stdout, r.stdout[-2000:]
    raced = [p for p in os.listdir(ambient) if p.startswith("foundry-undo-race-")]
    assert len(raced) >= 4, f"the race plugin did not fire: {raced}"


# ---------------------------------------------------------------- ledger (acceptance)
def test_ledger_rows_say_590_and_no_589_row():
    idx = ROADMAP.read_text(encoding="utf-8")
    arc = ARCHIVE.read_text(encoding="utf-8")
    assert foundry.roadmap_ledger_gaps(idx, arc, (THIS_ITER,)) == []
    rows = [l for l in idx.splitlines() if l.startswith(f"- iter {THIS_ITER} ")]
    assert len(rows) == 1 and "undo" in rows[0] and len(rows[0]) <= 120
    assert len([l for l in arc.splitlines() if l.startswith(f"- **iter {THIS_ITER} ")]) == 1
    assert not [l for l in idx.splitlines() if l.startswith("- iter 589 ")]
    assert not [l for l in arc.splitlines() if l.startswith("- **iter 589 ")]


def test_import_ok():
    r = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
