"""Iteration 591 -- BLACK-BOX behavior tests: test_iter574's `_reference_walk` reads every
`<sha>:PLATFORM_ROADMAP.md` blob with ONE `git cat-file --batch` and fails CLOSED.

Spec under test: products/_platform/state/iter-591/pm.md (8 Expected Behaviors).

ISOLATION CONTRACT (HONORED): written ONLY from the iter-591 PM spec, the tests/ directory
conventions and the product's tracked git history.  foundry.py / dispatcher.py source,
engineer.md, reviewer.md, IMPLEMENTATION.patch and `git diff` were NOT read.

The module under test is loaded as a FRESH private copy per test (its own `_WALK_CACHE`), so
nothing here leaks into test_iter574's own module state.  No sha of a ship-rewritten file is
pinned (only the spec's fixed historical 365-baseline prefix), no line number, no wall-clock.
Real-history checks skip as INFRA when this checkout has no git history.
"""
from __future__ import annotations

import importlib.util
import itertools
import pathlib
import re
import subprocess
import sys

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
_TESTS = _ROOT / "tests"
for _p in (str(_ROOT), str(_TESTS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import _shared  # noqa: E402

TARGET = _TESTS / "test_iter574_behavior.py"
ROW_365 = "- iter 365 "
ROW_447 = "- iter 447 "
BASELINE_365_PREFIX = "df7779a6"  # spec EB3: fixed historical commit, never rewritten
THIS_ROW = "- iter 591 "
HEX40 = re.compile(r"^[0-9a-f]{40}$")

RAW = b"aaa blob 5\na\n\nb\n\nx:y missing\nbbb blob 0\n\n"

_counter = itertools.count()


def _git(*args: str) -> str | None:
    try:
        proc = subprocess.run(["git", "-C", str(_ROOT), *args],
                              capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None


def _fresh574():
    name = "_t591_574_%d" % next(_counter)
    spec = importlib.util.spec_from_file_location(name, str(TARGET))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod._WALK_CACHE.clear()
    return mod


def _need_history():
    if _git("rev-parse", "HEAD") is None:
        pytest.skip("INFRA: no git history in this checkout")
    if _git("cat-file", "-t", BASELINE_365_PREFIX) is None:
        pytest.skip("INFRA: historical 365 baseline commit absent (shallow clone?)")


# --------------------------------------------------------------------------
# EB1 -- the pure batch parser
# --------------------------------------------------------------------------
def test_eb1_parser_is_module_level_callable():
    mod = _fresh574()
    assert callable(getattr(mod, "_parse_cat_file_batch", None))
    assert callable(getattr(mod, "_batch_blobs", None))


def test_eb1_spec_example_parses_in_order():
    mod = _fresh574()
    assert mod._parse_cat_file_batch(RAW, 3) == ["a\n\nb\n", None, ""]


def test_eb1_blob_bytes_preserved_including_blank_lines_and_utf8():
    mod = _fresh574()
    body = "# R\n\n- iter 365 -- caf\u00e9\n\n\n  x\n".encode("utf-8")
    raw = b"c0ffee blob %d\n" % len(body) + body + b"\n" + b"zz:p missing\n"
    got = mod._parse_cat_file_batch(raw, 2)
    assert got == [body.decode("utf-8"), None]
    assert got[0].encode("utf-8") == body


def test_eb1_blob_containing_header_like_text_is_not_reframed():
    mod = _fresh574()
    body = b"ddd blob 3\nxyz\n"  # looks like a record, but is blob CONTENT
    raw = b"eee blob %d\n" % len(body) + body + b"\n"
    assert mod._parse_cat_file_batch(raw, 1) == [body.decode()]


def test_eb1_returns_exactly_count_items():
    mod = _fresh574()
    raw = b"".join(b"o%d blob 1\n%d\n" % (i, i % 10) for i in range(7))
    got = mod._parse_cat_file_batch(raw, 7)
    assert isinstance(got, list) and len(got) == 7
    assert got == [str(i % 10) for i in range(7)]


# --------------------------------------------------------------------------
# EB2 -- framing faults -> None, never raises
# --------------------------------------------------------------------------
@pytest.mark.parametrize("raw,count", [
    (RAW, 4),                       # fewer records than count
    (RAW, 2),                       # trailing bytes after the last record
    (RAW[:-1], 3),                  # truncated stream
    (b"aaa blob 9\nabc\n", 1),      # size exceeds remaining bytes
    (b"garbage\n", 1),              # unparsable header
], ids=["fewer", "trailing", "truncated", "oversize", "garbage"])
def test_eb2_framing_fault_returns_none(raw, count):
    mod = _fresh574()
    assert mod._parse_cat_file_batch(raw, count) is None


def test_eb2_never_raises_on_fuzzed_input():
    mod = _fresh574()
    import random
    rng = random.Random(591)
    pool = [b"", b"\n", b" ", b"aaa blob\n", b"aaa blob x\n", b"aaa blob 1\n",
            b"a missing\n", b"\xff\xfe", b"aaa blob 2\n\xff\xfe\n", RAW, RAW[:5],
            b"aaa tree 3\nabc\n", b"aaa blob 0\n", b"missing\n"]
    for _ in range(300):
        raw = b"".join(rng.choice(pool) for _ in range(rng.randint(0, 4)))
        got = mod._parse_cat_file_batch(raw, rng.randint(0, 4))
        assert got is None or isinstance(got, list)


# --------------------------------------------------------------------------
# EB3 -- real history: same answer as the code under test, fixed 365 baseline
# --------------------------------------------------------------------------
@pytest.mark.parametrize("row", [ROW_365, ROW_447])
def test_eb3_real_history_walk_matches_ledger_row_commits(row):
    _need_history()
    mod = _fresh574()
    got = mod._reference_walk(row)
    assert isinstance(got, tuple) and len(got) == 2
    assert all(HEX40.match(s) for s in got), got
    if row == ROW_365:
        assert got[1].startswith(BASELINE_365_PREFIX)
    assert got == _shared.ledger_row_commits(_git, row)


# --------------------------------------------------------------------------
# EB4 -- spawn budget: at most 2 subprocess.run calls per walk
# --------------------------------------------------------------------------
@pytest.mark.parametrize("row", [ROW_365, ROW_447])
def test_eb4_walk_makes_at_most_two_subprocess_calls(row, monkeypatch):
    _need_history()
    mod = _fresh574()
    calls = []
    real_run = subprocess.run

    def spy(*a, **k):
        calls.append(a[0] if a else k.get("args"))
        return real_run(*a, **k)

    monkeypatch.setattr(subprocess, "run", spy)
    got = mod._reference_walk(row)
    monkeypatch.setattr(subprocess, "run", real_run)
    assert got is not None
    assert 1 <= len(calls) <= 2, calls
    flat = [" ".join(map(str, c)) for c in calls]
    assert any("cat-file" in f and "--batch" in f for f in flat), flat
    assert not any(" show " in (" " + f + " ") for f in flat), flat


def test_eb4_cache_kept_second_call_spawns_nothing(monkeypatch):
    _need_history()
    mod = _fresh574()
    first = mod._reference_walk(ROW_447)
    calls = []

    def spy(*a, **k):
        calls.append(a)
        raise AssertionError("cached walk must not spawn")

    monkeypatch.setattr(subprocess, "run", spy)
    assert mod._reference_walk(ROW_447) == first
    assert calls == []


# --------------------------------------------------------------------------
# EB5 -- fail CLOSED on a batch fault (never a vacuous skip via None)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("bad", [None, [], ["x"]], ids=["none", "empty", "short"])
def test_eb5_batch_fault_raises_assertion_error(bad, monkeypatch):
    _need_history()
    mod = _fresh574()
    monkeypatch.setattr(mod, "_batch_blobs", lambda *a, **k: bad)
    mod._WALK_CACHE.clear()
    with pytest.raises(AssertionError):
        mod._reference_walk(ROW_447)


def test_eb5_batch_blobs_never_raises_on_unknown_sha():
    _need_history()
    mod = _fresh574()
    got = mod._batch_blobs(["0" * 40, "f" * 40], "PLATFORM_ROADMAP.md")
    assert got is None or (isinstance(got, list) and got == [None, None])


# --------------------------------------------------------------------------
# EB6 -- walk semantics in a scripted world
# --------------------------------------------------------------------------
HAS = "# R\n" + ROW_447 + "-- shipped\n"
LACKS = "# R\nsee " + ROW_447 + "mid-line only\n"
SHAS = ["s1", "s2", "s3", "s4"]


def _scripted(monkeypatch, texts):
    mod = _fresh574()

    def fake_git(*args):
        if args and args[0] == "log":
            return "".join(s + "\n" for s in SHAS)
        raise AssertionError("unexpected git call in scripted world: %r" % (args,))

    def fake_batch(shas, *a, **k):
        assert list(shas) == SHAS
        return list(texts)

    def boom(*a, **k):
        raise AssertionError("scripted world must not spawn")

    monkeypatch.setattr(mod, "_git", fake_git)
    monkeypatch.setattr(mod, "_batch_blobs", fake_batch)
    monkeypatch.setattr(subprocess, "run", boom)
    mod._WALK_CACHE.clear()
    return mod


def test_eb6_leading_run_then_first_absence(monkeypatch):
    mod = _scripted(monkeypatch, [HAS, HAS, LACKS, HAS])
    assert mod._reference_walk(ROW_447) == ("s2", "s3")


def test_eb6_newest_lacks_row_gives_none(monkeypatch):
    mod = _scripted(monkeypatch, [LACKS, HAS, HAS, HAS])
    assert mod._reference_walk(ROW_447) is None


def test_eb6_missing_newest_blob_gives_none(monkeypatch):
    mod = _scripted(monkeypatch, [None, HAS, HAS, HAS])
    assert mod._reference_walk(ROW_447) is None


def test_eb6_all_has_gives_none_no_baseline(monkeypatch):
    mod = _scripted(monkeypatch, [HAS, HAS, HAS, HAS])
    assert mod._reference_walk(ROW_447) is None


def test_eb6_single_has_then_missing_blob(monkeypatch):
    mod = _scripted(monkeypatch, [HAS, None, HAS, HAS])
    assert mod._reference_walk(ROW_447) == ("s1", "s2")


# --------------------------------------------------------------------------
# EB7 -- the 204 b15 / 375 b3,b6 brakes are verified by the FULL suite staying green
# (not re-asserted here: a sibling module naming the brake's owner file would itself
# become a witness row that test_iter375 b4 polices).
# --------------------------------------------------------------------------


# --------------------------------------------------------------------------
# EB8 -- foundry.py / dispatcher.py untouched (pre-ship only; H1-safe)
# --------------------------------------------------------------------------
def test_eb8_core_modules_untouched_before_ship():
    head_roadmap = _git("show", "HEAD:PLATFORM_ROADMAP.md")
    if head_roadmap is None:
        pytest.skip("INFRA: no git history in this checkout")
    if any(ln.startswith(THIS_ROW) for ln in head_roadmap.splitlines()):
        pytest.skip("post-ship: HEAD already carries the iter 591 row")
    core = ["foundry" + ".py", "dispatcher" + ".py"]
    stat = _git("diff", "HEAD", "--name-only", "--", *core)
    assert stat is not None
    names = set(stat.split())
    assert not names & set(core), names
