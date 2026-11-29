"""Black-box behaviour tests for iter 562 -- a post-release fresh-clone suite
that hits the run_cmd timeout keeps its partial output and, when that output
holds no failure line, is reported as `POSTRELEASE: INCOMPLETE` (no hotfix
flag) unless the previous shipped post-release was ALSO INCOMPLETE
(OPERATOR 2026-11-28b).

ISOLATION: written from the PM spec (EB1-EB11), the README/roadmap and the
existing tests/ conventions ONLY (tests/test_iter02/14/16_behavior.py helper
shapes). The implementation source, the engineer/reviewer notes and `git diff`
were NOT read. Every fixture lives in tmp_path; no gitignored ambient state is
read. The only real subprocess is EB1's 1-second timeout probe.
"""
import json
import pathlib
import subprocess
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import foundry  # noqa: E402

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SETUP_CMD = "do-setup --now"
TEST_CMD = "do-test --all"
SHA = "abcdef123456"
FAIL_LINE = "FAILED tests/x.py::t - boom"


# --------------------------------------------------------------------------
# helpers (mirror tests/test_iter02/14_behavior.py)
# --------------------------------------------------------------------------
def _write_cfg(tmp_path, **over):
    data = {
        "name": "demo",
        "repo": "{FOUNDRY}/products/demo/repo",
        "allowed_push_repo": "demo",
        "vision": "{FOUNDRY}/products/demo/VISION.md",
        "work_root": str(tmp_path / "work"),
    }
    data.update(over)
    p = tmp_path / "config.json"
    p.write_text(json.dumps(data))
    return p


@pytest.fixture
def vcfg(tmp_path):
    return foundry.load_config(str(_write_cfg(
        tmp_path, setup_cmd=SETUP_CMD, test_cmd=TEST_CMD)))


def make_run_cmd(test_result, cloned_sha=SHA):
    """Scripted offline run_cmd: every step OK, the test command returns
    `test_result` verbatim (a real foundry.CmdResult)."""
    def _run_cmd(args, cwd=None, timeout=None):
        a = list(args)
        if "remote" in a and "get-url" in a:
            return foundry.CmdResult(True, "https://example.test/r.git")
        if "clone" in a:
            return foundry.CmdResult(True, "cloned")
        if "rev-parse" in a:
            return foundry.CmdResult(True, cloned_sha)
        if a == SETUP_CMD.split():
            return foundry.CmdResult(True, "setup")
        if a == TEST_CMD.split():
            return test_result
        return foundry.CmdResult(False, "UNEXPECTED:" + " ".join(map(str, a)))
    return _run_cmd


def _script(monkeypatch, test_result):
    monkeypatch.setattr(foundry, "run_cmd", make_run_cmd(test_result))
    monkeypatch.setattr(foundry, "cleanup_clone", lambda *a, **k: None)


def _no_fail_timeout():
    return foundry.CmdResult(False, "....F....\n", timed_out=True)


def _fail_timeout():
    return foundry.CmdResult(False, FAIL_LINE + "\n", timed_out=True)


def _iter_dir(cfg, n):
    return pathlib.Path(cfg.state) / f"iter-{n:02d}"


def _write_postrelease(cfg, n, verdict):
    d = _iter_dir(cfg, n)
    d.mkdir(parents=True, exist_ok=True)
    (d / "postrelease.md").write_text(
        f"post-release verification report\n\nPOSTRELEASE: {verdict}\n")


def _last_line(path):
    lines = [ln for ln in pathlib.Path(path).read_text().splitlines() if ln.strip()]
    return lines[-1].strip()


def _verdict(**over):
    base = dict(remote_ok=True, clone_ok=True, setup_ok=True, test_ok=False,
                sha_ok=True, smoke_ran=False, smoke_ok=True)
    base.update(over)
    return foundry.postrelease_verdict(**base)


# ==========================================================================
# EB1 -- a real timeout keeps partial stdout+stderr and marks timed_out
# ==========================================================================
def test_eb1_real_timeout_keeps_partial_output():
    code = ("import sys,time\n"
            "print('FAILED tests/x.py::t - boom'); sys.stdout.flush()\n"
            "sys.stderr.write('err-partial\\n'); sys.stderr.flush()\n"
            "time.sleep(5)\n")
    res = foundry.run_cmd([sys.executable, "-c", code], timeout=1)
    assert res.ok is False
    assert res.timed_out is True
    assert FAIL_LINE in res.out
    assert "err-partial" in res.out
    assert "run_cmd could not execute" in res.out


# ==========================================================================
# EB2 -- non-timeout paths: timed_out False, OSError text unchanged
# ==========================================================================
def test_eb2_missing_binary_not_timed_out_and_same_reason():
    res = foundry.run_cmd(["definitely-not-a-binary-iter562-xyz", "--flag"])
    assert res.ok is False
    assert res.timed_out is False
    assert res.out.startswith("run_cmd could not execute ")
    assert "FileNotFoundError(" in res.out
    # nothing (no partial output) is prepended on the OSError arm
    assert res.out.count("run_cmd could not execute") == 1


def test_eb2_success_not_timed_out_and_two_arg_constructor():
    res = foundry.run_cmd([sys.executable, "-c", "print('hi')"], timeout=30)
    assert res.ok is True
    assert res.timed_out is False
    assert "hi" in res.out
    r2 = foundry.CmdResult(True, "x")
    assert r2.timed_out is False
    assert (r2.ok, r2.out) == (True, "x")


# ==========================================================================
# EB3 -- pure verdict: test_incomplete -> INCOMPLETE; default stays BROKEN
# ==========================================================================
def test_eb3_incomplete_verdict():
    r = _verdict(test_incomplete=True)
    assert r.incomplete is True
    assert r.healthy is False
    assert r.skipped_infra is False
    assert r.sentinel == "POSTRELEASE: INCOMPLETE"
    assert "INCOMPLETE" in r.detail


def test_eb3_default_still_broken():
    r = _verdict()
    assert r.incomplete is False
    assert r.healthy is False
    assert r.sentinel == "POSTRELEASE: BROKEN"
    assert "fresh-clone test suite failed" in r.detail


def test_eb3_postrelease_result_default_incomplete_false():
    r = foundry.PostReleaseResult(True, False, "green")
    assert r.incomplete is False
    assert r.sentinel == "POSTRELEASE: HEALTHY"
    assert foundry.PostReleaseResult(False, False, "red").sentinel == "POSTRELEASE: BROKEN"


# ==========================================================================
# EB4 -- real signals outrank INCOMPLETE; test_ok=True ignores the flag
# ==========================================================================
@pytest.mark.parametrize("over", [
    {"sha_ok": False},
    {"smoke_ran": True, "smoke_ok": False},
])
def test_eb4_real_signals_outrank_incomplete(over):
    r = _verdict(test_incomplete=True, **over)
    assert r.incomplete is False
    assert r.healthy is False
    assert r.sentinel == "POSTRELEASE: BROKEN"


def test_eb4_test_ok_ignores_incomplete():
    r = _verdict(test_ok=True, test_incomplete=True)
    assert r.healthy is True
    assert r.incomplete is False
    assert r.sentinel == "POSTRELEASE: HEALTHY"


def test_eb4_network_boundary_still_infra_healthy():
    r = _verdict(clone_ok=False, test_incomplete=True)
    assert r.healthy is True
    assert r.skipped_infra is True
    assert r.incomplete is False


# ==========================================================================
# EB5/EB6 -- verify_fresh_clone end to end with a scripted run_cmd
# ==========================================================================
def test_eb5_no_failure_line_timeout_is_incomplete(vcfg, tmp_path, monkeypatch):
    _script(monkeypatch, _no_fail_timeout())
    r = foundry.verify_fresh_clone(vcfg, SHA, str(tmp_path / "c"))
    assert r.sentinel == "POSTRELEASE: INCOMPLETE"
    assert r.incomplete is True
    assert tuple(r.failures) == ()
    assert r.test_seconds is not None


def test_eb6_failure_line_timeout_stays_broken(vcfg, tmp_path, monkeypatch):
    _script(monkeypatch, _fail_timeout())
    r = foundry.verify_fresh_clone(vcfg, SHA, str(tmp_path / "c"))
    assert r.sentinel == "POSTRELEASE: BROKEN"
    assert r.incomplete is False
    assert tuple(r.failures) == (FAIL_LINE,)


def test_eb6_non_timeout_failure_stays_broken(vcfg, tmp_path, monkeypatch):
    _script(monkeypatch, foundry.CmdResult(False, "....F....\n"))
    r = foundry.verify_fresh_clone(vcfg, SHA, str(tmp_path / "c"))
    assert r.sentinel == "POSTRELEASE: BROKEN"
    assert r.incomplete is False
    assert r.skipped_infra is False


def test_eb6_lookalike_result_without_attribute_is_broken(vcfg, tmp_path, monkeypatch):
    """A run_cmd look-alike lacking `timed_out` must NOT be read as a timeout
    (and must not fall to the infra-HEALTHY arm)."""
    class _Res:
        def __init__(self, ok, out):
            self.ok, self.out = ok, out
    inner = make_run_cmd(None)

    def _rc(args, cwd=None, timeout=None):
        if list(args) == TEST_CMD.split():
            return _Res(False, "....F....\n")
        r = inner(args, cwd=cwd, timeout=timeout)
        return _Res(r.ok, r.out)
    monkeypatch.setattr(foundry, "run_cmd", _rc)
    monkeypatch.setattr(foundry, "cleanup_clone", lambda *a, **k: None)
    r = foundry.verify_fresh_clone(vcfg, SHA, str(tmp_path / "c"))
    assert r.sentinel == "POSTRELEASE: BROKEN"
    assert r.skipped_infra is False


# ==========================================================================
# EB7 -- postrelease_step: INCOMPLETE writes the report, raises no flag,
#        and never clears an existing one
# ==========================================================================
def test_eb7_incomplete_step_no_flag(vcfg, monkeypatch):
    _script(monkeypatch, _no_fail_timeout())
    pathlib.Path(vcfg.state).mkdir(parents=True, exist_ok=True)
    ret = foundry.postrelease_step(vcfg, 10, SHA)
    rep = _iter_dir(vcfg, 10) / "postrelease.md"
    assert rep.exists()
    assert _last_line(rep) == "POSTRELEASE: INCOMPLETE"
    assert not foundry.hotfix_flag_path(vcfg).exists()
    assert ret.sentinel == "POSTRELEASE: INCOMPLETE"


def test_eb7_incomplete_never_clears_existing_flag(vcfg, monkeypatch):
    _script(monkeypatch, _no_fail_timeout())
    flag = foundry.hotfix_flag_path(vcfg)
    flag.parent.mkdir(parents=True, exist_ok=True)
    flag.write_bytes(b"pre-existing hotfix flag\nsha 999\n")
    foundry.postrelease_step(vcfg, 10, SHA)
    assert flag.exists()
    assert flag.read_bytes() == b"pre-existing hotfix flag\nsha 999\n"


# ==========================================================================
# EB8 -- two INCOMPLETE in a row raise the flag; HEALTHY/BROKEN before do not
# ==========================================================================
def test_eb8_second_incomplete_in_a_row_raises_flag(vcfg, monkeypatch):
    _script(monkeypatch, _no_fail_timeout())
    foundry.postrelease_step(vcfg, 10, SHA)
    assert not foundry.hotfix_flag_path(vcfg).exists()
    _iter_dir(vcfg, 11).mkdir(parents=True, exist_ok=True)   # non-shipping iter
    foundry.postrelease_step(vcfg, 12, SHA)
    flag = foundry.hotfix_flag_path(vcfg)
    assert flag.exists(), "second INCOMPLETE in a row did not raise HOTFIX_NEEDED.md"
    txt = flag.read_text()
    assert SHA in txt
    assert "second INCOMPLETE" in txt


@pytest.mark.parametrize("prev", ["HEALTHY", "BROKEN"])
def test_eb8_control_previous_not_incomplete_no_flag(vcfg, monkeypatch, prev):
    _write_postrelease(vcfg, 10, prev)
    _script(monkeypatch, _no_fail_timeout())
    foundry.postrelease_step(vcfg, 12, SHA)
    assert not foundry.hotfix_flag_path(vcfg).exists()
    assert _last_line(_iter_dir(vcfg, 12) / "postrelease.md") == "POSTRELEASE: INCOMPLETE"


def test_eb8_rerun_same_iteration_does_not_count_itself(vcfg, monkeypatch):
    _script(monkeypatch, _no_fail_timeout())
    foundry.postrelease_step(vcfg, 10, SHA)
    foundry.postrelease_step(vcfg, 10, SHA)                  # same iteration again
    assert not foundry.hotfix_flag_path(vcfg).exists()


# ==========================================================================
# EB9 -- previous_postrelease_verdict
# ==========================================================================
def test_eb9_picks_highest_lower_dir_with_report(vcfg):
    _write_postrelease(vcfg, 3, "HEALTHY")
    _write_postrelease(vcfg, 5, "INCOMPLETE")
    _iter_dir(vcfg, 7).mkdir(parents=True)                   # no postrelease.md
    _write_postrelease(vcfg, 9, "BROKEN")                    # >= N: ignored
    _write_postrelease(vcfg, 12, "HEALTHY")                  # > N: ignored
    assert foundry.previous_postrelease_verdict(vcfg, 9) == "INCOMPLETE"
    assert foundry.previous_postrelease_verdict(vcfg, 5) == "HEALTHY"
    assert foundry.previous_postrelease_verdict(vcfg, 10) == "BROKEN"
    assert foundry.previous_postrelease_verdict(vcfg, 3) is None


def test_eb9_empty_or_missing_state_is_none(vcfg, tmp_path):
    from types import SimpleNamespace
    missing = SimpleNamespace(state=tmp_path / "no-such-state")
    assert not missing.state.exists()
    assert foundry.previous_postrelease_verdict(missing, 50) is None
    pathlib.Path(vcfg.state).mkdir(parents=True, exist_ok=True)
    assert not any(pathlib.Path(vcfg.state).iterdir())       # empty state dir
    assert foundry.previous_postrelease_verdict(vcfg, 50) is None


def test_eb9_unreadable_state_never_raises(tmp_path):
    from types import SimpleNamespace
    f = tmp_path / "not-a-dir"
    f.write_text("x")
    cfg = SimpleNamespace(state=f)   # a FILE, not a dir (Path, like ProductConfig.state)
    assert foundry.previous_postrelease_verdict(cfg, 50) is None


# ==========================================================================
# EB10 -- parser accepts INCOMPLETE; status attention unaffected
# ==========================================================================
def test_eb10_parse_incomplete_token():
    assert foundry.parse_postrelease_verdict("x\nPOSTRELEASE: INCOMPLETE\n") == "INCOMPLETE"
    assert foundry.parse_postrelease_verdict("x\nPOSTRELEASE: HEALTHY\n") == "HEALTHY"
    assert foundry.parse_postrelease_verdict("x\nPOSTRELEASE: BROKEN\n") == "BROKEN"
    assert foundry.parse_postrelease_verdict("x\nPOSTRELEASE: MAYBE\n") is None


def test_eb10_gather_status_incomplete_no_attention(tmp_path, monkeypatch):
    class _Stub:
        def render(self):
            return "live-lag: OK -- stub"
    monkeypatch.setattr(foundry, "live_lag_status", lambda *a, **k: _Stub())
    cfg = foundry.load_config(str(_write_cfg(tmp_path)))
    _write_postrelease(cfg, 4, "INCOMPLETE")
    s = foundry.gather_status(cfg)
    assert s.postrelease == "INCOMPLETE"
    assert s.attention is False
    # control: BROKEN latest does demand attention
    _write_postrelease(cfg, 5, "BROKEN")
    assert foundry.gather_status(cfg).attention is True


# ==========================================================================
# EB11 -- ARCHITECTURE.md token list; both modules import
# ==========================================================================
def test_eb11_architecture_lists_incomplete_token():
    txt = (REPO_ROOT / "ARCHITECTURE.md").read_text()
    assert "POSTRELEASE: HEALTHY|BROKEN|INCOMPLETE" in txt


def test_eb11_modules_import():
    proc = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"],
                          cwd=str(REPO_ROOT), capture_output=True, text=True,
                          timeout=120)
    assert proc.returncode == 0, proc.stderr
