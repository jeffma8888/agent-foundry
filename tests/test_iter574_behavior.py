"""Iteration 574 -- BLACK-BOX behavior tests: `ledger_row_commits` pickaxe fast path.

Spec under test: products/_platform/state/iter-574/pm.md (8 Expected Behaviors).

  EB1: tests/_shared.py exposes `ledger_row_commits(git, row, path="PLATFORM_ROADMAP.md")`
       -> (introduced, baseline) of non-empty strings, or None; never raises.
  EB2: on real history it equals a restated newest-first walk (rows 365, 447).
  EB3: at most 8 git calls per resolution on real history.
  EB4: two-sided verification (a)-(d) -> None; (e) all checks pass -> (hit, parent).
  EB5: test_iter570's scripted git still drives 447's `_shipped_index()` to c2.
  EB6: git-less behaviour unchanged (447 -> worktree INDEX, 365 -> None / skip).
  EB8: real-history readings of 365 / 447 unchanged.
  (EB7, the PATH spawn census, is reported with figures, not pinned here: H2.)

ISOLATION CONTRACT (HONORED): written ONLY from the iter-574 PM spec, the tests/
directory and the TRACKED roadmap files.  foundry.py / dispatcher.py source,
engineer.md, reviewer.md, IMPLEMENTATION.patch and `git diff` were NOT read.

No sha of a ship-rewritten file is pinned except the spec's fixed historical
365 baseline prefix; no line number; no wall-clock.  Fixtures are scripted fakes
or this repo's own tracked git history (skip as INFRA when it is absent).
"""

from __future__ import annotations

import importlib.util
import inspect
import pathlib
import random
import subprocess
import sys

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
_TESTS = _ROOT / "tests"
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_TESTS))

import _shared  # noqa: E402

PATH = "PLATFORM_ROADMAP.md"
ROW_365 = "- iter 365 "
ROW_447 = "- iter 447 "
BASELINE_365_PREFIX = "df7779a6"  # spec EB8: fixed historical commit, never rewritten
THIS_ROW = "- iter 574 "


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _git(*args: str) -> str | None:
    try:
        proc = subprocess.run(["git", "-C", str(_ROOT), *args],
                              capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _fresh(num: int, tag: str):
    return _load(_TESTS / ("test_iter%d_behavior.py" % num), "_t574_%d_%s" % (num, tag))


def _has_row(text: str | None, row: str) -> bool:
    return bool(text) and any(ln.startswith(row) for ln in text.splitlines())


_WALK_CACHE: dict = {}


def _parse_cat_file_batch(raw: bytes, count: int) -> list[str | None] | None:
    """Pure: split `git cat-file --batch` stdout into `count` texts, in order.

    `<oid> blob <size>\\n<size bytes>\\n` -> the decoded blob; `<obj> missing\\n`
    -> None.  Returns None (never raises) on a short, truncated or mis-framed
    stream, or on trailing bytes after the last record.
    """
    blobs: list[str | None] = []
    i = 0
    try:
        for _ in range(count):
            j = raw.index(b"\n", i)
            head, i = raw[i:j].decode("utf-8", "replace"), j + 1
            if head.endswith(" missing"):
                blobs.append(None)
                continue
            size = int(head.split()[2])
            if raw[i + size:i + size + 1] != b"\n":
                return None
            blobs.append(raw[i:i + size].decode("utf-8", "replace"))
            i += size + 1
    except (ValueError, IndexError):
        return None
    return blobs if i == len(raw) else None


def _batch_blobs(shas: list[str], path: str) -> list[str | None] | None:
    """Every `<sha>:<path>` blob from ONE `git cat-file --batch` spawn, or None.

    WHY: a per-sha `git show` walk costs one spawn per shipped iteration and
    grows forever; one batch read keeps the oracle O(1) in spawns.
    """
    req = "".join("%s:%s\n" % (sha, path) for sha in shas).encode()
    try:
        proc = subprocess.run(["git", "-C", str(_ROOT), "cat-file", "--batch"],
                              input=req, capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return _parse_cat_file_batch(proc.stdout, len(shas))


def _reference_walk(row: str):
    """Restated spec walk: newest-first file history; leading run carrying the row."""
    if row in _WALK_CACHE:
        return _WALK_CACHE[row]
    out = _git("log", "--format=%H", "--", PATH)
    result = None
    if out and out.split():
        shas = out.split()
        blobs = _batch_blobs(shas, PATH)
        # Fail CLOSED: a git or framing fault is RED, never a vacuous skip.
        assert blobs is not None and len(blobs) == len(shas), \
            "cat-file --batch read %r blobs for %d shas" % (blobs and len(blobs), len(shas))
        introduced = None
        for sha, blob in zip(shas, blobs):
            if _has_row(blob, row):
                introduced = sha
                continue
            if introduced is not None:
                result = (introduced, sha)
            break
    _WALK_CACHE[row] = result
    return result


def _need_row_at_head(row: str):
    """Cheap INFRA guard (one git call): HEAD's index still carries the row."""
    if not _has_row(_git("show", "HEAD:" + PATH), row):
        pytest.skip("git history lacks %r at HEAD -- missing INFRA" % row)


def _need_walk(row: str):
    got = _reference_walk(row)
    if got is None:
        pytest.skip("git history lacks a leading run carrying %r -- missing INFRA" % row)
    return got


def _fake_git(hits, parents, newest, blobs, calls=None):
    """Scripted git: pickaxe (`log -S`), file-parent (`log -1 ... <sha>^`),
    newest file-commit (`log -1 -- path`) and `show <sha>:<path>`."""
    known = set(blobs) | set(parents) | set(hits) | {newest}

    def fake(*args):
        if calls is not None:
            calls.append(args)
        if not args:
            return None
        if args[0] == "log":
            if any(a.startswith("-S") or a.startswith("-G") for a in args):
                order = list(hits)
                if "--reverse" in args:
                    order.reverse()
                return "".join(h + "\n" for h in order)
            refs = [a for a in args if any(a.startswith(k) for k in known if k)]
            if refs:
                sha = next(k for k in known if k and refs[0].startswith(k))
                p = parents.get(sha)
                return (p + "\n") if p else ""
            return newest + "\n"
        if args[0] == "show":
            sha, _, _p = args[-1].partition(":")
            return blobs.get(sha)
        return None
    return fake


ROW_LINE = ROW_447 + "-- shipped row\n"


def _good_world():
    blobs = {
        "h2": "# R\n" + ROW_LINE,
        "h1": "# R\nnothing\n",
        "p2": "# R\nno row here\n",
        "top": "# R\n" + ROW_LINE + "more\n",
    }
    return dict(hits=["h2", "h1"], parents={"h2": "p2", "h1": "p1"},
                newest="top", blobs=blobs)


# --------------------------------------------------------------------------
# EB1: exists, signature, never raises
# --------------------------------------------------------------------------
def test_eb1_ledger_row_commits_is_module_level_callable():
    fn = getattr(_shared, "ledger_row_commits", None)
    assert callable(fn), "tests/_shared.py has no ledger_row_commits"
    params = inspect.signature(fn).parameters
    names = list(params)
    assert names[:3] == ["git", "row", "path"], names
    assert params["path"].default == PATH


@pytest.mark.parametrize("ret", [None, "", "   \n\t \n"])
def test_eb1_degenerate_git_output_yields_none(ret):
    assert _shared.ledger_row_commits(lambda *a: ret, ROW_447) is None


def test_eb1_show_returning_none_yields_none():
    w = _good_world()
    base = _fake_git(**w)

    def git(*a):
        return None if a and a[0] == "show" else base(*a)
    assert _shared.ledger_row_commits(git, ROW_447) is None


def test_eb1_never_raises_on_fuzzed_git_output():
    rng = random.Random(574)
    pool = [None, "", " ", "\n", "h2\n", "h2\nh1\n", "zz\n\n", ROW_LINE,
            "# R\n" + ROW_LINE, "see - iter 447 x\n", "\x00\xff", "a:b:c\n",
            "-\n", "^\n", "h2^\n", "%H\n", "x" * 5000]
    for _ in range(400):
        table: dict = {}

        def git(*a, table=table):
            key = a
            if key not in table:
                table[key] = rng.choice(pool)
            return table[key]
        got = _shared.ledger_row_commits(git, ROW_447)
        assert got is None or (isinstance(got, tuple) and len(got) == 2
                               and all(isinstance(s, str) and s for s in got)), got


def test_eb1_pure_over_git_seam_no_subprocess(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("ledger_row_commits spawned a subprocess")
    monkeypatch.setattr(subprocess, "run", boom)
    monkeypatch.setattr(subprocess, "Popen", boom)
    monkeypatch.setattr(subprocess, "check_output", boom)
    assert _shared.ledger_row_commits(_fake_git(**_good_world()), ROW_447) == ("h2", "p2")


# --------------------------------------------------------------------------
# EB2 / EB3: real history equals the restated walk, within the call budget
# --------------------------------------------------------------------------
@pytest.mark.parametrize("row", [ROW_365, ROW_447])
def test_eb2_real_history_matches_reference_walk(row):
    want = _need_walk(row)
    got = _shared.ledger_row_commits(_git, row)
    assert got == want, "pickaxe %r != walk %r for %r" % (got, want, row)


@pytest.mark.parametrize("row", [ROW_365, ROW_447])
def test_eb3_resolution_budget_at_most_8_git_calls(row):
    _need_row_at_head(row)
    calls: list = []

    def spy(*a):
        calls.append(a)
        return _git(*a)
    got = _shared.ledger_row_commits(spy, row)
    assert got is not None
    assert len(calls) <= 8, "%d git calls for %r: %r" % (len(calls), row, calls)


# --------------------------------------------------------------------------
# EB4: two-sided verification on a scripted history
# --------------------------------------------------------------------------
def test_eb4a_empty_pickaxe_returns_none():
    w = _good_world()
    w["hits"] = []
    assert _shared.ledger_row_commits(_fake_git(**w), ROW_447) is None


def test_eb4b_mid_line_row_only_returns_none():
    w = _good_world()
    w["blobs"]["h2"] = "# R\nsee - iter 447 x\n"
    assert _shared.ledger_row_commits(_fake_git(**w), ROW_447) is None


def test_eb4c_parent_also_carries_row_returns_none():
    w = _good_world()
    w["blobs"]["p2"] = "# R\n" + ROW_LINE
    assert _shared.ledger_row_commits(_fake_git(**w), ROW_447) is None


def test_eb4d_newest_file_commit_lacks_row_returns_none():
    w = _good_world()
    w["blobs"]["top"] = "# R\nrow archived; see - iter 447 x\n"
    assert _shared.ledger_row_commits(_fake_git(**w), ROW_447) is None


def test_eb4e_all_checks_pass_returns_hit_and_parent():
    calls: list = []
    got = _shared.ledger_row_commits(_fake_git(**_good_world(), calls=calls), ROW_447)
    assert got == ("h2", "p2"), got
    assert any(c and c[0] == "log" and any(a.startswith("-S") for a in c) for c in calls), \
        "no pickaxe (`log -S`) call was made: %r" % calls


def test_eb4e_custom_path_is_threaded_into_git_calls():
    calls: list = []
    got = _shared.ledger_row_commits(_fake_git(**_good_world(), calls=calls), ROW_447,
                                     path="OTHER_INDEX.md")
    assert got == ("h2", "p2")
    flat = " ".join(" ".join(c) for c in calls)
    assert "OTHER_INDEX.md" in flat
    assert PATH not in flat, "default path leaked into a custom-path resolution"


# --------------------------------------------------------------------------
# EB5: test_iter570's scripted git still resolves the walk's c2 blob
# --------------------------------------------------------------------------
def test_eb5_570_scripted_git_still_returns_c2_blob(monkeypatch):
    m570 = _fresh(570, "eb5")
    m447 = _fresh(447, "eb5")
    monkeypatch.setattr(m447, "_git", m570._scripted_git(45000))
    assert len(m447._shipped_index()) == 45000
    assert _shared.ledger_row_commits(m570._scripted_git(45000), ROW_447) is None


def test_eb5_test_iter570_is_byte_unchanged_against_head():
    head_roadmap = _git("show", "HEAD:" + PATH)
    if head_roadmap is None:
        pytest.skip("no git history -- missing INFRA")
    if _has_row(head_roadmap, THIS_ROW):
        pytest.skip("iter 574 already shipped; HEAD-relative check is pre-ship only")
    head = _git("show", "HEAD:tests/test_iter570_behavior.py")
    if head is None:
        pytest.skip("HEAD has no test_iter570 -- missing INFRA")
    live = (_TESTS / "test_iter570_behavior.py").read_text(encoding="utf-8")
    assert live == head, "test_iter570_behavior.py was modified"


# --------------------------------------------------------------------------
# EB6: git-less behaviour unchanged
# --------------------------------------------------------------------------
def test_eb6_447_no_git_returns_live_index_text_at_call_time(monkeypatch, tmp_path):
    m447 = _fresh(447, "eb6")
    monkeypatch.setattr(m447, "_git", lambda *a: None)
    p = tmp_path / "idx.md"
    p.write_text("q" * 77, encoding="utf-8")
    monkeypatch.setattr(m447, "INDEX", p)
    assert m447._shipped_index() == "q" * 77
    p2 = tmp_path / "idx2.md"
    p2.write_text("w" * 12, encoding="utf-8")
    monkeypatch.setattr(m447, "INDEX", p2)
    assert m447._shipped_index() == "w" * 12


def test_eb6_365_no_git_baseline_none_and_need_baseline_skips(monkeypatch):
    m365 = _fresh(365, "eb6")
    monkeypatch.setattr(m365, "_git", lambda *a: None)
    m365._BASELINE_CACHE.clear()
    assert m365._baseline() is None
    with pytest.raises(pytest.skip.Exception):
        m365._need_baseline()


def test_eb6_fast_path_routes_through_module_git_seam(monkeypatch):
    """monkeypatch of the module `_git` governs the fast path too (bare-name lookup)."""
    m365 = _fresh(365, "eb6seam")
    calls: list = []

    def spy(*a):
        calls.append(a)
        return None
    monkeypatch.setattr(m365, "_git", spy)
    m365._BASELINE_CACHE.clear()
    assert m365._baseline() is None
    assert calls, "module _baseline() never consulted its patched _git seam"


# --------------------------------------------------------------------------
# EB8: real-history readings unchanged
# --------------------------------------------------------------------------
def test_eb8_365_baseline_is_the_fixed_historical_commit():
    _need_row_at_head(ROW_365)
    m365 = _fresh(365, "eb8")
    got = m365._baseline()
    assert got is not None
    assert isinstance(got, tuple) and len(got) == 3
    sha, blob, arc = got
    assert sha.startswith(BASELINE_365_PREFIX), sha
    assert isinstance(blob, str) and blob and isinstance(arc, str)
    assert not _has_row(blob, ROW_365)
    assert blob == _git("show", "%s:%s" % (sha, PATH))


def test_eb8_447_shipped_index_equals_570_true_ship_len():
    _need_row_at_head(ROW_447)
    m570 = _fresh(570, "eb8")
    want = m570._true_ship_len()
    if want is None:
        pytest.skip("no 447 ship in history -- missing INFRA")
    m447 = _fresh(447, "eb8")
    got = m447._shipped_index()
    assert len(got) == want
    assert _has_row(got, ROW_447)
