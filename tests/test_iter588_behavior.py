"""Black-box behavior tests for foundry iter 588: `undo --iter N`'s CLEAN recipe is one
`git show --format= --binary --no-color <sha> | git apply -R --index --exclude=<ledger>...`
line per commit (newest first) plus one `git commit` line, and every printed line exits 0
-- in order one by one AND as one `sh -e` script -- including for an OLDER ship whose
ledger files later iterations appended to (OPERATOR pin 2026-12-07).

The recipe is EXECUTED in real tmp git repos (built in tmp_path; nothing asserts on the
ambient repo -- OPERATOR 08-11). The user's global/system git config is neutralised so a
machine setting (diff.noprefix, commit.gpgsign, ...) cannot colour the result.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import pathlib
import re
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
COMMIT_LINE = 'git commit -m "revert: back out foundry iter {n}"'
APPLY_PREFIX = "git show --format= --binary --no-color {sha} | git apply -R --index"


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
    repo.mkdir()
    _g(repo, "init", "-q")


def _setup(tmp_path, repo):
    data = {
        "name": "demo",
        "repo": str(repo),
        "allowed_push_repo": "demo",
        "vision": str(tmp_path / "VISION.md"),
        "work_root": str(tmp_path / "work"),
    }
    cfgp = tmp_path / "config.json"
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
    """The two-space-indented command lines after the single `verdict:` line."""
    lines = out.splitlines()
    vi = [i for i, l in enumerate(lines) if l.startswith("verdict: ")]
    assert len(vi) == 1, out
    return [l[2:] for l in lines[vi[0] + 1:] if l.startswith("  ") and l.strip()]


def _clone(src, dst):
    r = subprocess.run(["git", "clone", "-q", str(src), str(dst)], capture_output=True,
                       text=True, env=_env())
    assert r.returncode == 0, r.stderr
    return dst


def _run_lines(repo, cmds):
    return [subprocess.run(["sh", "-c", c], cwd=repo, capture_output=True, text=True,
                           env=_env()).returncode for c in cmds]


def _run_script(repo, cmds, tmp_path, name="recipe.sh"):
    script = tmp_path / name
    script.write_text("".join(c + "\n" for c in cmds))
    return subprocess.run(["sh", "-e", str(script)], cwd=repo, capture_output=True,
                          text=True, env=_env())


def _blob(repo, rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=repo, capture_output=True,
                       env=_env())
    assert r.returncode == 0, r.stderr
    return r.stdout


def _pinned(template, repo):
    """`template` with every `git ` token pinned as `git -C <abs repo> ` (iter 589)."""
    return template.replace("git ", f"git -C {shlex.quote(os.path.abspath(os.fspath(repo)))} ")


def _plan_in(tmp_path, clone, n):
    """Run `undo` against the CLONE the recipe will execute in: since iter 589
    the recipe names its repo, so planning on the original would act on it."""
    cfg_dir = tmp_path / f"{clone.name}-cfg"
    cfg_dir.mkdir()
    code, out, err = _undo(_setup(cfg_dir, clone), n)
    assert code == 0, out + err
    assert "verdict: CLEAN" in out
    return _recipe(out)


def _assert_clean_end(repo):
    assert not (repo / ".git" / "REVERT_HEAD").exists()
    assert _g(repo, "status", "--porcelain") == ""


# ---------------------------------------------------------------- behavior 1
def test_b1_spec_example_exact():
    got = foundry.undo_commands([("abc", "s")], ["PLATFORM_ROADMAP.md", "DIRECTIONS.md"], 7)
    assert got == (
        "git show --format= --binary --no-color abc | git apply -R --index"
        " --exclude=DIRECTIONS.md --exclude=PLATFORM_ROADMAP.md",
        'git commit -m "revert: back out foundry iter 7"')


def test_b1_no_ledger_no_exclude():
    got = foundry.undo_commands([("abc", "s")], (), 7)
    assert got == ("git show --format= --binary --no-color abc | git apply -R --index",
                   COMMIT_LINE.format(n=7))
    assert "--exclude" not in got[0]


def test_b1_order_len_quote_and_purity():
    commits = [("bbb", "newest"), ("aaa", "older")]
    ledger = ["z dir/R.md", "A_ARCHIVE.md"]
    snap = (list(commits), list(ledger))
    got = foundry.undo_commands(commits, ledger, 12)
    assert isinstance(got, tuple) and len(got) == len(commits) + 1
    assert all(isinstance(c, str) for c in got)
    tail = "".join(f" --exclude={shlex.quote(p)}" for p in sorted(ledger))
    assert got[0] == APPLY_PREFIX.format(sha="bbb") + tail
    assert got[1] == APPLY_PREFIX.format(sha="aaa") + tail
    assert got[2] == COMMIT_LINE.format(n=12)
    assert "--exclude='z dir/R.md'" in got[0]
    assert (list(commits), list(ledger)) == snap, "inputs mutated"
    assert foundry.undo_commands(commits, ledger, 12) == got


# ---------------------------------------------------------------- behavior 2
@pytest.mark.parametrize("commits", [[("a1", "x")], [("b2", "y"), ("a1", "x")]])
@pytest.mark.parametrize("ledger", [(), ("DIRECTIONS.md",),
                                    ("DIRECTIONS.md", "R.md", "R_ARCHIVE.md")])
def test_b2_no_revert_no_checkout(commits, ledger):
    got = foundry.undo_commands(commits, ledger, 3)
    assert len(got) == len(commits) + 1
    for c in got:
        assert "git revert" not in c and "git checkout" not in c


# ---------------------------------------------------------------- fixtures 3/4
BASE_A = "one\ntwo\nthree\n"
BASE_B = "b1\nb2\n"


def _older_ship_repo(tmp_path):
    repo = tmp_path / "repo"
    _init(repo)
    _commit(repo, {"a.py": BASE_A, "DIRECTIONS.md": "# D\n", "b.py": BASE_B}, "base")
    _commit(repo, {"a.py": "one\nTWO\nthree\n", "DIRECTIONS.md": "# D\n- row 2\n"},
            "feat: x (foundry iter 2)")
    _commit(repo, {"DIRECTIONS.md": "# D\n- row 2\n- row 3\n", "b.py": "b1\nB2-new\n"},
            "feat: y (foundry iter 3)")
    return repo


# ---------------------------------------------------------------- behavior 3
def test_b3_older_ship_each_line_exit0_and_sh_e_end_state(tmp_path):
    repo = _older_ship_repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    head = _g(repo, "rev-parse", "HEAD").strip()
    code, out, err = _undo(cfgp, 2)
    assert code == 0, out + err
    assert "verdict: CLEAN" in out

    line_copy = _clone(repo, tmp_path / "lines")
    cmds = _plan_in(tmp_path, line_copy, 2)
    assert _run_lines(line_copy, cmds) == [0] * len(cmds)
    _assert_clean_end(line_copy)
    assert (line_copy / "a.py").read_text() == BASE_A

    sh_copy = _clone(repo, tmp_path / "sh")
    cmds = _plan_in(tmp_path, sh_copy, 2)
    r = _run_script(sh_copy, cmds, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    _assert_clean_end(sh_copy)
    assert (sh_copy / "a.py").read_bytes() == BASE_A.encode()
    assert (sh_copy / "DIRECTIONS.md").read_bytes() == _blob(sh_copy, head, "DIRECTIONS.md")
    assert (sh_copy / "b.py").read_bytes() == _blob(sh_copy, head, "b.py")
    assert _g(sh_copy, "log", "-1", "--format=%s").strip() == "revert: back out foundry iter 2"
    assert _g(sh_copy, "rev-parse", "HEAD^").strip() == head
    assert len(cmds) == 2 and cmds[-1] == _pinned(COMMIT_LINE.format(n=2), sh_copy)
    # the planner's own repo was never touched
    assert _g(repo, "rev-parse", "HEAD").strip() == head
    assert _g(repo, "status", "--porcelain") == ""


# ---------------------------------------------------------------- behavior 4
def test_b4_newest_ship_sh_e(tmp_path):
    repo = _older_ship_repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    head = _g(repo, "rev-parse", "HEAD").strip()
    code, out, err = _undo(cfgp, 3)
    assert code == 0, out + err
    assert "verdict: CLEAN" in out
    sh_copy = _clone(repo, tmp_path / "sh")
    cmds = _plan_in(tmp_path, sh_copy, 3)
    r = _run_script(sh_copy, cmds, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    _assert_clean_end(sh_copy)
    assert (sh_copy / "b.py").read_bytes() == BASE_B.encode()
    assert (sh_copy / "DIRECTIONS.md").read_bytes() == _blob(sh_copy, head, "DIRECTIONS.md")
    assert (sh_copy / "a.py").read_bytes() == _blob(sh_copy, head, "a.py")
    assert _g(sh_copy, "log", "-1", "--format=%s").strip() == "revert: back out foundry iter 3"


# ---------------------------------------------------------------- behavior 5
def test_b5_multi_commit_iteration(tmp_path):
    repo = tmp_path / "repo"
    _init(repo)
    _commit(repo, {"a.py": BASE_A, "c.py": "c1\nc2\n", "DIRECTIONS.md": "# D\n"}, "base")
    k1 = _commit(repo, {"a.py": "one\nTWO\nthree\n"}, "feat: k part 1 (foundry iter 5)")
    k2 = _commit(repo, {"c.py": "c1\nC2\n", "DIRECTIONS.md": "# D\n- row 5\n"},
                 "feat: k part 2 (foundry iter 5)")
    head = _commit(repo, {"DIRECTIONS.md": "# D\n- row 5\n- row 6\n"}, "docs: later (foundry iter 6)")
    cfgp = _setup(tmp_path, repo)
    code, out, err = _undo(cfgp, 5)
    assert code == 0, out + err
    assert "verdict: CLEAN" in out
    sh_copy = _clone(repo, tmp_path / "sh")
    cmds = _plan_in(tmp_path, sh_copy, 5)
    r = _run_script(sh_copy, cmds, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    _assert_clean_end(sh_copy)
    assert (sh_copy / "a.py").read_bytes() == BASE_A.encode()
    assert (sh_copy / "c.py").read_bytes() == b"c1\nc2\n"
    assert (sh_copy / "DIRECTIONS.md").read_bytes() == _blob(sh_copy, head, "DIRECTIONS.md")
    assert _g(sh_copy, "rev-parse", "HEAD^").strip() == head
    assert len(cmds) == 3
    assert cmds[0].startswith(_pinned(APPLY_PREFIX.format(sha=k2), sh_copy))
    assert cmds[1].startswith(_pinned(APPLY_PREFIX.format(sha=k1), sh_copy))
    assert cmds[2] == _pinned(COMMIT_LINE.format(n=5), sh_copy)


# ---------------------------------------------------------------- behavior 6
@pytest.mark.parametrize("whole_recipe", [False, True])
def test_b6_bad_sha_fails_closed(tmp_path, whole_recipe):
    repo = tmp_path / "repo"
    _init(repo)
    head = _commit(repo, {"a.py": BASE_A, "DIRECTIONS.md": "# D\n"}, "base")
    cmds = foundry.undo_commands([("0" * 40, "ghost")], ["DIRECTIONS.md"], 9)
    run = list(cmds) if whole_recipe else [cmds[0]]
    r = _run_script(repo, run, tmp_path)
    assert r.returncode != 0
    assert _g(repo, "rev-parse", "HEAD").strip() == head
    assert _g(repo, "status", "--porcelain") == ""
    assert _g(repo, "rev-list", "--count", "HEAD").strip() == "1"


# ---------------------------------------------------------------- behavior 7
def _undo_temps():
    return {p for p in os.listdir(tempfile.gettempdir()) if p.startswith("foundry-undo-")}


def _full_snapshot(repo):
    return (_g(repo, "rev-parse", "HEAD"), _g(repo, "write-tree"),
            _g(repo, "status", "--porcelain"))


def test_b7_planner_writes_nothing_clean_and_conflict(tmp_path, monkeypatch):
    # iter 590: census a PRIVATE tempdir, not the global one other xdist
    # workers' undo runs write to (the race that reverted iter 589).
    private = tmp_path / "tmpdir"
    private.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(private))
    repo = _older_ship_repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    temps = _undo_temps()
    assert temps == set()
    before = _full_snapshot(repo)
    code, out, _ = _undo(cfgp, 2)
    assert code == 0 and "verdict: CLEAN" in out
    code, out, _ = _undo(cfgp, 2, "--json")
    assert code == 0
    assert _full_snapshot(repo) == before
    assert not (tmp_path / "work").exists()
    _commit(repo, {"a.py": "one\nTWO-again\nthree\n"}, "feat: same lines")
    before = _full_snapshot(repo)
    code, out, _ = _undo(cfgp, 2)
    assert code == 1 and "verdict: CONFLICT" in out
    assert _full_snapshot(repo) == before
    assert not (tmp_path / "work").exists()
    assert _undo_temps() == set()


# ---------------------------------------------------------------- behavior 8
def test_b8_other_verdicts_unchanged(tmp_path):
    repo = _older_ship_repo(tmp_path)
    _commit(repo, {"DIRECTIONS.md": "# D\n- row 2\n- row 3\n- row 4\n"}, "docs (foundry iter 4)")
    cfgp = _setup(tmp_path, repo)
    cfg = foundry.read_config(str(cfgp))
    code, out, _ = _undo(cfgp, 99)
    assert code == 2 and "verdict: NOT-FOUND" in out
    code, out, _ = _undo(cfgp, 4)
    assert code == 2 and "verdict: NOTHING" in out
    for n in (99, 4):
        assert foundry.gather_undo_plan(cfg, n).commands == ()
    _commit(repo, {"a.py": "one\nTWO-again\nthree\n"}, "feat: same lines")
    code, out, _ = _undo(cfgp, 2)
    assert code == 1 and "verdict: CONFLICT" in out
    assert "  a.py" in out.splitlines()
    assert not any("git apply -R --index" in l for l in out.splitlines())
    assert foundry.gather_undo_plan(cfg, 2).commands == ()
    for n, want in ((2, 1), (4, 2), (99, 2), (3, 0)):
        code, out, _ = _undo(cfgp, n, "--json")
        assert code == want
        doc = json.loads(out)
        assert set(doc) == JSON_KEYS
        if want:
            assert doc["commands"] == []


def test_b8_json_commands_equal_text_lines(tmp_path):
    repo = _older_ship_repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    for n in (2, 3):
        code, out, _ = _undo(cfgp, n)
        assert code == 0
        jcode, jout, _ = _undo(cfgp, n, "--json")
        assert jcode == 0
        doc = json.loads(jout)
        assert doc["verdict"] == "CLEAN"
        assert doc["commands"] == _recipe(out)
        assert len(doc["commands"]) == 2


def test_b8_reverse_check_flags_unchanged(tmp_path, monkeypatch):
    repo = _older_ship_repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    real = foundry.run_cmd
    calls = []

    def spy(args, *a, **kw):
        calls.append(list(args))
        return real(args, *a, **kw)

    monkeypatch.setattr(foundry, "run_cmd", spy)
    code, out, _ = _undo(cfgp, 2)
    assert code == 0
    applies = [c for c in calls if len(c) > 1 and c[0] == "git" and c[1] == "apply"]
    assert applies, calls
    for c in applies:
        assert c[2:4] == ["-R", "--check"], c
        assert "--exclude=DIRECTIONS.md" in c
        assert "--index" not in c


# ---------------------------------------------------------------- behavior 9
def _readme_72():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    m = re.search(r"^# 72\. .*?(?=^# \d+\. |\Z)", text, re.S | re.M)
    assert m, "README has no '# 72.' section"
    return m.group(0)


def test_b9_readme_72():
    sec = _readme_72()
    assert "git revert --no-commit" not in sec
    assert "git checkout HEAD --" not in sec
    assert "git apply -R --index" in sec
    assert "sh -e" in sec
