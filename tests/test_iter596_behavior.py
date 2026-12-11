"""Iteration 596 -- BLACK-BOX behavior tests: stage_budget_line loses its inert
`warnings` suppressor (and foundry.py its only `import warnings`), and the
stage-budget / cap-saturation / inflight lines call 600s a SOFT TARGET and name
the real run_stage kill (`STAGE_TIMEOUT`) instead of a "hard cap".

Spec under test: products/_platform/state/iter-596/pm.md, Expected Behaviors 1-8.

ISOLATION CONTRACT (HONORED): written ONLY from that PM spec, the conventions
already under tests/ (test_iter164_behavior.py's group/summary stubs and seam
helper, test_iter240_behavior.py's dispatcher.out line builders and inflight seam),
and the product's OWN observable surface (importing foundry and calling its public
names; an AST walk of foundry.py for behavior 1, which the spec names explicitly).
I did NOT read the implementation logic, engineer.md, reviewer.md, or any git diff.

Fresh-clone safe: every log is built in tmp_path or a scripted seam; nothing reads
the ambient (gitignored) dispatcher.out. No git, no network, no wall-clock bounds.
"""

from __future__ import annotations

import ast
import pathlib
import subprocess
import sys
import warnings

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import foundry  # noqa: E402
import dispatcher  # noqa: E402,F401  (import-safety probe)

MID = "\u00b7"
TEAM = "demo"
BANNED_WARN = ("hard cap", "shrink the bite", "split the stage", "passed by luck")


# --------------------------------------------------------------------------
# stubs + helpers (test_iter164 / test_iter240 conventions)
# --------------------------------------------------------------------------
class _G:
    def __init__(self, stage, median_s, timeouts=0, count=1):
        self.stage = stage
        self.median_s = median_s
        self.timeouts = timeouts
        self.count = count


class _S:
    def __init__(self, *groups):
        self.groups = tuple(groups)
        self.limit = None


def _cfg(**over):
    kw = dict(name=TEAM, repo="/no/such/repo", allowed_push_repo=TEAM)
    kw.update(over)
    return foundry.ProductConfig(**kw)


def _seam(monkeypatch, result):
    def fake(*a, **kw):
        if callable(result) and not isinstance(result, _S):
            return result()
        return result

    monkeypatch.setattr(foundry, "gather_stage_times", fake)


def _line(monkeypatch, tmp_path, summary):
    _seam(monkeypatch, summary)
    return foundry.stage_budget_line(_cfg(), log_path=tmp_path / "dispatcher.out")


def _shape(line):
    assert isinstance(line, str) and line.strip()
    assert "\n" not in line
    assert line.startswith("stage-budget:"), line


def _start(ts, stage, attempt=1, team=TEAM, it=596):
    return f"- `{ts}` [{team}] iter {it} {MID} **{stage}** attempt {attempt} started"


def _produced(ts, stage, fname="out.md", team=TEAM, it=596):
    return f"- `{ts}` [{team}] iter {it} {MID} {stage} produced `{fname}`"


# ==========================================================================
# Behavior 1 -- imports OK, no `warnings` import / attribute use in foundry.py
# ==========================================================================
def test_b1_foundry_and_dispatcher_import_in_a_fresh_interpreter():
    r = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"],
                       cwd=str(_ROOT), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_b1_foundry_has_no_warnings_import_or_attribute_access():
    tree = ast.parse((_ROOT / "foundry.py").read_text(encoding="utf-8"))
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            hits += [a.name for a in node.names if a.name.split(".")[0] == "warnings"]
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] == "warnings":
                hits.append(f"from {node.module}")
        elif isinstance(node, ast.Attribute):
            if isinstance(node.value, ast.Name) and node.value.id == "warnings":
                hits.append(f"warnings.{node.attr} @ line {node.lineno}")
    assert hits == [], hits


# ==========================================================================
# Behavior 2 -- one newline-free line, never raises (incl. warnings-as-errors)
# ==========================================================================
def test_b2_seam_raising_gives_unknown_line(monkeypatch, tmp_path):
    def boom():
        raise RuntimeError("gather exploded")

    line = _line(monkeypatch, tmp_path, boom)
    _shape(line)
    assert "UNKNOWN" in line


def test_b2_deprecation_warning_under_error_filter_still_unknown(monkeypatch, tmp_path):
    def warn_then_raise():
        warnings.warn("x", DeprecationWarning)
        raise RuntimeError("after warning")

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        line = _line(monkeypatch, tmp_path, warn_then_raise)
    _shape(line)
    assert line.startswith("stage-budget: UNKNOWN"), line


def test_b2_deprecation_warning_alone_under_error_filter_does_not_escape(monkeypatch, tmp_path):
    def warn_only():
        warnings.warn("x", DeprecationWarning)
        return _S(_G("pm", 100.0))

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        line = _line(monkeypatch, tmp_path, warn_only)
    _shape(line)


# ==========================================================================
# Behavior 3 -- OK branch
# ==========================================================================
def test_b3_ok_branch_soft_target_and_headroom(monkeypatch, tmp_path):
    line = _line(monkeypatch, tmp_path, _S(_G("engineer", 260.5, 0, 9), _G("pm", 100.0, 0, 9)))
    _shape(line)
    assert "OK" in line and "WARN" not in line
    assert "600s soft target" in line
    assert "339.5" in line, line            # headroom = 600 - 260.5
    assert "hard cap" not in line


# ==========================================================================
# Behavior 4 -- WARN branch names the run_stage kill, read at call time
# ==========================================================================
def test_b4_warn_branch_wording(monkeypatch, tmp_path):
    line = _line(monkeypatch, tmp_path, _S(_G("pm", 300.0, 0, 9), _G("engineer", 590.0, 0, 9)))
    _shape(line)
    assert "WARN" in line
    assert "600s soft target" in line
    assert f"the run_stage kill is {foundry.STAGE_TIMEOUT}s" in line, line
    assert "the run_stage kill is 1800s" in line, line
    for bad in BANNED_WARN:
        assert bad not in line, (bad, line)


def test_b4_warn_kill_figure_is_read_at_call_time(monkeypatch, tmp_path):
    monkeypatch.setattr(foundry, "STAGE_TIMEOUT", 1234)
    line = _line(monkeypatch, tmp_path, _S(_G("engineer", 590.0, 0, 9)))
    assert "the run_stage kill is 1234s" in line, line
    assert "1800s" not in line


# ==========================================================================
# Behavior 5 -- UNKNOWN branch on an empty tmp_path log (real parser)
# ==========================================================================
def test_b5_unknown_branch_on_empty_log(tmp_path):
    log = tmp_path / "dispatcher.out"
    log.write_text("", encoding="utf-8")
    line = foundry.stage_budget_line(_cfg(), log_path=log)
    _shape(line)
    assert "UNKNOWN" in line
    assert "600s soft target" in line
    assert "1800s" in line
    assert "hard" not in line.lower(), line


def test_b5_unknown_branch_on_missing_log(tmp_path):
    line = foundry.stage_budget_line(_cfg(), log_path=tmp_path / "nope.out")
    _shape(line)
    assert "UNKNOWN" in line and "soft target" in line and "hard" not in line.lower()


# ==========================================================================
# Behavior 6 -- thresholds and verdicts unchanged
# ==========================================================================
def test_b6_constants_unchanged():
    assert foundry.STAGE_HARD_CAP_SECONDS == 600
    assert foundry.STAGE_NEAR_CAP_MARGIN == 60


@pytest.mark.parametrize("median, near", [(539, False), (540, True), (599, True),
                                          (600, True), (601, True)])
def test_b6_verdict_near_wall_and_headroom(median, near):
    v = foundry.stage_budget_verdict(_S(_G("engineer", float(median), 0, 5)))
    assert v.near_wall is near, (median, v)
    assert v.headroom == pytest.approx(600 - median)
    assert v.worst_stage == "engineer"


# ==========================================================================
# Behavior 7 -- StageTimesSummary.render() cap-saturation line
# ==========================================================================
def test_b7_cap_saturation_line_says_soft_target(tmp_path):
    log = tmp_path / "dispatcher.out"
    log.write_text("\n".join([
        _start("09-06 10:00:00", "engineer"),
        _produced("09-06 10:05:00", "engineer", "engineer.md"),
        _start("09-06 10:10:00", "tester"),
        _produced("09-06 10:20:30", "tester", "tester.md"),
    ]) + "\n", encoding="utf-8")
    out = foundry.gather_stage_times(str(log)).render()
    sat = [ln for ln in out.splitlines() if "cap-saturation" in ln]
    assert sat, out
    for ln in sat:
        assert ln.rstrip().endswith(f"at/over the {foundry.STAGE_HARD_CAP_SECONDS}s soft target"), ln
        assert "hard cap" not in ln


# ==========================================================================
# Behavior 8 -- inflight pending report wording
# ==========================================================================
def _inflight(monkeypatch, capsys, records):
    monkeypatch.setattr(foundry, "gather_pending_stages", lambda *a, **kw: tuple(records))
    rc = foundry.inflight_cli("x.out")
    return rc, capsys.readouterr().out


def test_b8_inflight_empty_case_soft_target(monkeypatch, capsys):
    rc, out = _inflight(monkeypatch, capsys, [])
    assert rc == 2
    assert f"price against the {foundry.STAGE_HARD_CAP_SECONDS}s soft target" in out, out
    assert "hard per-stage cap" not in out


def test_b8_inflight_with_records_header_and_stale_unchanged(monkeypatch, capsys):
    recs = [foundry.PendingStage(TEAM, 596, "engineer", 1, 30, 570, False),
            foundry.PendingStage(TEAM, 596, "tester", 2, 700, -100, True)]
    rc, out = _inflight(monkeypatch, capsys, recs)
    assert rc == 1                                   # a stale record -> exit 1
    assert (f"2 pending stage attempt(s), 1 past the "
            f"{foundry.STAGE_HARD_CAP_SECONDS}s soft target") in out, out
    assert "hard per-stage cap" not in out
    rows = [ln for ln in out.splitlines() if "tester" in ln or "engineer" in ln]
    assert any("STALE" in ln and "tester" in ln for ln in rows), out
    assert not any("STALE" in ln and "engineer" in ln and "tester" not in ln for ln in rows), out


def test_b8_inflight_fresh_only_exit_0(monkeypatch, capsys):
    rc, out = _inflight(monkeypatch, capsys,
                        [foundry.PendingStage(TEAM, 596, "engineer", 1, 30, 570, False)])
    assert rc == 0
    assert "1 pending stage attempt(s), 0 past the 600s soft target" in out, out
    assert "STALE" not in out
