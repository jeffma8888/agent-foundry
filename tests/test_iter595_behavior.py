"""Black-box behavior tests for foundry iter 595: `foundry changelog` (text and --json)
marks iteration N `(backed out)` / `"backed_out": true` exactly when the NEWEST log line for
N is undo's own `revert: back out foundry iter N` commit; a newer tagged commit for N (a
re-land) clears the mark. Ride-along: undo's `git status` probe carries
`--no-optional-locks`, so `undo` leaves `.git/index` untouched on a racy-clean tree.

Offline by default: the module-level `foundry.git` / `foundry.run_cmd` seams are scripted by
monkeypatch. The real-git behaviors (7, 9) build their own tmp repos in tmp_path with the
user's git config neutralised -- no assertion reads gitignored or ambient local state.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import pathlib
import subprocess
import sys
import time

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

BASE_ARGV = ("log", "--oneline", "--no-decorate", "--format=%s")
STATUS_ARGV = ["git", "--no-optional-locks", "status", "--porcelain",
               "--untracked-files=no"]
ENTRY_KEYS = {"iter", "prefix", "subject", "backed_out"}

# Pre-iteration (no back-out in the log) renderings, captured once by running the CLI of
# the previous release on LOG_PLAIN; a fixed literal, never a `git show HEAD:` baseline.
LOG_PLAIN = ["feat: two (foundry iter 8)", "untagged", "feat: one (foundry iter 7)"]
TEXT_PLAIN = ("foundry changelog -- t\n  iter-08  [feat]  two\n  iter-07  [feat]  one\n"
              "2 entries\n")
JSON_PLAIN_OLD = {"product": "t", "total": 2, "exit_code": 0, "entries": [
    {"iter": 8, "prefix": "feat", "subject": "two"},
    {"iter": 7, "prefix": "feat", "subject": "one"}]}

LOG_EB1 = ["revert: back out foundry iter 7", "feat: two (foundry iter 8)",
           "feat: one (foundry iter 7)"]
LOG_RELAND = ["fix: again (foundry iter 7)", "revert: back out foundry iter 7",
              "feat: one (foundry iter 7)"]


def _cfg():
    return type("C", (), {"repo": ".", "product": "t", "name": "t"})()


class _Git:
    def __init__(self, lines):
        self.out = "".join(l + "\n" for l in lines)
        self.calls = []

    def __call__(self, cfg, *a, **kw):
        self.calls.append(tuple(a))
        return self.out


@pytest.fixture
def scripted(monkeypatch):
    def make(lines):
        g = _Git(lines)
        monkeypatch.setattr(foundry, "git", g)
        return g
    return make


def _cli(**kw):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = foundry.changelog_cli(_cfg(), **kw)
    return rc, out.getvalue()


def _json(**kw):
    rc, out = _cli(as_json=True, **kw)
    return rc, json.loads(out)


def _marks(doc):
    return [(e["iter"], e["backed_out"]) for e in doc["entries"]]


# ---------------------------------------------------------------- behavior 1
def test_eb1_text_marks_backed_out_row_only(scripted):
    scripted(LOG_EB1)
    rc, out = _cli()
    assert rc == 0
    lines = out.splitlines()
    assert "  iter-07  [feat]  one  (backed out)" in lines, out
    assert "  iter-08  [feat]  two" in lines, out
    assert sum("(backed out)" in l for l in lines) == 1, out
    assert lines[-1] == "2 entries"
    assert out.index("iter-08") < out.index("iter-07")


# ---------------------------------------------------------------- behavior 2
def test_eb2_json_backed_out_key_boolean_and_exact_keyset(scripted):
    scripted(LOG_EB1)
    rc, doc = _json()
    assert rc == 0 and doc["total"] == 2
    for e in doc["entries"]:
        assert set(e) == ENTRY_KEYS
        assert isinstance(e["backed_out"], bool)
    assert _marks(doc) == [(8, False), (7, True)]


# ---------------------------------------------------------------- behavior 3
def test_eb3_newer_reland_clears_mark_for_all_entries(scripted):
    scripted(LOG_RELAND)
    rc, doc = _json()
    assert rc == 0
    assert _marks(doc) == [(7, False), (7, False)]
    _, out = _cli()
    assert "(backed out)" not in out


def test_eb3_backout_newest_marks_every_entry_of_that_iter(scripted):
    scripted(["revert: back out foundry iter 7", "fix: again (foundry iter 7)",
              "feat: other (foundry iter 9)", "feat: one (foundry iter 7)"])
    _, doc = _json()
    assert _marks(doc) == [(7, True), (9, False), (7, True)]
    _, out = _cli()
    assert sum(l.endswith("  (backed out)") for l in out.splitlines()) == 2, out


def test_eb3_backout_older_than_reland_then_backed_out_again(scripted):
    scripted(["revert: back out foundry iter 7", "fix: again (foundry iter 7)",
              "revert: back out foundry iter 7", "feat: one (foundry iter 7)"])
    _, doc = _json()
    assert _marks(doc) == [(7, True), (7, True)]


# ---------------------------------------------------------------- behavior 4
def test_eb4_backout_is_never_an_entry(scripted):
    scripted(LOG_EB1)
    _, doc = _json()
    assert len(doc["entries"]) == 2
    assert all("back out" not in e["subject"] for e in doc["entries"])
    _, out = _cli()
    assert "revert" not in out


@pytest.mark.parametrize("backout,tagged", [
    ("revert: back out foundry iter 59", 594),
    ("revert: back out foundry iter 594", 59),
])
def test_eb4_iter_number_match_is_exact(scripted, backout, tagged):
    scripted([backout, f"feat: x (foundry iter {tagged})"])
    rc, doc = _json()
    assert rc == 0
    assert _marks(doc) == [(tagged, False)]


@pytest.mark.parametrize("backout", [
    "revert: back out foundry iter 7 again",
    "Revert: back out foundry iter 7",
    "revert: back out foundry iter 7.",
])
def test_eb4_non_exact_subject_marks_nothing(scripted, backout):
    scripted([backout, "feat: one (foundry iter 7)"])
    rc, doc = _json()
    assert rc == 0
    assert _marks(doc) == [(7, False)]
    assert len(doc["entries"]) == 1


def test_eb4_exact_subject_sanity_control(scripted):
    scripted(["revert: back out foundry iter 594", "feat: x (foundry iter 594)",
              "feat: y (foundry iter 59)"])
    _, doc = _json()
    assert _marks(doc) == [(594, True), (59, False)]


# ---------------------------------------------------------------- behavior 5
def test_eb5_no_backout_text_byte_identical(scripted):
    scripted(LOG_PLAIN)
    rc, out = _cli()
    assert rc == 0
    assert out == TEXT_PLAIN


def test_eb5_no_backout_json_differs_only_by_false_key(scripted):
    scripted(LOG_PLAIN)
    rc, doc = _json()
    assert rc == 0
    assert all(e.pop("backed_out") is False for e in doc["entries"])
    assert doc == JSON_PLAIN_OLD


@pytest.mark.parametrize("lines", [[], ["untagged only"],
                                   ["revert: back out foundry iter 7"]])
def test_eb5_empty_and_backout_only_exit_2(scripted, lines):
    scripted(lines)
    rc, out = _cli()
    assert rc == 2
    assert "no entries yet" in out
    rc, doc = _json()
    assert rc == 2
    assert doc["entries"] == []


# ---------------------------------------------------------------- behavior 6
def test_eb6_limit_one_keeps_mark(scripted):
    g = scripted(["feat: two (foundry iter 8)", "revert: back out foundry iter 8",
                  "feat: one (foundry iter 8)"])
    _, doc = _json(limit=1)
    assert _marks(doc) == [(8, False)]
    g = scripted(["revert: back out foundry iter 8", "feat: two (foundry iter 8)",
                  "feat: one (foundry iter 7)"])
    _, doc = _json(limit=1)
    assert _marks(doc) == [(8, True)]
    assert g.calls == [BASE_ARGV]


def test_eb6_limit_does_not_hide_backout_older_than_window(scripted):
    # the mark is decided by the whole log, not by the --limit window
    scripted(["revert: back out foundry iter 7", "feat: two (foundry iter 8)",
              "feat: one (foundry iter 7)"])
    _, doc = _json(limit=1)
    assert _marks(doc) == [(8, False)]
    _, doc = _json(limit=2)
    assert _marks(doc) == [(8, False), (7, True)]


def test_eb6_exactly_one_git_log_call_argv_unchanged(scripted):
    g = scripted(LOG_EB1)
    foundry.gather_changelog(_cfg())
    assert g.calls == [BASE_ARGV]
    g.calls.clear()
    s = foundry.gather_changelog(_cfg(), 1, since="2026-11-05")
    assert g.calls == [BASE_ARGV + ("--since=2026-11-05 00:00:00",)]
    assert [e.iter_num for e in s.entries] == [8]


def test_eb6_cli_limit_and_since_one_call(scripted):
    g = scripted(LOG_EB1)
    rc, out = _cli(limit=5, since="2026-11-05")
    assert rc == 0 and "(backed out)" in out
    assert len(g.calls) == 1


# ---------------------------------------------------------------- real git helpers
def _env():
    # GIT_OPTIONAL_LOCKS is dropped: the test session can carry GIT_OPTIONAL_LOCKS=0
    # (measured), which would make ANY status probe lock-free and behavior 9 unfailable.
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    env.pop("GIT_OPTIONAL_LOCKS", None)
    return env


@pytest.fixture
def isolated_git(monkeypatch):
    monkeypatch.delenv("GIT_OPTIONAL_LOCKS", raising=False)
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


def _setup(tmp_path, repo):
    data = {"name": "demo", "repo": str(repo), "allowed_push_repo": "demo",
            "vision": str(tmp_path / "VISION.md"), "work_root": str(tmp_path / "work")}
    cfgp = tmp_path / "config.json"
    cfgp.write_text(json.dumps(data))
    return cfgp


def _main(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = foundry.main(argv)
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def _recipe(out):
    lines = out.splitlines()
    vi = [i for i, l in enumerate(lines) if l.startswith("verdict: ")]
    assert len(vi) == 1, out
    return [l[2:] for l in lines[vi[0] + 1:] if l.startswith("  ") and l.strip()]


def _repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _g(repo, "init", "-q")
    _commit(repo, {"a.py": "a1\n", "b.py": "b1\n", "VISION.md": "# V\n"}, "base")
    _commit(repo, {"a.py": "a1\nA2\n"}, "feat: one (foundry iter 7)")
    _commit(repo, {"b.py": "b1\nB2\n"}, "feat: two (foundry iter 8)")
    return repo


# ---------------------------------------------------------------- behavior 7
def test_eb7_real_git_undo_recipe_then_changelog_marks(tmp_path, isolated_git):
    repo = _repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    code, out, err = _main(["changelog", "--config", str(cfgp)])
    assert code == 0 and "(backed out)" not in out, out + err
    code, out, err = _main(["undo", "--config", str(cfgp), "--iter", "7"])
    assert code == 0 and "verdict: CLEAN" in out, out + err
    script = tmp_path / "recipe.sh"
    script.write_text("".join(c + "\n" for c in _recipe(out)))
    r = subprocess.run(["sh", "-e", str(script)], cwd=repo, capture_output=True,
                       text=True, env=_env())
    assert r.returncode == 0, r.stdout + r.stderr
    assert _g(repo, "log", "-1", "--format=%s").strip() == "revert: back out foundry iter 7"
    assert (repo / "a.py").read_text() == "a1\n"
    code, out, err = _main(["changelog", "--config", str(cfgp)])
    assert code == 0, out + err
    lines = out.splitlines()
    assert "  iter-07  [feat]  one  (backed out)" in lines, out
    assert "  iter-08  [feat]  two" in lines, out
    assert lines[-1] == "2 entries"
    code, out, _ = _main(["changelog", "--config", str(cfgp), "--json"])
    assert code == 0
    assert _marks(json.loads(out)) == [(8, False), (7, True)]


# ---------------------------------------------------------------- behavior 8
class _RunCmd:
    def __init__(self, status_out):
        self.status_out = status_out
        self.calls = []

    def __call__(self, args, cwd=None, timeout=600):
        args = list(args)
        self.calls.append((args, cwd))
        sub = next((a for a in args[1:] if not a.startswith("-")), "")
        if sub == "log":
            return foundry.CmdResult(True, f"{'a' * 40} feat: x (foundry iter 2)\n")
        if sub == "show":
            return foundry.CmdResult(
                True, "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n-o\n+n\n")
        if sub == "status":
            return foundry.CmdResult(True, self.status_out)
        if sub == "apply":
            return foundry.CmdResult(True, "")
        return foundry.CmdResult(False, "unexpected")


@pytest.mark.parametrize("status_out,verdict", [("", "CLEAN"), (" M z.py\n", "DIRTY")])
def test_eb8_status_probe_argv_and_cwd(tmp_path, monkeypatch, status_out, verdict):
    cfg = foundry.read_config(str(_setup(tmp_path, tmp_path / "repo")))
    fake = _RunCmd(status_out)
    monkeypatch.setattr(foundry, "run_cmd", fake)
    plan = foundry.gather_undo_plan(cfg, 2)
    assert plan.verdict == verdict, plan
    status_calls = [(a, c) for a, c in fake.calls if "status" in a]
    assert len(status_calls) == 1, fake.calls
    argv, cwd = status_calls[0]
    assert argv == STATUS_ARGV
    assert str(cwd) == str(cfg.repo)


# ---------------------------------------------------------------- behavior 9
def _index_sha(repo):
    return hashlib.sha256((repo / ".git" / "index").read_bytes()).hexdigest()


def _touch(repo, rel, offset):
    """Rewrite `rel` with unchanged content and set its mtime to now + `offset` seconds.

    offset 0 is the racy-clean shape the spec names. A negative offset is a stale-stat shape:
    the `.git/index` file's own mtime is also pushed into the future (that changes no index
    BYTE) so no entry is racy and a probe that may write deterministically rewrites it."""
    path = repo / rel
    path.write_text(path.read_text())
    when = time.time() + offset
    os.utime(path, (when, when))
    if offset < 0:
        idx = repo / ".git" / "index"
        later = time.time() + 100
        os.utime(idx, (later, later))


@pytest.mark.parametrize("offset", [0, -100])
def test_eb9_undo_leaves_index_untouched_on_touched_tree(tmp_path, isolated_git, offset):
    repo = _repo(tmp_path)
    cfgp = _setup(tmp_path, repo)
    for run in range(3):
        _touch(repo, "b.py", offset - run)
        before = _index_sha(repo)
        code, out, err = _main(["undo", "--config", str(cfgp), "--iter", "7"])
        assert code == 0 and "verdict: CLEAN" in out, out + err
        assert _index_sha(repo) == before, f"run {run + 1}: undo rewrote .git/index"


def test_eb9_control_plain_status_does_rewrite_index(tmp_path, isolated_git):
    # proves the fixture can detect a write: the same probe WITHOUT the flag refreshes
    # the stale stat entry and rewrites .git/index
    repo = _repo(tmp_path)
    _touch(repo, "b.py", -100)
    before = _index_sha(repo)
    assert "GIT_OPTIONAL_LOCKS" not in os.environ
    _g(repo, "status", "--porcelain", "--untracked-files=no")
    assert _index_sha(repo) != before
