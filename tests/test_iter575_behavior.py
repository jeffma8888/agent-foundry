"""Black-box behavior tests for foundry iter 575: `--pattern` takes the exact
script BASENAME the single-brain matcher compares, and the CLI rejects a value
the matcher can never match (a path, glob, empty or whitespace value) with a
usage error (exit 2) BEFORE any process scan runs.

Offline only: the one process-scan seam `foundry.running_dispatchers` (and the
doctor core `foundry.run_doctor` for `preflight`) are monkeypatched with spies;
the preflight config is built in tmp_path; no gitignored local state is read.
"""
from __future__ import annotations

import builtins
import contextlib
import io
import json
import pathlib
import random
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402
import watchdog  # noqa: E402

GOOD = ("dispatcher.py", "worker.py", "foo.py", "x.py", "custom.py", "mine.py",
        "my-brain_2.py")
BAD = ("", "   ", "/x/dispatcher.py", "a/dispatcher.py", "*dispatcher*",
       "dispatcher?.py", "[d]ispatcher.py", "dispatcher.py extra", "dispatcher.py\t")
VERDICT_WORDS = ("SAFE", "CONFLICT", "UNKNOWN", "GO", "CAUTION")


def _write_cfg(tmp_path):
    data = {
        "name": "demo",
        "repo": str(tmp_path / "repo"),
        "allowed_push_repo": "demo",
        "vision": str(tmp_path / "VISION.md"),
        "work_root": str(tmp_path / "work"),
    }
    p = tmp_path / "config.json"
    p.write_text(json.dumps(data))
    return p


def _spies(monkeypatch, ret=()):
    scan, doctor = [], []

    def fake_scan(pattern="dispatcher.py"):
        scan.append(pattern)
        return ret

    def fake_doctor(cfg):
        doctor.append(cfg)
        return [foundry.Check(n, True, "ok") for n in ("power", "agent", "uv", "remote")]

    monkeypatch.setattr(foundry, "running_dispatchers", fake_scan)
    monkeypatch.setattr(foundry, "run_doctor", fake_doctor)
    return scan, doctor


def _run_main(argv):
    """Run foundry.main(argv); return (code, stdout, stderr). SystemExit -> its code."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = foundry.main(argv)
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


# ---------------------------------------------------------------- behavior 1
def test_b1_is_module_level_callable_returning_none_or_str():
    fn = foundry.brain_pattern_error
    assert callable(fn)
    assert fn("dispatcher.py") is None
    r = fn("/x/dispatcher.py")
    assert isinstance(r, str) and r.strip()


def test_b1_never_raises_for_any_str_and_reason_is_one_line():
    rng = random.Random(575)
    alphabet = "ab.py/*?[] \t\n-_x\u00e9\u3000\x00\\'\""
    for _ in range(3000):
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
        r = foundry.brain_pattern_error(s)
        assert r is None or (isinstance(r, str) and r.strip()), repr(s)
        if r is not None:
            assert "\n" not in r.strip(), f"reason must be one line for {s!r}: {r!r}"


def test_b1_does_no_io(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("brain_pattern_error performed I/O")

    monkeypatch.setattr(builtins, "open", boom)
    monkeypatch.setattr(subprocess, "run", boom)
    monkeypatch.setattr(subprocess, "Popen", boom)
    monkeypatch.setattr(foundry, "running_dispatchers", boom)
    results = [foundry.brain_pattern_error(p) for p in GOOD + BAD]
    assert results[: len(GOOD)] == [None] * len(GOOD)
    assert all(isinstance(r, str) and r for r in results[len(GOOD):])


# ---------------------------------------------------------------- behavior 2
@pytest.mark.parametrize("p", GOOD)
def test_b2_valid_basenames_accepted(p):
    assert foundry.brain_pattern_error(p) is None


# ---------------------------------------------------------------- behavior 3
@pytest.mark.parametrize("p", BAD)
def test_b3_unmatchable_values_rejected(p):
    r = foundry.brain_pattern_error(p)
    assert isinstance(r, str) and r.strip(), f"{p!r} must be rejected, got {r!r}"
    # each rejected value really is one the matcher can never match
    assert foundry.dispatcher_proc_match("python3 /a/b/dispatcher.py", pattern=p) is False


# ---------------------------------------------------------------- behavior 4
@pytest.mark.parametrize("p", GOOD)
def test_b4_every_accepted_value_is_matchable(p):
    assert foundry.dispatcher_proc_match("python3 /a/b/" + p, pattern=p) is True


def test_b4_fuzz_accepted_basenames_are_matchable():
    # beyond the spec table: any plain basename the validator accepts must be
    # one the matcher can match as a script argument (no accepted dead value)
    rng = random.Random(4575)
    alphabet = "abcxyz019._-"
    checked = 0
    for _ in range(2000):
        p = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 10)))
        if p.startswith("-"):
            continue  # a leading dash is read as an interpreter option, not a script
        if foundry.brain_pattern_error(p) is None:
            checked += 1
            assert foundry.dispatcher_proc_match("python3 /a/b/" + p, pattern=p) is True, p
    assert checked > 1000


# ---------------------------------------------------------------- behavior 5
@pytest.mark.parametrize("json_flag", [False, True])
@pytest.mark.parametrize("p", BAD)
def test_b5_single_brain_bad_pattern_is_usage_error(monkeypatch, p, json_flag):
    scan, _ = _spies(monkeypatch)
    argv = ["single-brain", "--pattern", p] + (["--json"] if json_flag else [])
    code, out, err = _run_main(argv)
    assert code == 2, (argv, code, out, err)
    assert "--pattern" in err
    assert scan == [], f"scan seam must never run on a bad --pattern: {scan}"
    for w in VERDICT_WORDS:
        assert w not in out, f"stdout carries verdict text {w!r}: {out!r}"
    if json_flag:
        assert out.strip() == "", "a usage error emits no JSON doc"


def test_b5_equals_form_also_rejected(monkeypatch):
    scan, _ = _spies(monkeypatch)
    code, out, err = _run_main(["single-brain", "--pattern=*dispatcher*"])
    assert code == 2 and "--pattern" in err and scan == []


def test_b5_real_subprocess_exit_code():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "foundry.py"), "single-brain", "--pattern",
         "/x/dispatcher.py"],
        capture_output=True, text=True, cwd=str(ROOT), timeout=60)
    assert proc.returncode == 2, proc.stdout + proc.stderr
    assert "--pattern" in proc.stderr
    assert "SAFE" not in proc.stdout and "CONFLICT" not in proc.stdout


# ---------------------------------------------------------------- behavior 6
@pytest.mark.parametrize("json_flag", [False, True])
@pytest.mark.parametrize("p", BAD)
def test_b6_preflight_bad_pattern_is_usage_error(tmp_path, monkeypatch, p, json_flag):
    scan, doctor = _spies(monkeypatch)
    cfg = _write_cfg(tmp_path)
    argv = ["preflight", "--config", str(cfg), "--pattern", p] + (
        ["--json"] if json_flag else [])
    code, out, err = _run_main(argv)
    assert code == 2, (argv, code, out, err)
    assert "--pattern" in err
    assert scan == [] and doctor == []
    for w in VERDICT_WORDS:
        assert w not in out, f"stdout carries verdict text {w!r}: {out!r}"


# ---------------------------------------------------------------- behavior 7
def test_b7_single_brain_valid_pattern_reaches_scan_with_exit_codes(monkeypatch):
    scan, _ = _spies(monkeypatch, ret=())
    code, out, _ = _run_main(["single-brain", "--pattern", "worker.py"])
    assert code == 0 and "SAFE" in out and scan == ["worker.py"]

    scan, _ = _spies(monkeypatch, ret=(4242,))
    code, out, _ = _run_main(["single-brain", "--pattern", "worker.py"])
    assert code == 1 and "CONFLICT" in out and scan == ["worker.py"]

    def broken(pattern="dispatcher.py"):
        raise RuntimeError("scan broke")

    monkeypatch.setattr(foundry, "running_dispatchers", broken)
    code, out, _ = _run_main(["single-brain", "--pattern", "worker.py"])
    assert code == 2 and "UNKNOWN" in out


def test_b7_default_pattern_reaches_scan(monkeypatch):
    scan, _ = _spies(monkeypatch, ret=())
    code, out, _ = _run_main(["single-brain"])
    assert code == 0 and scan == ["dispatcher.py"]
    scan, _ = _spies(monkeypatch, ret=())
    code, out, _ = _run_main(["single-brain", "--json"])
    assert code == 0 and scan == ["dispatcher.py"]
    json.loads(out)


@pytest.mark.parametrize("p", GOOD)
def test_b7_preflight_valid_pattern_forwarded(tmp_path, monkeypatch, p):
    scan, _ = _spies(monkeypatch, ret=())
    code, out, _ = _run_main(["preflight", "--config", str(_write_cfg(tmp_path)),
                              "--pattern", p])
    assert code == 0 and "GO" in out and scan == [p]


def test_b7_programmatic_signature_not_validated(monkeypatch):
    # out of scope: programmatic callers are NOT validated (signature unchanged)
    scan, _ = _spies(monkeypatch, ret=())
    with contextlib.redirect_stdout(io.StringIO()):
        rc = foundry.single_brain_cli(pattern="*glob*")
    assert rc == 0 and scan == ["*glob*"]


# ---------------------------------------------------------------- behavior 8
@pytest.mark.parametrize("verb,extra", [("single-brain", []),
                                        ("preflight", ["--config", "x.json"])])
def test_b8_help_says_basename_not_pattern_to_scan(verb, extra):
    code, out, err = _run_main([verb, "--help"])
    assert code == 0, err
    text = " ".join(out.split())  # undo argparse line wrapping
    assert "--pattern" in text
    assert "basename" in text, f"{verb} --help must say basename:\n{out}"
    assert "pattern to scan" not in text, f"{verb} --help still says 'pattern to scan'"


# ---------------------------------------------------------------- behavior 9
def _readme_line(needle):
    lines = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
    hits = [i for i, ln in enumerate(lines) if needle in ln and not ln.startswith("#")]
    assert len(hits) == 1, f"expected one README command line for {needle!r}: {hits}"
    return lines, hits[0]


@pytest.mark.parametrize("needle,bullet", [
    ("python foundry.py single-brain", "# 13."),
    ("python foundry.py preflight --config", "# 15."),
])
def test_b9_readme_lines_reworded(needle, bullet):
    lines, i = _readme_line(needle)
    line = lines[i]
    assert "[--pattern P]" in line
    assert "basename" in line
    assert "pattern to scan" not in line
    # bullet numbering unchanged: the comment heading directly above is the same bullet
    assert lines[i - 1].startswith(bullet), (bullet, lines[i - 1][:40])


# ---------------------------------------------------------------- behavior 10
def test_b10_watchdog_argv_default_passes_validation():
    argv = watchdog.single_brain_argv(foundry_dir="/F")
    assert argv[-2:] == ["--pattern", "dispatcher.py"]
    assert "single-brain" in argv and "--json" in argv
    assert foundry.brain_pattern_error(argv[-1]) is None
    custom = watchdog.single_brain_argv("worker.py", foundry_dir="/F")
    assert custom[-2:] == ["--pattern", "worker.py"]
