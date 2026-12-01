"""Iteration 570 -- BLACK-BOX behavior tests: re-anchor test_iter447 EB3/EB4.

Spec under test: products/_platform/state/iter-570/pm.md (8 Expected Behaviors).

  EB1: test_iter447 gains a module-level `_shipped_index()` -> str: the
       PLATFORM_ROADMAP.md blob of the OLDEST commit (walking newest-first) that
       carries a `- iter 447 ` row; worktree text of the module's `INDEX` (read at
       call time) when git/history is unavailable or no commit carries the row.
  EB2: On real history its length equals the 447 ship's index length, which is
       <= 45,819 and >= 2,500 below 48,319.
  EB3: EB3's shrink reads `_shipped_index()` and survives +500 prose chars.
  EB4: EB4's headroom gain reads `_shipped_index()` and survives the padding.
  EB5: the wall / consistency pins still read the LIVE `INDEX`.
  EB6: two-sided -- new copy passes padded, HEAD's copy fails EB3 padded.
  EB7: duty-3 ledger rows for 570 are present; roadmap_ledger_gaps(...) == [].
  EB8: foundry.py / dispatcher.py untouched and importable.

ISOLATION CONTRACT (HONORED): written ONLY from the iter-570 PM spec, the tests/
directory (test_iter447 is the module under test), the two TRACKED roadmap files
and the product's public helpers.  foundry.py / dispatcher.py source,
engineer.md, reviewer.md, IMPLEMENTATION.patch and `git diff` were NOT read.

Every fixture lives in tmp_path or is a git blob of this repo's own tracked
history; no gitignored state is read.  No sha, no line number, no wall-clock.
"""

from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))

import foundry  # noqa: E402

INDEX = _ROOT / "PLATFORM_ROADMAP.md"
ARCHIVE = _ROOT / "PLATFORM_ROADMAP_ARCHIVE.md"
MODULE_447 = _ROOT / "tests" / "test_iter447_behavior.py"

ROW_447 = "- iter 447 "
PRE_MOVE_CHARS = 48319
HIDDEN_CAP = 45819
PAD = 500
PROSE = "Plain prose padding for the iter-570 re-anchor probe; no ledger row here. "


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


def _fresh_447(tag: str):
    """A private instance of the shipped test_iter447 (its own caches)."""
    return _load(MODULE_447, "_t570_447_%s" % tag)


def _padding(n: int) -> str:
    return "\n" + (PROSE * (n // len(PROSE) + 2))[: n - 1]


def _padded_live(tmp_path: pathlib.Path) -> pathlib.Path:
    """Live index + 500 plain prose chars (and at least past the hidden cap)."""
    live = INDEX.read_text(encoding="utf-8")
    target = max(len(live) + PAD, HIDDEN_CAP + PAD)
    text = live + _padding(target - len(live))
    assert len(text) == target
    assert not any(ln.startswith("- iter 999") for ln in text.splitlines())
    p = tmp_path / "PLATFORM_ROADMAP.md"
    p.write_text(text, encoding="utf-8")
    return p


def _blob(n: int, with_row: bool) -> str:
    head = "# Roadmap\n"
    row = (ROW_447 + "-- shipped stub row\n") if with_row else ""
    body = head + row
    return body + _padding(n - len(body))


def _scripted_git(shipped_len: int, calls: list | None = None):
    """History newest-first: c3 (row), c2 (row, the 447 ship), c1 (no row)."""
    blobs = {
        "c3": _blob(47000, True),
        "c2": _blob(shipped_len, True),
        "c1": _blob(PRE_MOVE_CHARS, False),
    }

    def fake(*args):
        if calls is not None:
            calls.append(args)
        if args and args[0] == "log":
            return "c3\nc2\nc1\n"
        if args and args[0] == "show":
            sha, _, path = args[1].partition(":")
            if path == "PLATFORM_ROADMAP.md":
                return blobs.get(sha)
            return ""  # archive blob: empty, not needed by EB3/EB4
        return None
    return fake


def _true_ship_len() -> int | None:
    """Independent oracle: pickaxe for the oldest commit adding the 447 row."""
    out = _git("log", "--reverse", "--format=%H", "-S" + ROW_447, "--",
               "PLATFORM_ROADMAP.md")
    if not out or not out.split():
        return None
    blob = _git("show", "%s:PLATFORM_ROADMAP.md" % out.split()[0])
    if blob is None or not any(ln.startswith(ROW_447) for ln in blob.splitlines()):
        return None
    return len(blob)


# --------------------------------------------------------------------------
# EB1: the helper exists, resolves oldest-carrying, falls back at call time
# --------------------------------------------------------------------------
def test_eb1_shipped_index_is_module_level_callable():
    mod = _fresh_447("eb1a")
    fn = getattr(mod, "_shipped_index", None)
    assert callable(fn), "test_iter447 has no module-level _shipped_index()"


def test_eb1_scripted_history_returns_oldest_carrying_blob(monkeypatch):
    mod = _fresh_447("eb1b")
    calls: list = []
    monkeypatch.setattr(mod, "_git", _scripted_git(45000, calls))
    got = mod._shipped_index()
    assert isinstance(got, str)
    assert len(got) == 45000, "expected the c2 (oldest-carrying) blob, got %d chars" % len(got)
    assert any(c and c[0] == "log" for c in calls), "helper never read git log"


def test_eb1_falls_back_to_monkeypatched_index_when_git_unavailable(monkeypatch, tmp_path):
    mod = _fresh_447("eb1c")
    p = tmp_path / "idx.md"
    p.write_text("x" * 100, encoding="utf-8")
    monkeypatch.setattr(mod, "_git", lambda *a: None)
    monkeypatch.setattr(mod, "INDEX", p)
    assert mod._shipped_index() == "x" * 100
    # read at CALL time, not cached: a second patch is honoured too
    p2 = tmp_path / "idx2.md"
    p2.write_text("y" * 37, encoding="utf-8")
    monkeypatch.setattr(mod, "INDEX", p2)
    assert mod._shipped_index() == "y" * 37


def test_eb1_falls_back_when_no_commit_carries_the_row(monkeypatch, tmp_path):
    mod = _fresh_447("eb1d")
    p = tmp_path / "idx.md"
    p.write_text("z" * 321, encoding="utf-8")
    no_row = _blob(46000, False)
    monkeypatch.setattr(mod, "_git", lambda *a: "c2\nc1\n" if a[0] == "log" else no_row)
    monkeypatch.setattr(mod, "INDEX", p)
    assert mod._shipped_index() == "z" * 321


# --------------------------------------------------------------------------
# EB2: real history -> the 447 ship's index
# --------------------------------------------------------------------------
def test_eb2_real_history_matches_the_447_ship():
    want = _true_ship_len()
    if want is None:
        pytest.skip("no git history carrying the iter-447 row -- missing INFRA")
    mod = _fresh_447("eb2")
    got = len(mod._shipped_index())
    assert got == want, "_shipped_index() is %d chars, the 447 ship's index is %d" % (got, want)
    assert got <= HIDDEN_CAP
    assert PRE_MOVE_CHARS - got >= 2500


# --------------------------------------------------------------------------
# EB3 / EB4: re-anchored pins survive +500 prose chars (real git history)
# --------------------------------------------------------------------------
def test_eb3_eb4_pass_on_padded_live_index_real_history(monkeypatch, tmp_path):
    if _true_ship_len() is None:
        pytest.skip("no git history carrying the iter-447 row -- missing INFRA")
    mod = _fresh_447("eb34")
    monkeypatch.setattr(mod, "INDEX", _padded_live(tmp_path))
    mod.test_eb3_index_shrank_by_at_least_2500_chars()
    mod.test_eb4_headroom_increased_by_at_least_2500()


# --------------------------------------------------------------------------
# EB5: wall + consistency pins still read the LIVE INDEX
# --------------------------------------------------------------------------
def test_eb5_wall_pin_reds_on_a_live_index_over_54000(monkeypatch, tmp_path):
    mod = _fresh_447("eb5a")
    p = tmp_path / "big.md"
    p.write_text(_blob(54500, True), encoding="utf-8")
    monkeypatch.setattr(mod, "INDEX", p)
    with pytest.raises(AssertionError):
        mod.test_eb4_index_is_under_the_hard_wall()


def test_eb5_wall_and_consistency_measure_the_live_index(monkeypatch, tmp_path):
    mod = _fresh_447("eb5b")
    p = tmp_path / "live.md"
    text = _blob(41234, True)
    p.write_text(text, encoding="utf-8")
    monkeypatch.setattr(mod, "INDEX", p)
    monkeypatch.setattr(mod, "_git", _scripted_git(45000))  # shipped != live
    seen: list = []
    real = foundry.roadmap_index_budget

    def spy(t, *a, **k):
        seen.append(len(t))
        return real(t, *a, **k)
    monkeypatch.setattr(foundry, "roadmap_index_budget", spy)
    mod.test_eb4_index_is_under_the_hard_wall()
    mod.test_eb4_headroom_is_consistent()
    assert seen == [41234, 41234], "wall/consistency read %r, not the live INDEX" % seen
    seen.clear()
    mod.test_eb4_headroom_increased_by_at_least_2500()
    assert seen == [45000], "EB4 gain read %r, not _shipped_index()" % seen


# --------------------------------------------------------------------------
# EB6: two-sided
# --------------------------------------------------------------------------
def test_eb6a_scripted_447_shape_passes_padded(monkeypatch, tmp_path):
    mod = _fresh_447("eb6a")
    monkeypatch.setattr(mod, "INDEX", _padded_live(tmp_path))
    monkeypatch.setattr(mod, "_git", _scripted_git(45636))
    monkeypatch.setattr(mod, "_BASELINE_CACHE", [])
    mod.test_eb3_index_shrank_by_at_least_2500_chars()
    mod.test_eb4_headroom_increased_by_at_least_2500()


def test_eb6a_control_a_short_shrink_still_reds(monkeypatch, tmp_path):
    """Defect control: the re-anchored pins are not vacuous -- a 447 ship that
    freed only ~2,300 chars reds both, whatever the live tree says."""
    mod = _fresh_447("eb6ctl")
    monkeypatch.setattr(mod, "INDEX", _padded_live(tmp_path))
    monkeypatch.setattr(mod, "_git", _scripted_git(46000))
    monkeypatch.setattr(mod, "_BASELINE_CACHE", [])
    with pytest.raises(AssertionError):
        mod.test_eb3_index_shrank_by_at_least_2500_chars()
    with pytest.raises(AssertionError):
        mod.test_eb4_headroom_increased_by_at_least_2500()


def test_eb6b_head_copy_fails_eb3_on_padded_live(monkeypatch, tmp_path):
    src = _git("show", "HEAD:tests/test_iter447_behavior.py")
    if src is None:
        pytest.skip("git / HEAD unavailable -- missing INFRA")
    if "def _shipped_index" in src:
        pytest.skip("HEAD's test_iter447 already carries the re-anchor")
    d = tmp_path / "tests"
    d.mkdir()
    f = d / "head_test_iter447.py"
    f.write_text(src, encoding="utf-8")
    old = _load(f, "_t570_447_head")
    monkeypatch.setattr(old, "INDEX", _padded_live(tmp_path))
    monkeypatch.setattr(old, "_git", _scripted_git(45636))
    monkeypatch.setattr(old, "_BASELINE_CACHE", [])
    with pytest.raises(AssertionError):
        old.test_eb3_index_shrank_by_at_least_2500_chars()


# --------------------------------------------------------------------------
# EB7: duty-3 ledger
# --------------------------------------------------------------------------
def test_eb7_index_row_and_archive_bullet():
    idx = INDEX.read_text(encoding="utf-8")
    arc = ARCHIVE.read_text(encoding="utf-8")
    rows = [ln for ln in idx.splitlines() if ln.startswith("- iter 570 ")]
    assert len(rows) == 1, "expected one `- iter 570 ` row, got %d" % len(rows)
    assert len(rows[0]) <= 120, "row is %d chars" % len(rows[0])
    bullets = [ln for ln in arc.splitlines() if ln.startswith("- **iter 570 ")]
    assert len(bullets) == 1, "expected one `- **iter 570 ` bullet, got %d" % len(bullets)
    assert foundry.roadmap_ledger_gaps(idx, arc, (570,)) == []


def test_eb7_ledger_oracle_flips_without_the_records():
    idx = INDEX.read_text(encoding="utf-8")
    arc = ARCHIVE.read_text(encoding="utf-8")
    idx2 = "\n".join(ln for ln in idx.splitlines() if not ln.startswith("- iter 570 "))
    arc2 = "\n".join(ln for ln in arc.splitlines() if not ln.startswith("- **iter 570 "))
    assert foundry.roadmap_ledger_gaps(idx2, arc2, (570,)) == [570]


# --------------------------------------------------------------------------
# EB8: shipping modules untouched and importable
# --------------------------------------------------------------------------
def test_eb8_import_foundry_and_dispatcher():
    proc = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"],
                          cwd=str(_ROOT), capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr


def _pre_ship_scope_live() -> bool:
    """True only while iter 570's own ledger row is not yet in HEAD's roadmap.

    WHY: "foundry.py / dispatcher.py uncommitted-clean" is a scope check for
    570's test-only change. Once 570 ships, HEAD carries its row and a LATER
    iteration's legitimate code edit must not turn this red (the test_iter544
    b10 pattern; iter 571's matcher fix was the first to trip it)."""
    text = _git("show", "HEAD:PLATFORM_ROADMAP.md")
    return text is not None and "- iter 570 " not in text


def test_eb8_shipping_modules_have_no_uncommitted_change():
    if not _pre_ship_scope_live():
        pytest.skip("iter 570 already shipped; scope check is inert")
    out = _git("status", "--porcelain", "--", "foundry.py", "dispatcher.py")
    if out is None:
        pytest.skip("git unavailable -- missing INFRA")
    assert out.strip() == "", "foundry.py / dispatcher.py modified: %r" % out
