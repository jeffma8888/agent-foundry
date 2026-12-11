"""Black-box behavior tests for foundry iter 587: `foundry undo --config P --iter N
[--json]` -- a READ-ONLY plan for backing out ONE shipped iteration: it reverses the
iteration's code commits and keeps its ledger records (`recoverable_ledger_excludes`).

Verdicts: CLEAN (exit 0, prints the commands), CONFLICT (exit 1, names the blocking
files), NOT-FOUND / NOTHING (exit 2).

Offline by default: the module-level `foundry.run_cmd` seam is scripted by
monkeypatch; every config is built in tmp_path. Behavior 10 builds a REAL tmp git
repo (no assertion on the ambient repo's history -- OPERATOR 08-11).
"""
from __future__ import annotations

import ast
import contextlib
import dataclasses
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

SHA_A = "a" * 40
SHA_B = "b" * 40
SHA_C = "c" * 40

JSON_KEYS = {"product", "iter", "commits", "code_files", "ledger_files", "conflicts",
             "verdict", "commands", "detail"}


def _diff(*paths):
    out = []
    for p in paths:
        out.append(f"diff --git a/{p} b/{p}\n--- a/{p}\n+++ b/{p}\n@@ -1 +1 @@\n-old\n+new\n")
    return "".join(out)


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


def _git(repo):
    """The iter-589 recipe prefix: every printed `git` is pinned to the repo."""
    return f"git -C {shlex.quote(os.path.abspath(os.fspath(repo)))}"


class FakeGit:
    """Scripted run_cmd. log_lines: list of 'sha subject'. shows: sha -> diff text.
    applies: diff text -> (ok, out)."""

    def __init__(self, log_lines=(), shows=None, applies=None, log_ok=True):
        self.log_lines = list(log_lines)
        self.shows = dict(shows or {})
        self.applies = dict(applies or {})
        self.log_ok = log_ok
        self.calls = []
        self.tmpfiles = []

    def __call__(self, args, cwd=None, timeout=600):
        args = list(args)
        self.calls.append((args, cwd))
        sub = next((a for a in args[1:] if not a.startswith("-")), "")
        if sub == "log":
            if not self.log_ok:
                return foundry.CmdResult(False, "fatal: not a git repository")
            return foundry.CmdResult(True, "".join(l + "\n" for l in self.log_lines))
        if sub == "show":
            sha = args[-1]
            return foundry.CmdResult(True, self.shows.get(sha, ""))
        if sub == "status":
            return foundry.CmdResult(True, "")
        if sub == "apply":
            files = [a for a in args[2:] if not a.startswith("-")]
            assert len(files) == 1, args
            path = pathlib.Path(files[0])
            assert path.is_file(), "temp patch file must exist during git apply"
            self.tmpfiles.append(path)
            text = path.read_text(encoding="utf-8")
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


# ---------------------------------------------------------------- behavior 1
def test_b1_split_example():
    got = foundry.undo_split_paths(
        ["foundry.py", "DIRECTIONS.md", "tests/t.py", "foundry.py"], ("DIRECTIONS.md",))
    assert got == (("foundry.py", "tests/t.py"), ("DIRECTIONS.md",))


def test_b1_split_sorted_dedup_and_equality_rule():
    got = foundry.undo_split_paths(
        ["z.py", "R.md", "a.py", "R.md", "sub/R.md", "R_ARCHIVE.md"], ("R.md", "R_ARCHIVE.md"))
    assert got == (("a.py", "sub/R.md", "z.py"), ("R.md", "R_ARCHIVE.md"))


@pytest.mark.parametrize("paths,excludes", [
    (None, ("DIRECTIONS.md",)),
    (5, ("DIRECTIONS.md",)),
    (["a.py", None, 3, b"x", "DIRECTIONS.md"], ("DIRECTIONS.md",)),
    (["a.py"], None),
    ([], ()),
])
def test_b1_split_total(paths, excludes):
    code, ledger = foundry.undo_split_paths(paths, excludes)
    assert isinstance(code, tuple) and isinstance(ledger, tuple)
    assert all(isinstance(x, str) for x in code + ledger)
    if paths and isinstance(paths, list):
        assert "a.py" in code


def test_b1_split_skips_non_str():
    got = foundry.undo_split_paths(["a.py", None, 3, "DIRECTIONS.md"], ("DIRECTIONS.md",))
    assert got == (("a.py",), ("DIRECTIONS.md",))


# ---------------------------------------------------------------- behavior 2
def test_b2_conflict_example():
    text = ("error: patch failed: foundry.py:12\nerror: foundry.py: patch does not apply\n"
            "error: tests/a.py: patch does not apply\n")
    assert foundry.undo_conflict_paths(text) == ("foundry.py", "tests/a.py")


def test_b2_conflict_sorted_unique_other_msgs():
    text = ("warning: whatever\nerror: z.py: patch does not apply\n"
            "error: patch failed: z.py:3\nerror: b.py: does not exist in index\n"
            "error: z.py: patch does not apply\n")
    assert foundry.undo_conflict_paths(text) == ("b.py", "z.py")


@pytest.mark.parametrize("bad", [None, 3, b"error: a.py: x\n", ["error: a.py: x"], "",
                                 "fatal: bad\nnothing here\n",
                                 "error: patch failed: a.py:1\n"])
def test_b2_conflict_total(bad):
    assert foundry.undo_conflict_paths(bad) == ()


# ---------------------------------------------------------------- behavior 3
def test_b3_undoplan_frozen_fields(tmp_path, monkeypatch):
    names = [f.name for f in dataclasses.fields(foundry.UndoPlan)]
    assert set(names) == {"product", "iter_n", "commits", "code_files", "ledger_files",
                          "conflicts", "verdict", "commands", "detail"}
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: _diff("a.py")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 2)
    with pytest.raises(dataclasses.FrozenInstanceError):
        plan.verdict = "X"  # type: ignore[misc]


def test_b3_seam_bare_name_cwd_and_sequence(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    d1, d2 = _diff("a.py", "DIRECTIONS.md"), _diff("b.py")
    fake = FakeGit([f"{SHA_B} fix: y (foundry iter 2)", f"{SHA_C} chore: other",
                    f"{SHA_A} feat: x (foundry iter 2)"], {SHA_B: d2, SHA_A: d1})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(cfg, 2)
    assert plan.verdict == "CLEAN", plan
    assert fake.calls, "run_cmd seam not reached by bare name"
    assert all(str(cwd) == str(cfg.repo) for _, cwd in fake.calls)
    # iter 594: one `git status` dirty-tree probe runs after the shows, before any apply
    assert fake.subs() == ["log", "show", "show", "status", "apply", "apply"]
    assert fake.subs()[0] == "log" and fake.subs().count("log") == 1
    log_args = fake.calls[0][0]
    assert "--format=%H %s" in log_args
    shows = [a for a, _ in fake.calls if a[1] == "show"]
    for a in shows:
        for flag in ("--format=", "--binary", "--no-color"):
            assert flag in a, a
    assert [a[-1] for a in shows] == [SHA_B, SHA_A]
    for a, _ in fake.calls:
        if a[1] == "apply":
            assert "-R" in a and "--check" in a
            assert "--exclude=DIRECTIONS.md" in a
    # temp files live outside the repo and the state dir, and are removed afterwards
    assert len(fake.tmpfiles) == 2
    for p in fake.tmpfiles:
        rp = str(p.resolve())
        assert not rp.startswith(str(pathlib.Path(cfg.repo).resolve()))
        assert not rp.startswith(str((tmp_path / "work").resolve()))
        assert not p.exists(), "temp patch file not removed"


def test_b3_temp_removed_on_failing_check(tmp_path, monkeypatch):
    d = _diff("a.py")
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: d},
                   {d: (False, "error: a.py: patch does not apply\n")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 2)
    assert plan.verdict == "CONFLICT"
    assert fake.tmpfiles and not any(p.exists() for p in fake.tmpfiles)


@pytest.mark.parametrize("out", ["", "garbage\n", "nospace\n", "\n\n"])
def test_b3_never_raises_on_odd_log(tmp_path, monkeypatch, out):
    def fake(args, cwd=None, timeout=600):
        return foundry.CmdResult(True, out)
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 2)
    assert plan.verdict == "NOT-FOUND"


# ---------------------------------------------------------------- behavior 4
def test_b4_missing_tag_not_found_exit2(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: _diff("a.py")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    code, out, err = _undo(cfgp, 9999)
    assert code == 2, out + err
    assert "verdict: NOT-FOUND" in out
    assert "no commit tagged (foundry iter 9999) in the repo" in out
    assert "show" not in fake.subs() and "apply" not in fake.subs()


@pytest.mark.parametrize("n", [0, -3])
def test_b4_bad_iter_not_found(tmp_path, monkeypatch, n):
    cfgp = _setup(tmp_path)
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: _diff("a.py")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    code, out, err = _undo(cfgp, n)
    assert code == 2, out + err
    assert "verdict: NOT-FOUND" in out
    assert f"--iter must be >= 1, got {n}" in out
    assert "show" not in fake.subs() and "apply" not in fake.subs()
    plan = foundry.gather_undo_plan(foundry.read_config(str(cfgp)), n)
    assert plan.verdict == "NOT-FOUND" and f"got {n}" in plan.detail


def test_b4_git_log_failure_not_found(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    fake = FakeGit(log_ok=False)
    monkeypatch.setattr(foundry, "run_cmd", fake)
    code, out, err = _undo(cfgp, 2)
    assert code == 2, out + err
    assert "verdict: NOT-FOUND" in out
    assert fake.subs() == ["log"]
    plan = foundry.gather_undo_plan(foundry.read_config(str(cfgp)), 2)
    assert plan.verdict == "NOT-FOUND" and plan.detail.strip()


def test_b4_exact_int_match_58_vs_586(tmp_path, monkeypatch):
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 586)", f"{SHA_B} feat: y (foundry iter 5)"],
                   {SHA_A: _diff("a.py"), SHA_B: _diff("b.py")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 58)
    assert plan.verdict == "NOT-FOUND"
    assert plan.commits == ()
    plan2 = foundry.gather_undo_plan(_cfg(tmp_path), 586)
    assert plan2.verdict == "CLEAN"
    assert [s for s, _ in plan2.commits] == [SHA_A]


# ---------------------------------------------------------------- behavior 5
def test_b5_ledger_only_nothing_no_apply(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    fake = FakeGit([f"{SHA_A} docs: d (foundry iter 4)"], {SHA_A: _diff("DIRECTIONS.md")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(foundry.read_config(str(cfgp)), 4)
    assert plan.verdict == "NOTHING"
    assert plan.commands == ()
    assert plan.ledger_files == ("DIRECTIONS.md",) and plan.code_files == ()
    assert "apply" not in fake.subs()
    fake2 = FakeGit([f"{SHA_A} docs: d (foundry iter 4)"], {SHA_A: _diff("DIRECTIONS.md")})
    monkeypatch.setattr(foundry, "run_cmd", fake2)
    code, out, err = _undo(cfgp, 4)
    assert code == 2, out + err
    assert "verdict: NOTHING -- " in out
    assert "apply" not in fake2.subs()


# ---------------------------------------------------------------- behavior 6
def test_b6_clean_with_ledger_exact_commands(tmp_path, monkeypatch):
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: _diff("a.py", "DIRECTIONS.md")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 2)
    assert plan.verdict == "CLEAN" and plan.conflicts == ()
    assert plan.code_files == ("a.py",) and plan.ledger_files == ("DIRECTIONS.md",)
    g = _git(tmp_path / "repo")
    assert plan.commands == (
        f"{g} show --format= --binary --no-color {SHA_A} | {g} apply -R --index"
        " --exclude=DIRECTIONS.md",
        f'{g} commit -m "revert: back out foundry iter 2"',
    )


def test_b6_clean_without_ledger_no_checkout(tmp_path, monkeypatch):
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: _diff("a.py")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 2)
    assert plan.verdict == "CLEAN" and plan.ledger_files == ()
    g = _git(tmp_path / "repo")
    assert plan.commands == (
        f"{g} show --format= --binary --no-color {SHA_A} | {g} apply -R --index",
        f'{g} commit -m "revert: back out foundry iter 2"')
    assert not any(c.startswith("git checkout") for c in plan.commands)
    assert not any(" checkout" in c for c in plan.commands)


def test_b6_two_commits_newest_first(tmp_path, monkeypatch):
    fake = FakeGit([f"{SHA_B} fix: y (foundry iter 7)", f"{SHA_C} feat: z (foundry iter 6)",
                    f"{SHA_A} feat: x (foundry iter 7)"],
                   {SHA_B: _diff("b.py"), SHA_A: _diff("a.py", "DIRECTIONS.md")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 7)
    assert plan.verdict == "CLEAN"
    assert [s for s, _ in plan.commits] == [SHA_B, SHA_A]
    assert plan.code_files == ("a.py", "b.py")
    g = _git(tmp_path / "repo")
    assert plan.commands == (
        f"{g} show --format= --binary --no-color {SHA_B} | {g} apply -R --index"
        " --exclude=DIRECTIONS.md",
        f"{g} show --format= --binary --no-color {SHA_A} | {g} apply -R --index"
        " --exclude=DIRECTIONS.md",
        f'{g} commit -m "revert: back out foundry iter 7"',
    )


def test_b6_commit_message_is_not_a_ship_tag(tmp_path, monkeypatch):
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: _diff("a.py")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 2)
    last = plan.commands[-1]
    msg = last.split("-m", 1)[1].strip().strip('"')
    assert foundry._CHANGELOG_TAG_RE.search(msg) is None
    assert foundry._CHANGELOG_TAG_RE.search(last) is None


# ---------------------------------------------------------------- behavior 7
def test_b7_conflict_parsed_union(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    d1, d2 = _diff("a.py", "x.py"), _diff("b.py")
    fake = FakeGit([f"{SHA_B} fix (foundry iter 3)", f"{SHA_A} feat (foundry iter 3)"],
                   {SHA_B: d2, SHA_A: d1},
                   {d1: (False, "error: patch failed: x.py:4\nerror: x.py: patch does not apply\n"),
                    d2: (False, "error: b.py: patch does not apply\n")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(foundry.read_config(str(cfgp)), 3)
    assert plan.verdict == "CONFLICT"
    assert plan.commands == ()
    assert plan.conflicts == ("b.py", "x.py")


def test_b7_one_failing_commit_is_conflict(tmp_path, monkeypatch):
    d1, d2 = _diff("a.py"), _diff("b.py")
    fake = FakeGit([f"{SHA_B} fix (foundry iter 3)", f"{SHA_A} feat (foundry iter 3)"],
                   {SHA_B: d2, SHA_A: d1},
                   {d1: (False, "error: a.py: patch does not apply\n")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 3)
    assert plan.verdict == "CONFLICT" and plan.conflicts == ("a.py",) and plan.commands == ()


def test_b7_empty_parse_falls_back_to_code_files(tmp_path, monkeypatch):
    d = _diff("q.py", "p.py", "DIRECTIONS.md")
    fake = FakeGit([f"{SHA_A} feat (foundry iter 3)"], {SHA_A: d},
                   {d: (False, "fatal: something odd\n")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(_cfg(tmp_path), 3)
    assert plan.verdict == "CONFLICT"
    assert plan.conflicts == ("p.py", "q.py")


def test_b7_conflict_exit1_text(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    d = _diff("a.py")
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 3)"], {SHA_A: d},
                   {d: (False, "error: a.py: patch does not apply\n")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    code, out, err = _undo(cfgp, 3)
    assert code == 1, out + err
    lines = out.splitlines()
    vi = [i for i, l in enumerate(lines) if l.startswith("verdict: ")]
    assert len(vi) == 1 and lines[vi[0]].startswith("verdict: CONFLICT")
    assert "  a.py" in lines[vi[0] + 1:]
    assert not any("git revert" in l for l in lines)


# ---------------------------------------------------------------- behavior 8
def test_b8_text_report_clean(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: _diff("a.py", "DIRECTIONS.md")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    code, out, err = _undo(cfgp, 2)
    assert code == 0, out + err
    lines = out.splitlines()
    assert lines[0] == "undo (demo) iter 2"
    assert f"commit: {SHA_A[:7]} feat: x (foundry iter 2)" in lines
    assert "code: a.py" in lines
    assert "ledger kept: DIRECTIONS.md" in lines
    vi = [i for i, l in enumerate(lines) if l.startswith("verdict: ")]
    assert len(vi) == 1 and lines[vi[0]].startswith("verdict: CLEAN")
    after = [l for l in lines[vi[0] + 1:] if l.strip()]
    g = _git(tmp_path / "repo")
    assert after == [f"  {g} show --format= --binary --no-color {SHA_A} | {g} apply -R --index"
                     " --exclude=DIRECTIONS.md",
                     f'  {g} commit -m "revert: back out foundry iter 2"']


def test_b8_text_none_placeholders(tmp_path, monkeypatch):
    cfgp = _setup(tmp_path)
    fake = FakeGit([f"{SHA_A} feat: x (foundry iter 2)", f"{SHA_B} feat: y (foundry iter 2)"],
                   {SHA_A: _diff("a.py"), SHA_B: _diff("b.py", "c.py")})
    monkeypatch.setattr(foundry, "run_cmd", fake)
    code, out, _ = _undo(cfgp, 2)
    assert code == 0
    lines = out.splitlines()
    assert "ledger kept: (none)" in lines
    assert "code: a.py, b.py, c.py" in lines or "code: a.py,b.py,c.py" in lines
    assert sum(1 for l in lines if l.startswith("commit: ")) == 2
    fake2 = FakeGit([f"{SHA_A} docs (foundry iter 4)"], {SHA_A: _diff("DIRECTIONS.md")})
    monkeypatch.setattr(foundry, "run_cmd", fake2)
    code, out, _ = _undo(cfgp, 4)
    assert code == 2 and "code: (none)" in out.splitlines()


# ---------------------------------------------------------------- behavior 9
@pytest.mark.parametrize("case", ["clean", "conflict", "notfound", "nothing"])
def test_b9_json(tmp_path, monkeypatch, case):
    cfgp = _setup(tmp_path)
    d = _diff("a.py", "DIRECTIONS.md")
    if case == "clean":
        fake, n, code_want, verdict = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: d}), 2, 0, "CLEAN"
    elif case == "conflict":
        fake, n, code_want, verdict = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: d},
                                              {d: (False, "error: a.py: patch does not apply\n")}), 2, 1, "CONFLICT"
    elif case == "notfound":
        fake, n, code_want, verdict = FakeGit([f"{SHA_A} feat: x (foundry iter 2)"], {SHA_A: d}), 9, 2, "NOT-FOUND"
    else:
        fake, n, code_want, verdict = FakeGit([f"{SHA_A} d (foundry iter 2)"],
                                              {SHA_A: _diff("DIRECTIONS.md")}), 2, 2, "NOTHING"
    monkeypatch.setattr(foundry, "run_cmd", fake)
    code, out, err = _undo(cfgp, n, "--json")
    assert code == code_want, out + err
    doc = json.loads(out)
    assert set(doc) == JSON_KEYS
    assert doc["verdict"] == verdict and doc["product"] == "demo" and doc["iter"] == n
    for k in ("code_files", "ledger_files", "conflicts", "commands"):
        assert isinstance(doc[k], list)
    assert isinstance(doc["detail"], str)
    if case in ("clean", "conflict"):
        assert doc["commits"] == [{"sha": SHA_A, "subject": "feat: x (foundry iter 2)"}]
        assert doc["code_files"] == ["a.py"] and doc["ledger_files"] == ["DIRECTIONS.md"]
    if case == "clean":
        g = _git(tmp_path / "repo")
        assert doc["commands"][0] == (f"{g} show --format= --binary --no-color {SHA_A}"
                                      f" | {g} apply -R --index --exclude=DIRECTIONS.md")
    if case == "conflict":
        assert doc["conflicts"] == ["a.py"] and doc["commands"] == []


# ---------------------------------------------------------------- behavior 10
def _g(repo, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@e")
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    return r.stdout


def _snapshot(repo):
    return _g(repo, "rev-parse", "HEAD"), _g(repo, "status", "--porcelain")


def test_b10_real_git_clean_then_conflict(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _g(repo, "init", "-q")
    (repo / "a.py").write_text("one\ntwo\nthree\n")
    (repo / "DIRECTIONS.md").write_text("# D\n")
    _g(repo, "add", "-A")
    _g(repo, "commit", "-q", "-m", "base")
    (repo / "a.py").write_text("one\nTWO\nthree\n")
    (repo / "DIRECTIONS.md").write_text("# D\n- row 2\n")
    _g(repo, "add", "-A")
    _g(repo, "commit", "-q", "-m", "feat: x (foundry iter 2)")
    (repo / "DIRECTIONS.md").write_text("# D\n- row 2\n- row 3\n")
    _g(repo, "add", "-A")
    _g(repo, "commit", "-q", "-m", "docs: later (foundry iter 3)")
    cfgp = _setup(tmp_path, repo=repo)
    assert not (tmp_path / "work").exists()
    before = _snapshot(repo)
    sha2 = _g(repo, "log", "-1", "--format=%H", "HEAD~1").strip()

    code, out, err = _undo(cfgp, 2)
    assert code == 0, out + err
    assert "verdict: CLEAN" in out
    assert "ledger kept: DIRECTIONS.md" in out.splitlines()
    assert "code: a.py" in out.splitlines()
    g = _git(repo)
    assert (f"  {g} show --format= --binary --no-color {sha2} | {g} apply -R --index"
            " --exclude=DIRECTIONS.md") in out.splitlines()
    assert _snapshot(repo) == before
    assert not (tmp_path / "work").exists(), "undo created the state dir"

    (repo / "a.py").write_text("one\nTWO-again\nthree\n")
    _g(repo, "add", "-A")
    _g(repo, "commit", "-q", "-m", "feat: edit same lines")
    before = _snapshot(repo)
    code, out, err = _undo(cfgp, 2)
    assert code == 1, out + err
    assert "verdict: CONFLICT" in out
    assert "  a.py" in out.splitlines()
    assert _snapshot(repo) == before
    assert not (tmp_path / "work").exists()

    code, out, _ = _undo(cfgp, 2, "--json")
    assert code == 1 and json.loads(out)["conflicts"] == ["a.py"]
    assert _snapshot(repo) == before


def test_b10_bad_config_one_liner(tmp_path):
    code, out, err = _undo(tmp_path / "nope.json", 2)
    assert code not in (0, None)
    assert "Traceback" not in out + err
    assert (out + err).strip()
    assert len((out + err).strip().splitlines()) == 1


def test_b10_bad_json_config_one_liner(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("[1, 2]")
    code, out, err = _undo(p, 2)
    assert code not in (0, None)
    assert "Traceback" not in out + err
    assert len((out + err).strip().splitlines()) == 1


# ---------------------------------------------------------------- behavior 11
def test_b11_verb_census_and_readme():
    src = (ROOT / "foundry.py").read_text(encoding="utf-8")
    verbs = foundry.foundry_cli_verbs(src)
    assert "undo" in verbs
    assert len(verbs) == 71
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    entry = [l for l in readme.splitlines() if l.startswith("# 72.")]
    assert len(entry) == 1 and "(`undo`)" in entry[0]
    for tok in ("0", "1", "2", "CLEAN", "CONFLICT"):
        assert tok in entry[0]
    assert foundry.readme_verb_index_gaps(readme, verbs).ok is True


def test_b11_help_lists_undo():
    r = subprocess.run([sys.executable, str(ROOT / "foundry.py"), "--help"],
                       capture_output=True, text=True, cwd=str(ROOT))
    assert r.returncode == 0
    assert "undo" in r.stdout


def test_b11_import_ok():
    r = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"],
                       capture_output=True, text=True, cwd=str(ROOT))
    assert r.returncode == 0, r.stderr


NEW_FNS = {"undo_split_paths", "undo_conflict_paths", "gather_undo_plan", "undo_cli", "UndoPlan"}


def _called_names(tree, fn_name):
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == fn_name:
            return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} | \
                   {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}
    return None


def test_b11_dormant():
    tree = ast.parse((ROOT / "foundry.py").read_text(encoding="utf-8"))
    for fn in ("run_iteration", "run_continuous", "run_stage"):
        names = _called_names(tree, fn)
        assert names is not None, fn
        assert not (names & NEW_FNS), (fn, names & NEW_FNS)
    disp = (ROOT / "dispatcher.py").read_text(encoding="utf-8")
    for n in NEW_FNS:
        assert n not in disp
