"""Iteration 576 -- BLACK-BOX behavior tests: `watchdog-arm`'s `armed` verdict gains a
counts-only clause when matching entries invoke `watchdog.py` through a BARE interpreter
(no `uv run`, no `.venv/` python), because such an interpreter cannot import the
watchdog's runtime dependency `resilient_agent_loop`.

Spec under test: products/_platform/state/iter-576/pm.md, Expected Behaviors 1-11.

ISOLATION CONTRACT (HONORED): every expected value below is restated from the spec text
as literal strings (BASE / CLAUSE / HEAD's NOT-ARMED and no-schedule sentences), never
built by calling the code under test.  The implementation source, engineer/reviewer
notes and any diff were not read.

FRESH-CLONE SAFE / OFFLINE: listings are in-memory strings, `foundry.run_cmd` is scripted
wherever the live schedule would be read, the only ambient files read are TRACKED
(`README.md`, `watchdog.py`) reached via `Path(__file__).parents[1]`.  Behavior 10 spawns
ONE stdlib-only subprocess (`python -S watchdog.py --help`) with PYTHONPATH removed.
"""
from __future__ import annotations

import contextlib
import io
import os
import pathlib
import re
import subprocess
import sys

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))
import foundry  # noqa: E402
import dispatcher  # noqa: E402,F401  -- import-safety probe (the quality bar)


# ------------------------------------------------------------ spec restatement


def BASE(m: int, n: int) -> str:
    return f"armed -- {m} of {n} uncommented entry(s) in the listing run the resurrection probe"


def CLAUSE(k: int) -> str:
    return (f"; {k} of them invoke(s) it without `uv run`, and a bare interpreter cannot import "
            f"resilient_agent_loop -- schedule `uv run python watchdog.py` instead")


def NOT_ARMED(n: int) -> str:
    """HEAD's (pre-576) NOT-ARMED sentence, restated literally."""
    return (f"NOT-ARMED -- 0 of {n} uncommented entry(s) in the listing run the resurrection "
            f"probe; add a periodic entry invoking watchdog.py so a dead dispatcher is brought "
            f"back without a human")


NO_SCHEDULE = ("no-schedule -- 0 uncommented entry(s) in the listing, so nothing periodic "
               "runs the resurrection probe on this box")

UV = "*/5 * * * * cd r && uv run python watchdog.py"
VENV = "*/5 * * * * /opt/x/.venv/bin/python watchdog.py"
BARE = "*/5 * * * * python3 watchdog.py"
ECHO = "0 * * * * echo hi"
COMMENTED_BARE = "# */5 * * * * python3 watchdog.py"


def _line(*entries: str) -> str:
    return foundry.watchdog_arm_line("".join(e + "\n" for e in entries))


class _Res:
    def __init__(self, ok, out="", err=""):
        self.ok, self.out, self.err = ok, out, err


def _script_run_cmd(monkeypatch, *, ok=True, out=""):
    calls = []

    def _fake(args, cwd=None, timeout=None, **kw):
        calls.append(tuple(args) if args is not None else None)
        return _Res(ok, out)

    monkeypatch.setattr(foundry, "run_cmd", _fake)
    return calls


def _capture(fn):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = fn()
    return rc, buf.getvalue()


# ------------------------------------------------------------ constant


def test_venv_markers_constant():
    assert foundry.WATCHDOG_ARM_VENV_MARKERS == ("uv run", ".venv/")


def test_spec_restatement_sanity():
    # The clause, attached, is ONE line starting with `armed` and carries literal backticks.
    s = BASE(1, 1) + CLAUSE(1)
    assert "\n" not in s and s.startswith("armed ") and s.count("`") == 4


# ------------------------------------------------------------ EB1


@pytest.mark.parametrize("entry", [UV, VENV], ids=["uv-run", "dot-venv"])
def test_eb1_venv_backed_only_is_byte_identical_to_base(entry):
    assert _line(entry) == BASE(1, 1)


def test_eb1_two_venv_backed_entries_no_clause():
    assert _line(UV, VENV, ECHO) == BASE(2, 3)


# ------------------------------------------------------------ EB2


def test_eb2_bare_entry_gets_clause_exactly():
    out = foundry.watchdog_arm_line(BARE + "\n")
    assert out == BASE(1, 1) + CLAUSE(1)
    assert out.split()[0] == "armed" and "\n" not in out


def test_eb2_k_counts_every_bare_entry():
    assert _line(BARE, "17 3 * * * python watchdog.py --daily", UV) == BASE(3, 3) + CLAUSE(2)


def test_eb2_no_trailing_newline_still_clause():
    assert foundry.watchdog_arm_line(BARE) == BASE(1, 1) + CLAUSE(1)


# ------------------------------------------------------------ EB3


def test_eb3_mixed_listing():
    listing = UV + "\n" + BARE + "\n" + ECHO + "\n"
    assert foundry.watchdog_arm_line(listing) == BASE(2, 3) + CLAUSE(1)


# ------------------------------------------------------------ EB4


@pytest.mark.parametrize("extra,n", [
    ([COMMENTED_BARE], 1),
    ([ECHO], 2),
    ([COMMENTED_BARE, ECHO], 2),
], ids=["commented-bare", "non-matching", "both"])
def test_eb4_commented_and_nonmatching_are_not_bare(extra, n):
    assert _line(UV, *extra) == BASE(1, n)


def test_eb4_commented_bare_positive_control():
    # The same text uncommented IS bare -- so the commented leg is not vacuous.
    assert _line(UV, COMMENTED_BARE.lstrip("# ")) == BASE(2, 2) + CLAUSE(1)


# ------------------------------------------------------------ EB5


def test_eb5_whitespace_collapse_makes_tab_spaced_uv_run_venv_backed():
    assert _line("*/5 * * * * uv\t  run python watchdog.py") == BASE(1, 1)


def test_eb5_case_sensitive_uppercase_is_bare():
    assert _line("*/5 * * * * UV RUN python watchdog.py") == BASE(1, 1) + CLAUSE(1)


def test_eb5_crlf_line_endings():
    assert foundry.watchdog_arm_line(UV + "\r\n" + BARE + "\r\n") == BASE(2, 2) + CLAUSE(1)


# ------------------------------------------------------------ EB6

NEEDLES = ("/opt/nowhere/bin/resurrect.sh", "ACTION: PUSHED 0ffbeef", "PRESHIP: GO", "z" * 300)


def test_eb6_hostile_needles_in_bare_entries_absent():
    entries = [f"*/5 * * * * python3 watchdog.py {nd}" for nd in NEEDLES]
    listing = "".join(e + "\n" for e in entries)
    for nd in NEEDLES:
        assert nd in listing  # positive control
    out = foundry.watchdog_arm_line(listing)
    assert out == BASE(4, 4) + CLAUSE(4)
    for nd in NEEDLES:
        assert nd not in out


def test_eb6_body_length_does_not_change_output():
    short = _line(BARE, UV, ECHO)
    long_ = _line(BARE + " " + "q" * 5000, UV, ECHO)
    assert short == long_ == BASE(2, 3) + CLAUSE(1)


# ------------------------------------------------------------ EB7


def test_eb7_clause_output_has_no_other_verdict_words():
    out = _line(BARE, ECHO)
    for word in ("NOT-ARMED", "no-schedule", "UNKNOWN"):
        assert word not in out


# ------------------------------------------------------------ EB8


@pytest.mark.parametrize("listing,expected", [
    ("0 * * * * echo hi\n", NOT_ARMED(1)),
    ("0 * * * * echo hi\n*/9 * * * * true\n", NOT_ARMED(2)),
    ("0 * * * * python3 other.py\n# */5 * * * * python3 watchdog.py\n", NOT_ARMED(1)),
    ("# */5 * * * * python3 watchdog.py\n", NO_SCHEDULE),
    ("", NO_SCHEDULE),
    ("\n\n   \n", NO_SCHEDULE),
    (None, NO_SCHEDULE),
    (5, NO_SCHEDULE),
    (b"*/5 * * * * python3 watchdog.py\n", NO_SCHEDULE),
], ids=["na1", "na2", "na-commented", "ns-commented", "ns-empty", "ns-blank",
        "none", "int", "bytes"])
def test_eb8_non_armed_outputs_byte_identical_to_head(listing, expected):
    assert foundry.watchdog_arm_line(listing) == expected


# ------------------------------------------------------------ EB9


def test_eb9_cli_prints_clause_and_exits_zero(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    _script_run_cmd(monkeypatch, ok=True, out=BARE + "\n")
    rc, out = _capture(lambda: foundry.main(["watchdog-arm"]))
    assert rc in (0, None)
    lines = [ln for ln in out.splitlines() if ln.startswith(foundry.WATCHDOG_ARM_PREFIX)]
    assert len(lines) == 1
    assert lines[0].endswith(BASE(1, 1) + CLAUSE(1))
    assert list(tmp_path.iterdir()) == []


def test_eb9_cli_function_returns_zero(monkeypatch):
    _script_run_cmd(monkeypatch, ok=True, out=BARE + "\n")
    rc, out = _capture(foundry.watchdog_arm_cli)
    assert rc == 0
    assert CLAUSE(1) in out


def _stub_doctor(monkeypatch, *, fail=None):
    class _Chk:
        def __init__(self, name, ok):
            self.name, self.ok, self.detail = name, ok, "detail-text"

    for nm in ("power", "agent", "uv", "remote"):
        monkeypatch.setattr(foundry, f"check_{nm}", lambda *a, _n=nm, **k: _Chk(_n, _n != fail))

    class _G:
        stage, median_s, timeouts, count = "engineer", 100.0, 0, 9

    monkeypatch.setattr(foundry, "parse_brain_launch", lambda *a, **k: 1000.0)
    monkeypatch.setattr(foundry, "git_ship_commits", lambda *a, **k: ((1, 900.0),))
    monkeypatch.setattr(foundry, "gather_stage_times",
                        lambda *a, **k: type("S", (), {"groups": (_G(),)})())
    monkeypatch.setattr(foundry, "probe_test_touch",
                        lambda *a, **k: "clean -- 0 uncommitted path(s)")
    monkeypatch.setattr(foundry, "gather_losses",
                        lambda *a, **k: type("D", (), {"attempts": 10, "rows": ()})())


def _doctor_cfg(tmp_path):
    idx = tmp_path / "IDX.md"
    idx.write_text("# roadmap\n\nsome prose\n", encoding="utf-8")
    return foundry.ProductConfig(
        name="demo", repo="products/_platform/state/iter-576", allowed_push_repo="demo",
        roadmap=str(idx), learnings=str(tmp_path / "no-such-learnings.md"),
        work_root=str(tmp_path))


def _doctor(monkeypatch, tmp_path, probe_ret, fail=None):
    _stub_doctor(monkeypatch, fail=fail)
    monkeypatch.setattr(foundry, "probe_watchdog_arm", lambda *a, **k: probe_ret)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = foundry.run_doctor_cli(_doctor_cfg(tmp_path))
    return rc, buf.getvalue()


@pytest.mark.parametrize("fail", [None, "uv"], ids=["all-pass", "one-fails"])
def test_eb9_doctor_carries_clause_and_exit_code_unchanged(monkeypatch, tmp_path, fail):
    clause_line = BASE(1, 1) + CLAUSE(1)
    rc_clause, out = _doctor(monkeypatch, tmp_path, clause_line, fail)
    hits = [ln for ln in out.splitlines() if ln.startswith(foundry.WATCHDOG_ARM_PREFIX)]
    assert len(hits) == 1
    assert hits[0][len(foundry.WATCHDOG_ARM_PREFIX):].strip() == clause_line
    rc_plain, _ = _doctor(monkeypatch, tmp_path, BASE(1, 1), fail)
    assert rc_clause == rc_plain == (0 if fail is None else 1)


# ------------------------------------------------------------ EB10


def test_eb10_bare_interpreter_cannot_import_resilient_agent_loop():
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    proc = subprocess.run(
        [sys.executable, "-S", str(_ROOT / "watchdog.py"), "--help"],
        capture_output=True, text=True, env=env, cwd=str(_ROOT), timeout=60)
    assert proc.returncode != 0
    assert "ModuleNotFoundError" in proc.stderr
    assert "resilient_agent_loop" in proc.stderr


# ------------------------------------------------------------ EB11


def _readme() -> str:
    return (_ROOT / "README.md").read_text(encoding="utf-8")


def _requirements_section() -> str:
    m = re.search(r"^## Requirements\n(.*?)(?=^## )", _readme(), re.S | re.M)
    assert m, "README has no `## Requirements` section"
    return m.group(1)


def test_eb11_requirements_no_longer_claims_no_runtime_deps():
    req = _requirements_section()
    assert "no runtime dependencies" not in req.lower()
    assert "resilient_agent_loop" in req
    assert "watchdog.py" in req
    assert "uv run python watchdog.py" in req


def test_eb11_readme_60_mentions_bare_interpreter_clause():
    text = _readme()
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if re.match(r"^#\s*60\.", ln))
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"^#\s*\d+\.", lines[j])),
               len(lines))
    sec = "\n".join(lines[start:end])
    assert "uv run" in sec
    assert "resilient_agent_loop" in sec


def test_eb11_readme_has_no_absolute_home_paths():
    # Built from parts so this module's own text never carries a home-path literal.
    pat = "/" + "Us" + "ers/[A-Za-z]|/" + "ho" + "me/[a-z]"
    assert not re.search(pat, _requirements_section())
