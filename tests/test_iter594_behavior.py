"""Black-box behavior tests for foundry iter 594: `foundry undo --iter N` reads verdict
DIRTY (exit 2, the dirty tracked paths listed, no commands) whenever a TRACKED file in the
repo has an uncommitted change, staged or not -- so it never prints a recipe whose
`git commit` would sweep unrelated work into the back-out. Untracked files never count.

Offline by default: the module-level `foundry.run_cmd` seam is scripted by monkeypatch and
every config is built in tmp_path. The real-git behaviors build their own tmp repos (no
assertion on the ambient repo -- OPERATOR 08-11) with the user's git config neutralised.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

SHA_A = "a" * 40
SHA_B = "b" * 40
SHA_C = "c" * 40
STATUS_ARGV = ["git", "--no-optional-locks", "status", "--porcelain",
               "--untracked-files=no"]
JSON_KEYS = {"product", "iter", "commits", "code_files", "ledger_files", "conflicts",
             "verdict", "commands", "detail"}


def _diff(*paths):
    return "".join(f"diff --git a/{p} b/{p}\n--- a/{p}\n+++ b/{p}\n@@ -1 +1 @@\n-old\n+new\n"
                   for p in paths)


def _setup(tmp_path, repo=None):
    data = {
        "name": "demo",
        "repo": str(repo if repo is not None else tmp_path / "repo"),
        "allowed_push_repo": "demo",
        "vision": str(tmp_path / "VISION.md"),
        "work_root": str(tmp_path / "work"),
    }
    cfgp = tmp_path / "config.json"
    cfgp.write_text(json.dumps(data))
    return cfgp


def _cfg(tmp_path):
    return foundry.read_config(str(_setup(tmp_path)))


class FakeGit:
    """Scripted run_cmd: log lines, per-sha shows, a scripted `git status` answer."""

    def __init__(self, log_lines=(), shows=None, status=(True, ""), applies=None,
                 log_ok=True, show_ok=True):
        self.log_lines = list(log_lines)
        self.shows = dict(shows or {})
        self.status = status
        self.applies = dict(applies or {})
        self.log_ok = log_ok
        self.show_ok = show_ok
        self.calls = []

    def __call__(self, args, cwd=None, timeout=600):
        args = list(args)
        self.calls.append((args, cwd))
        sub = next((a for a in args[1:] if not a.startswith("-")), "")
        if sub == "log":
            if not self.log_ok:
                return foundry.CmdResult(False, "fatal: not a git repository")
            return foundry.CmdResult(True, "".join(l + "\n" for l in self.log_lines))
        if sub == "show":
            if not self.show_ok:
                return foundry.CmdResult(False, "fatal: bad object")
            return foundry.CmdResult(True, self.shows.get(args[-1], ""))
        if sub == "status":
            return foundry.CmdResult(*self.status)
        if sub == "apply":
            files = [a for a in args[2:] if not a.startswith("-")]
            text = pathlib.Path(files[0]).read_text(encoding="utf-8") if files else ""
            ok, out = self.applies.get(text, (True, ""))
            return foundry.CmdResult(ok, out)
        return foundry.CmdResult(False, "unexpected")

    def subs(self):
        return [next((x for x in a[1:] if not x.startswith("-")), "")
                for a, _ in self.calls]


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


def _two_commit_fake(status=(True, "")):
    return FakeGit([f"{SHA_B} fix: y (foundry iter 2)", f"{SHA_C} chore: other",
                    f"{SHA_A} feat: x (foundry iter 2)"],
                   {SHA_B: _diff("b.py"), SHA_A: _diff("a.py", "DIRECTIONS.md")},
                   status=status)


# ---------------------------------------------------------------- behavior 1
def test_eb1_dirty_exit_code_and_others_unchanged():
    codes = foundry.UNDO_EXIT_CODES
    assert codes["DIRTY"] == 2
    assert codes["CLEAN"] == 0
    assert codes["CONFLICT"] == 1
    assert codes["NOT-FOUND"] == 2
    assert codes["NOTHING"] == 2


# ---------------------------------------------------------------- behavior 2
def test_eb2_spec_example():
    got = foundry.undo_dirty_paths(" M b.py\nM  a.py\nR  x.py -> y.py\n")
    assert got == ("a.py", "b.py", "y.py")


def test_eb2_sorted_unique_tuple():
    got = foundry.undo_dirty_paths("MM z.py\n M a.py\nM  z.py\nA  sub/n.py\n D gone.py\n")
    assert isinstance(got, tuple)
    assert got == ("a.py", "gone.py", "sub/n.py", "z.py")


def test_eb2_rename_yields_new_path_only():
    got = foundry.undo_dirty_paths("R  old/name.py -> new/name.py\n")
    assert got == ("new/name.py",)
    assert "old/name.py" not in got


@pytest.mark.parametrize("bad", [None, 3, 2.5, b" M a.py\n", [" M a.py"], {" M a.py": 1}])
def test_eb2_total_non_str(bad):
    assert foundry.undo_dirty_paths(bad) == ()


@pytest.mark.parametrize("text", ["", "\n", "\n\n  \n", " M\n", "M a\n", "MM\n"])
def test_eb2_empty_blank_and_short_lines(text):
    assert foundry.undo_dirty_paths(text) == ()


def test_eb2_blank_and_short_lines_skipped_amid_real_ones():
    assert foundry.undo_dirty_paths("\n M\n M a.py\n\nab\n") == ("a.py",)


def test_eb2_tolerates_warning_noise_never_raises():
    # run_cmd merges stderr; a warning line must not break the parse (most reasonable
    # reading: it is skipped or at least never hides a real path).
    got = foundry.undo_dirty_paths("warning: something odd\n M a.py\n")
    assert isinstance(got, tuple) and all(isinstance(p, str) for p in got)
    assert "a.py" in got


# ---------------------------------------------------------------- behavior 3
def test_eb3_one_status_call_exact_argv_cwd_and_order(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    fake = _two_commit_fake()
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(cfg, 2)
    assert plan.verdict == "CLEAN", plan
    status_calls = [(a, c) for a, c in fake.calls if "status" in a]
    assert len(status_calls) == 1, fake.calls
    argv, cwd = status_calls[0]
    assert argv == STATUS_ARGV
    assert str(cwd) == str(cfg.repo)
    assert fake.subs() == ["log", "show", "show", "status", "apply", "apply"]


@pytest.mark.parametrize("case", ["bad_iter", "log_fail", "no_tag", "show_fail", "nothing",
                                  "empty_log"])
def test_eb3_early_exits_issue_no_status(tmp_path, monkeypatch, case):
    n = 2
    if case == "bad_iter":
        fake, n = _two_commit_fake(), 0
    elif case == "log_fail":
        fake = FakeGit(log_ok=False)
    elif case == "no_tag":
        fake, n = _two_commit_fake(), 9999
    elif case == "show_fail":
        fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: _diff("a.py")},
                       show_ok=False)
    elif case == "empty_log":
        fake = FakeGit([])
    else:
        fake = FakeGit([f"{SHA_A} docs: d (foundry iter 2)"], {SHA_A: _diff("DIRECTIONS.md")})
    # even a dirty tree must not change these verdicts: the probe is never reached
    fake.status = (True, " M VISION.md\n")
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), n)
    assert "status" not in fake.subs(), fake.subs()
    assert "apply" not in fake.subs()
    want = "NOTHING" if case == "nothing" else "NOT-FOUND"
    assert plan.verdict == want, plan


# ---------------------------------------------------------------- behavior 4
def test_eb4_dirty_plan_fields(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    clean_fake = _two_commit_fake()
    monkeypatch.setattr(foundry, "run_cmd", clean_fake)
    clean = foundry.gather_undo_plan(cfg, 2)
    assert clean.verdict == "CLEAN"
    fake = _two_commit_fake(status=(True, "M  VISION.md\n M a.py\n"))
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(cfg, 2)
    assert plan.verdict == "DIRTY"
    assert plan.commands == ()
    assert plan.conflicts == ("VISION.md", "a.py")
    assert plan.conflicts == foundry.undo_dirty_paths("M  VISION.md\n M a.py\n")
    assert plan.commits == clean.commits
    assert plan.code_files == clean.code_files == ("a.py", "b.py")
    assert plan.ledger_files == clean.ledger_files == ("DIRECTIONS.md",)
    assert plan.detail.strip() and "uncommitted" in plan.detail
    assert "apply" not in fake.subs()
    assert foundry.UNDO_EXIT_CODES[plan.verdict] == 2


# ---------------------------------------------------------------- behavior 5
def test_eb5_status_failure_not_found(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    fake = _two_commit_fake(status=(False, "fatal: index file corrupt\n"))
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(foundry.read_config(str(cfgp)), 2)
    assert plan.verdict == "NOT-FOUND"
    assert "git status failed" in plan.detail
    assert "apply" not in fake.subs()
    fake2 = _two_commit_fake(status=(False, "fatal: index file corrupt\n"))
    monkeypatch.setattr(foundry, "run_cmd", fake2)
    code, out, err = _undo(cfgp, 2)
    assert code == 2, out + err
    assert "verdict: NOT-FOUND" in out and "git status failed" in out
    assert "verdict: CLEAN" not in out
    assert "apply" not in fake2.subs()


# ---------------------------------------------------------------- behavior 6
def test_eb6_text_report(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    fake = _two_commit_fake(status=(True, " M b.py\nM  VISION.md\n"))
    monkeypatch.setattr(foundry, "run_cmd", fake)
    code, out, err = _undo(cfgp, 2)
    assert code == 2, out + err
    lines = out.splitlines()
    vi = [i for i, l in enumerate(lines) if l.startswith("verdict: ")]
    assert len(vi) == 1, out
    vline = lines[vi[0]]
    assert vline.startswith("verdict: DIRTY -- ")
    assert "uncommitted" in vline
    assert lines[vi[0] + 1:vi[0] + 3] == ["  VISION.md", "  b.py"], out
    assert "git -C" not in out
    assert not any(l.strip().startswith("git ") for l in lines), out


def test_eb6_json(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    fake = _two_commit_fake(status=(True, " M b.py\nM  VISION.md\n"))
    monkeypatch.setattr(foundry, "run_cmd", fake)
    code, out, err = _undo(cfgp, 2, "--json")
    assert code == 2, out + err
    doc = json.loads(out)
    assert set(doc) == JSON_KEYS
    assert doc["verdict"] == "DIRTY"
    assert doc["commands"] == []
    assert doc["conflicts"] == ["VISION.md", "b.py"]
    assert doc["code_files"] == ["a.py", "b.py"]
    assert doc["ledger_files"] == ["DIRECTIONS.md"]
    assert "uncommitted" in doc["detail"]


# ---------------------------------------------------------------- real git 7/8
def _env():
    return dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e",
                GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e",
                GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


@pytest.fixture
def isolated_git(monkeypatch):
    for k, v in _env().items():
        monkeypatch.setenv(k, v)


def _g(repo, *args):
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=_env())
    assert r.returncode == 0, (args, r.stderr)
    return r.stdout


def _commit(repo, files, msg):
    for rel, text in files.items():
        (repo / rel).write_text(text)
    _g(repo, "add", "-A")
    _g(repo, "commit", "-q", "-m", msg)


def _repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _g(repo, "init", "-q")
    _commit(repo, {"a.py": "one\ntwo\n", "b.py": "b1\nb2\n", "DIRECTIONS.md": "# D\n",
                   "VISION.md": "# V\n"}, "base")
    _commit(repo, {"a.py": "one\nTWO\n", "DIRECTIONS.md": "# D\n- row 2\n"},
            "feat: x (foundry iter 2)")
    _commit(repo, {"b.py": "b1\nB2\n", "DIRECTIONS.md": "# D\n- row 2\n- row 3\n"},
            "feat: y (foundry iter 3)")
    return repo


def _snap(repo):
    return _g(repo, "rev-parse", "HEAD"), _g(repo, "status", "--porcelain")


def test_eb7_staged_unrelated_file_reads_dirty(tmp_path, isolated_git):
    repo = _repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    code0, clean_out, err0 = _undo(cfgp, 2)
    assert code0 == 0 and "verdict: CLEAN" in clean_out, clean_out + err0
    (repo / "VISION.md").write_text("# V\n# wip\n")
    _g(repo, "add", "VISION.md")
    before = _snap(repo)
    code, out, err = _undo(cfgp, 2)
    assert code == 2, out + err
    assert "verdict: DIRTY" in out
    assert "  VISION.md" in out.splitlines()
    assert "git -C" not in out
    assert _snap(repo) == before, "undo must not touch the repo"
    _g(repo, "restore", "--staged", "VISION.md")
    _g(repo, "checkout", "--", "VISION.md")
    code2, out2, err2 = _undo(cfgp, 2)
    assert code2 == 0, out2 + err2
    assert out2 == clean_out


def test_eb7_unstaged_modification_reads_dirty(tmp_path, isolated_git):
    repo = _repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    code0, clean_out, _ = _undo(cfgp, 2)
    assert code0 == 0
    (repo / "b.py").write_text("b1\nB2\n# wip\n")
    code, out, err = _undo(cfgp, 2, "--json")
    assert code == 2, out + err
    doc = json.loads(out)
    assert doc["verdict"] == "DIRTY" and doc["conflicts"] == ["b.py"]
    assert doc["commands"] == []
    _g(repo, "checkout", "--", "b.py")
    code2, out2, _ = _undo(cfgp, 2)
    assert code2 == 0 and out2 == clean_out


def test_eb7_wip_in_iterations_own_file_reads_dirty_not_conflict(tmp_path, isolated_git):
    repo = _repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    (repo / "a.py").write_text("one\nTWO\n# wip\n")
    code, out, err = _undo(cfgp, 2)
    assert code == 2, out + err
    assert "verdict: DIRTY" in out and "verdict: CONFLICT" not in out
    assert "  a.py" in out.splitlines()


def test_eb7_untracked_only_stays_clean_identical(tmp_path, isolated_git):
    repo = _repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    code0, clean_out, _ = _undo(cfgp, 2)
    assert code0 == 0
    (repo / "scratch.txt").write_text("notes\n")
    code, out, err = _undo(cfgp, 2)
    assert code == 0, out + err
    assert "verdict: CLEAN" in out
    assert out == clean_out
    assert (repo / "scratch.txt").read_text() == "notes\n"


def test_eb8_clean_tree_verdicts_and_read_only(tmp_path, isolated_git):
    repo = _repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    before = _snap(repo)
    code, out, err = _undo(cfgp, 2)
    assert code == 0 and "verdict: CLEAN" in out, out + err
    assert sum(1 for l in out.splitlines() if l.startswith("  git -C ")) == 2
    code, out, _ = _undo(cfgp, 9999)
    assert code == 2 and "no commit tagged (foundry iter 9999) in the repo" in out
    assert _snap(repo) == before
    assert not (tmp_path / "work").exists(), "undo must write no state dir"


def test_eb8_clean_probe_keeps_conflict_and_clean_details(tmp_path, monkeypatch):
    d = _diff("a.py", "DIRECTIONS.md")
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: d},
                   applies={d: (False, "error: a.py: patch does not apply\n")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 2)
    assert plan.verdict == "CONFLICT" and plan.conflicts == ("a.py",)
    assert plan.commands == ()
    assert "uncommitted" not in plan.detail


# ---------------------------------------------------------------- behavior 9
def test_eb9_readme_feature_72_names_dirty():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    lines = [l for l in text.splitlines() if l.startswith("# 72. ")]
    assert len(lines) == 1, "README feature #72 heading missing"
    line = lines[0]
    assert "(`undo`)" in line
    assert "DIRTY" in line
    # the exit-code legend lists DIRTY under exit 2, after the CONFLICT (exit 1) entry
    legend = line[line.index("exit 0"):]
    two = legend.index("/ 2 ")
    assert "verdict: DIRTY" in legend[two:]


def test_eb9_import_foundry_and_dispatcher():
    r = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
