"""Iteration 565 -- BLACK-BOX behavior tests: `lint_config` (and `foundry lint-config`)
emits one `notify_cmd` WARN when `auth_resume_max` is a genuine int > 0 and
`notify_cmd` is empty -- an opted-in auth hold that pages no one.

Spec under test: products/_platform/state/iter-565/pm.md, Expected Behaviors 1-10.

ISOLATION CONTRACT (HONORED): every assertion below was derived ONLY from the iter-565
PM spec, the product README / roadmap text, the conventions under `tests/`, and the
product's OWN observable behavior (calling its public names and its CLI).  The
implementation source, the engineer/reviewer notes, IMPLEMENTATION.patch and any
`git diff` were NOT read.

FIXTURE SAFETY: every config lives in tmp_path; the real products/*/config.local.json
overlays that carry auth_resume_max=24 are gitignored (absent in a fresh clone) and
are never read here.  No absolute machine path appears in this file.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))
import foundry  # noqa: E402

REMEDY_BITS = ("foundry overlay", "--set notify_cmd=", "foundry notify-test")


# ---------------------------------------------------------------- helpers


def _valid_cfg(tmp_path, **over):
    """A directly-constructed, otherwise CLEAN ProductConfig under tmp_path."""
    tmp_path = pathlib.Path(tmp_path)
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True, exist_ok=True)
    vision = tmp_path / "VISION.md"
    vision.write_text("intent")
    roadmap = tmp_path / "ROADMAP.md"
    roadmap.write_text("roadmap")
    qref = tmp_path / "qref"
    qref.mkdir(exist_ok=True)
    roles = tmp_path / "roles"
    roles.mkdir(exist_ok=True)
    data = dict(name="prod", repo=str(repo), allowed_push_repo="prod",
                vision=str(vision), roadmap=str(roadmap),
                quality_ref=str(qref), roles_dir=str(roles),
                test_cmd="uv run pytest", push_enabled=True)
    data.update(over)
    return foundry.ProductConfig(**data)


def _nf(lint):
    return [f for f in lint.findings if f.field == "notify_cmd"]


def _setup_cli(tmp_path, tracked_extra=None, overlay=None):
    """Build a loadable product config P (and optional config.local.json O)."""
    pdir = tmp_path / "products" / "x"
    pdir.mkdir(parents=True, exist_ok=True)
    work_root = tmp_path / "work"
    work_root.mkdir(exist_ok=True)
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True, exist_ok=True)
    (tmp_path / "VISION.md").write_text("vision\n")
    (tmp_path / "ROADMAP.md").write_text("roadmap\n")
    data = {
        "name": "x",
        "repo": str(repo),
        "allowed_push_repo": "none",
        "branch": "main",
        "vision": str(tmp_path / "VISION.md"),
        "roadmap": str(tmp_path / "ROADMAP.md"),
        "quality_ref": str(repo),
        "test_cmd": "true",
        "roles_dir": str(_ROOT / "roles"),
        "work_root": str(work_root),
        "quality_bar": "throwaway fixture",
        "push_enabled": False,
    }
    data.update(tracked_extra or {})
    P = pdir / "config.json"
    P.write_text(json.dumps(data, indent=2) + "\n")
    if overlay is not None:
        (pdir / "config.local.json").write_text(json.dumps(overlay, indent=2) + "\n")
    return P


def _lint_cli(P, *extra):
    proc = subprocess.run([sys.executable, str(_ROOT / "foundry.py"), "lint-config",
                           "--config", str(P), *extra],
                          capture_output=True, text=True, timeout=120)
    return proc.returncode, proc.stdout, proc.stderr


# ------------------------------------------------------------ control


def test_control_clean_fixture_has_no_findings(tmp_path):
    lint = foundry.lint_config(_valid_cfg(tmp_path))
    assert list(lint.findings) == []
    assert lint.exit_code == 0


# ------------------------------------------------------------ EB1


def test_eb1_one_warn_with_detail(tmp_path):
    lint = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=24, notify_cmd=""))
    assert len(lint.findings) == 1, lint.findings
    f = lint.findings[0]
    assert f.field == "notify_cmd"
    assert f.level == "warn"
    assert "auth_resume_max=24" in f.detail
    assert foundry.AUTH_HOLD_SECONDS == 1800
    assert "720 min" in f.detail
    for bit in REMEDY_BITS:
        assert bit in f.detail, (bit, f.detail)
    assert lint.exit_code == 0
    assert lint.n_warnings == 1 and lint.n_errors == 0


def test_eb1_default_notify_cmd_also_warns(tmp_path):
    # notify_cmd left at its default (unset) is "empty" too
    lint = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=24))
    assert [(f.field, f.level) for f in lint.findings] == [("notify_cmd", "warn")]


# ------------------------------------------------------------ EB2


def test_eb2_minutes_read_at_call_time(tmp_path, monkeypatch):
    monkeypatch.setattr(foundry, "AUTH_HOLD_SECONDS", 60)
    lint = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=3, notify_cmd=""))
    nf = _nf(lint)
    assert len(nf) == 1, lint.findings
    assert "3 min" in nf[0].detail
    assert "auth_resume_max=3" in nf[0].detail
    assert "720 min" not in nf[0].detail


def test_eb2_minute_figure_scales_with_max(tmp_path):
    nf = _nf(foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=2, notify_cmd="")))
    assert len(nf) == 1
    assert "60 min" in nf[0].detail  # 2 * 1800 // 60


# ------------------------------------------------------------ EB3


@pytest.mark.parametrize("cmd", ["   ", "\t", " \n "])
def test_eb3_whitespace_cmd_warns_same(tmp_path, cmd):
    base = _nf(foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=24, notify_cmd="")))
    got = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=24, notify_cmd=cmd))
    nf = _nf(got)
    assert len(nf) == 1 and nf[0].level == "warn", got.findings
    assert nf[0].detail == base[0].detail
    assert len(got.findings) == 1


# ------------------------------------------------------------ EB4


@pytest.mark.parametrize("over", [
    {},
    {"auth_resume_max": 0},
    {"auth_resume_max": 0, "notify_cmd": ""},
    {"auth_resume_max": 24, "notify_cmd": "true"},
    {"auth_resume_max": -1, "notify_cmd": ""},
])
def test_eb4_no_notify_finding(tmp_path, over):
    lint = foundry.lint_config(_valid_cfg(tmp_path, **over))
    assert _nf(lint) == [], lint.findings


def test_eb4_bool_true_is_not_opt_in_type_error_unchanged(tmp_path):
    lint = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=True, notify_cmd=""))
    assert _nf(lint) == [], lint.findings
    arm = [f for f in lint.findings if f.field == "auth_resume_max"]
    assert len(arm) == 1 and arm[0].level == "error", lint.findings
    # unchanged vs the same bool with notify_cmd configured (warn plays no part)
    ctl = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=True, notify_cmd="true"))
    assert tuple(lint.findings) == tuple(ctl.findings)


def test_eb4_lint_never_fires_notify_cmd(tmp_path):
    marker = tmp_path / "fired"
    cmd = f"touch {marker}"
    lint = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=24, notify_cmd=cmd))
    assert _nf(lint) == []
    lint2 = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=24, notify_cmd=""))
    assert len(_nf(lint2)) == 1
    assert not marker.exists()


# ------------------------------------------------------------ EB5


def test_eb5_string_max_type_error_only(tmp_path):
    lint = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max="24", notify_cmd=""))
    assert _nf(lint) == [], lint.findings
    arm = [f for f in lint.findings if f.field == "auth_resume_max"]
    assert len(arm) == 1 and arm[0].level == "error"


def test_eb5_int_cmd_type_error_only(tmp_path):
    lint = foundry.lint_config(_valid_cfg(tmp_path, auth_resume_max=24, notify_cmd=5))
    nf = _nf(lint)
    assert len(nf) == 1, lint.findings
    assert nf[0].level == "error"
    assert not any(f.field == "notify_cmd" and f.level == "warn" for f in lint.findings)


@pytest.mark.parametrize("over", [
    {"auth_resume_max": None, "notify_cmd": ""},
    {"auth_resume_max": 24.0, "notify_cmd": ""},
    {"auth_resume_max": 24, "notify_cmd": None},
    {"auth_resume_max": 24, "notify_cmd": ["a"]},
    {"auth_resume_max": 10 ** 30, "notify_cmd": "   "},
])
def test_eb5_hostile_values_never_raise_or_double(tmp_path, over):
    lint = foundry.lint_config(_valid_cfg(tmp_path, **over))
    nf = _nf(lint)
    assert len(nf) <= 1, lint.findings
    assert sum(1 for f in lint.findings if f.level == "warn" and f.field == "notify_cmd") <= 1


# ------------------------------------------------------------ EB6


def test_eb6_notify_warn_immediately_before_goal(tmp_path):
    goal = "z" * (foundry.GOAL_MAX_CHARS + 25)
    over = dict(auth_resume_max=24, notify_cmd="", goal=goal,
                quality_ref=str(pathlib.Path(tmp_path) / "missing-qref"))
    lint = foundry.lint_config(_valid_cfg(tmp_path, **over))
    fields = [f.field for f in lint.findings]
    assert fields[-1] == "goal", fields
    assert fields[-2] == "notify_cmd", fields
    assert fields.count("notify_cmd") == 1
    # the rest is exactly the same config without the opt-in
    base = foundry.lint_config(_valid_cfg(tmp_path, **dict(over, auth_resume_max=0)))
    assert [f.field for f in base.findings] == fields[:-2] + ["goal"]


# ------------------------------------------------------------ EB7


@pytest.mark.parametrize("where", ["tracked", "overlay"])
def test_eb7_cli_text_warns_rc0(tmp_path, where):
    if where == "tracked":
        P = _setup_cli(tmp_path, tracked_extra={"auth_resume_max": 24})
    else:
        P = _setup_cli(tmp_path, overlay={"auth_resume_max": 24})
    rc, out, err = _lint_cli(P)
    assert rc == 0, out + err
    assert "warnings: 1" in out, out
    assert "[warn] notify_cmd:" in out, out
    assert out.strip().splitlines()[-1] == "verdict: WARNINGS", out


@pytest.mark.parametrize("where", ["tracked", "overlay"])
def test_eb7_cli_json(tmp_path, where):
    if where == "tracked":
        P = _setup_cli(tmp_path, tracked_extra={"auth_resume_max": 24})
    else:
        P = _setup_cli(tmp_path, overlay={"auth_resume_max": 24})
    rc, out, err = _lint_cli(P, "--json")
    assert rc == 0, out + err
    doc = json.loads(out)
    assert doc["n_warnings"] == 1
    assert doc["ok"] is True
    assert doc["exit_code"] == 0
    assert doc["verdict"] == "WARNINGS"
    nf = [f for f in doc["findings"] if f["field"] == "notify_cmd"]
    assert len(nf) == 1 and nf[0]["level"] == "warn"
    assert "auth_resume_max=24" in nf[0]["detail"]
    assert "720 min" in nf[0]["detail"]


def test_eb7_control_without_opt_in_is_ok(tmp_path):
    rc, out, err = _lint_cli(_setup_cli(tmp_path))
    assert rc == 0, out + err
    assert out.strip().splitlines()[-1] == "verdict: OK", out
    assert "notify_cmd" not in out


# ------------------------------------------------------------ EB8


def test_eb8_overlay_sets_notify_cmd_ok(tmp_path):
    P = _setup_cli(tmp_path, overlay={"auth_resume_max": 24, "notify_cmd": "true"})
    rc, out, err = _lint_cli(P)
    assert rc == 0, out + err
    assert out.strip().splitlines()[-1] == "verdict: OK", out
    assert "notify_cmd" not in out
    rc, out, err = _lint_cli(P, "--json")
    doc = json.loads(out)
    assert rc == 0 and doc["verdict"] == "OK" and doc["n_warnings"] == 0
    assert not [f for f in doc["findings"] if f["field"] == "notify_cmd"]


# ------------------------------------------------------------ EB9


def test_eb9_warn_never_changes_exit_code(tmp_path):
    with_warn = foundry.lint_config(_valid_cfg(tmp_path, test_cmd="", auth_resume_max=24,
                                               notify_cmd=""))
    no_warn = foundry.lint_config(_valid_cfg(tmp_path, test_cmd="", auth_resume_max=0))
    assert with_warn.exit_code == 1 and no_warn.exit_code == 1
    errs = lambda l: [(f.field, f.level, f.detail) for f in l.findings if f.level == "error"]
    assert errs(with_warn) == errs(no_warn) and errs(no_warn)
    assert len(_nf(with_warn)) == 1 and _nf(no_warn) == []
    assert len(with_warn.findings) == len(no_warn.findings) + 1


def test_eb9_cli_error_config_still_exits_1(tmp_path):
    P = _setup_cli(tmp_path, tracked_extra={"auth_resume_max": 24, "test_cmd": ""})
    rc, out, err = _lint_cli(P)
    assert rc == 1, out + err
    assert "[warn] notify_cmd:" in out
    assert "test_cmd" in out


# ------------------------------------------------------------ EB10 (black-box slice)


def test_eb10_runtime_seams_still_present():
    # Byte-identity vs HEAD is a source property (reviewer's domain, and a HEAD diff
    # is a ship hazard); black-box we pin that the runtime seams still exist.
    for name in ("_notify_human_hold", "run_stage", "auth_resume_budget"):
        assert callable(getattr(foundry, name)), name
