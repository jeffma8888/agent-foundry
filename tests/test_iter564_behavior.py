"""Black-box behaviour tests for iter 564 -- `foundry notify-test --config P
[--kind K] [--json]` fires the product's `notify_cmd` once with a synthetic
hold and reports its exit code, stdout and stderr (exit 0 OK / 1 FAILED /
2 NOT CONFIGURED). Additive-dormant: read-only, no pipeline caller.

ISOLATION: written from the PM spec (EB1-EB12), the README (# 70.), the CLI's
own --help/output and existing tests/ conventions ONLY. The implementation
source, the engineer/reviewer notes and `git diff` were NOT read. Every
fixture (config JSON, work root, output files) lives in tmp_path; no
gitignored ambient state is read. Pagers are stood in for by real `sh`
commands.
"""
import io
import json
import os
import pathlib
import re
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))
import foundry  # noqa: E402

NAME = "demo564"
DETAIL = f"notify-test from foundry for {NAME}"
JSON_KEYS = {"product", "configured", "kind", "returncode", "timed_out",
             "error", "stdout", "stderr", "verdict", "exit_code"}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _config(tmp_path, notify_cmd="true", omit=False, make_state=True):
    work = tmp_path / "wr"
    if make_state:
        (work / "state").mkdir(parents=True, exist_ok=True)
    data = {
        "name": NAME,
        "repo": str(tmp_path / "repo"),
        "allowed_push_repo": "none",
        "branch": "main",
        "work_root": str(work),
        "push_enabled": False,
        "test_cmd": "true",
    }
    if not omit:
        data["notify_cmd"] = notify_cmd
    p = tmp_path / "cfgdir" / "config.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n")
    return p


def _run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            rc = foundry.main(["notify-test", *argv])
        except SystemExit as e:  # argparse / sys.exit style dispatch
            rc = e.code
    return rc, out.getvalue(), err.getvalue()


def _last_line(text):
    lines = [ln for ln in text.splitlines() if ln.strip()]
    return lines[-1] if lines else ""


def _snapshot(root):
    snap = {}
    for p in sorted(pathlib.Path(root).rglob("*")):
        if p.is_file():
            st = p.stat()
            snap[str(p)] = (p.read_bytes(), st.st_mtime_ns)
        else:
            snap[str(p)] = "dir"
    return snap


class _RunRecorder:
    """Wraps the real subprocess.run, counting calls (and their kwargs)."""

    def __init__(self, real, raises=None):
        self.real = real
        self.raises = raises
        self.calls = []

    def __call__(self, *a, **k):
        self.calls.append((a, k))
        if self.raises is not None:
            raise self.raises
        return self.real(*a, **k)


# --------------------------------------------------------------------------
# EB1 -- exit-0 command runs exactly once via the shell; exit 0, verdict: OK
# --------------------------------------------------------------------------
def test_eb1_ok_command_runs_once_through_shell(tmp_path, monkeypatch):
    marker = tmp_path / "count"
    cfg = _config(tmp_path, notify_cmd=f"echo x >> '{marker}'")
    rec = _RunRecorder(subprocess.run)
    monkeypatch.setattr(subprocess, "run", rec)
    rc, out, err = _run("--config", str(cfg))
    assert rc == 0, (out, err)
    assert _last_line(out) == "verdict: OK"
    assert marker.read_text() == "x\n"  # ran exactly once
    assert len(rec.calls) == 1
    assert rec.calls[0][1].get("shell") is True


def test_eb1_real_cli_subprocess_exit_zero(tmp_path):
    cfg = _config(tmp_path, notify_cmd="exit 0")
    proc = subprocess.run([sys.executable, str(_ROOT / "foundry.py"),
                           "notify-test", "--config", str(cfg)],
                          capture_output=True, text=True, cwd=str(tmp_path),
                          timeout=120)
    assert proc.returncode == 0, proc.stderr
    assert _last_line(proc.stdout) == "verdict: OK"
    assert "Traceback" not in proc.stderr


# --------------------------------------------------------------------------
# EB2 / EB3 -- env KIND/DETAIL; --kind replaces only KIND
# --------------------------------------------------------------------------
def _printf_cmd(target):
    return f'printf "%s|%s" "$FOUNDRY_HOLD_KIND" "$FOUNDRY_HOLD_DETAIL" > \'{target}\''


def test_eb2_default_kind_and_detail_env(tmp_path):
    target = tmp_path / "out"
    cfg = _config(tmp_path, notify_cmd=_printf_cmd(target))
    rc, out, err = _run("--config", str(cfg))
    assert rc == 0, (out, err)
    assert target.read_text() == f"test|{DETAIL}"


def test_eb2_inherits_os_environ(tmp_path, monkeypatch):
    target = tmp_path / "inh"
    monkeypatch.setenv("NT564_INHERITED", "carried-over")
    cfg = _config(tmp_path, notify_cmd=f'printf "%s" "$NT564_INHERITED" > \'{target}\'')
    rc, _, _ = _run("--config", str(cfg))
    assert rc == 0
    assert target.read_text() == "carried-over"


def test_eb3_kind_flag_replaces_kind_only(tmp_path):
    target = tmp_path / "out"
    cfg = _config(tmp_path, notify_cmd=_printf_cmd(target))
    rc, out, err = _run("--config", str(cfg), "--kind", "hotfix")
    assert rc == 0, (out, err)
    assert target.read_text() == f"hotfix|{DETAIL}"


# --------------------------------------------------------------------------
# EB4 -- env-name parity with the real _notify_human_hold seam
# --------------------------------------------------------------------------
def test_eb4_env_name_parity_with_real_seam(tmp_path):
    import dataclasses
    verb_file = tmp_path / "verb_names"
    seam_file = tmp_path / "seam_names"
    tmpl = "env | grep '^FOUNDRY_HOLD_' | cut -d= -f1 | sort > '{}'"
    cfg_path = _config(tmp_path, notify_cmd=tmpl.format(verb_file))
    rc, out, err = _run("--config", str(cfg_path))
    assert rc == 0, (out, err)

    cfg = foundry.read_config(str(cfg_path))
    cfg = dataclasses.replace(cfg, notify_cmd=tmpl.format(seam_file))
    pathlib.Path(cfg.state).mkdir(parents=True, exist_ok=True)
    foundry._notify_human_hold(cfg, "test", DETAIL)
    assert seam_file.exists(), "real seam did not run its command"

    verb_names = verb_file.read_text().split()
    seam_names = seam_file.read_text().split()
    assert verb_names == seam_names
    assert set(verb_names) == {"FOUNDRY_HOLD_KIND", "FOUNDRY_HOLD_DETAIL"}


# --------------------------------------------------------------------------
# EB5 -- non-zero exit -> exit 1, exit code + stderr shown, FAILED
# --------------------------------------------------------------------------
def test_eb5_nonzero_command_fails(tmp_path):
    cfg = _config(tmp_path, notify_cmd="echo boom >&2; exit 3")
    rc, out, err = _run("--config", str(cfg))
    assert rc == 1
    lines = [ln.strip() for ln in out.splitlines()]
    assert "exit code: 3" in lines
    assert "boom" in out + err
    assert _last_line(out) == "verdict: FAILED"


# --------------------------------------------------------------------------
# EB6 -- timeout (module constant read at call time) -> exit 1, never raises
# --------------------------------------------------------------------------
def test_eb6_timeout_constant_default():
    assert foundry.NOTIFY_TEST_TIMEOUT_SECONDS == 30


def test_eb6_timeout_fails_without_raising(tmp_path, monkeypatch):
    monkeypatch.setattr(foundry, "NOTIFY_TEST_TIMEOUT_SECONDS", 1)
    cfg = _config(tmp_path, notify_cmd="sleep 5")
    rc, out, err = _run("--config", str(cfg))
    assert rc == 1
    assert "timed out" in out
    assert _last_line(out) == "verdict: FAILED"
    assert "Traceback" not in out + err


def test_eb6_timeout_value_passed_is_read_at_call_time(tmp_path, monkeypatch):
    monkeypatch.setattr(foundry, "NOTIFY_TEST_TIMEOUT_SECONDS", 7)
    rec = _RunRecorder(subprocess.run)
    monkeypatch.setattr(subprocess, "run", rec)
    cfg = _config(tmp_path, notify_cmd="true")
    rc, _, _ = _run("--config", str(cfg))
    assert rc == 0
    assert len(rec.calls) == 1
    assert rec.calls[0][1].get("timeout") == 7


# --------------------------------------------------------------------------
# EB7 -- spawn raising -> exit 1, FAILED, exception type name, no traceback
# --------------------------------------------------------------------------
@pytest.mark.parametrize("exc", [OSError("no spawn"), RuntimeError("weird")])
def test_eb7_spawn_error_fails_cleanly(tmp_path, monkeypatch, exc):
    rec = _RunRecorder(subprocess.run, raises=exc)
    monkeypatch.setattr(subprocess, "run", rec)
    cfg = _config(tmp_path, notify_cmd="true")
    rc, out, err = _run("--config", str(cfg))
    assert rc == 1
    assert len(rec.calls) == 1
    assert type(exc).__name__ in out
    assert _last_line(out) == "verdict: FAILED"
    assert "Traceback" not in out + err


# --------------------------------------------------------------------------
# EB8 -- empty / absent notify_cmd -> exit 2, no subprocess, hint line
# --------------------------------------------------------------------------
@pytest.mark.parametrize("omit,value", [(False, ""), (True, None)])
def test_eb8_not_configured(tmp_path, monkeypatch, omit, value):
    rec = _RunRecorder(subprocess.run)
    monkeypatch.setattr(subprocess, "run", rec)
    cfg = _config(tmp_path, notify_cmd=value, omit=omit)
    rc, out, err = _run("--config", str(cfg))
    assert rc == 2
    assert rec.calls == []
    assert "verdict: NOT CONFIGURED" in out
    hint = [ln for ln in (out + err).splitlines()
            if "notify_cmd" in ln and "overlay" in ln and "--set notify_cmd=" in ln]
    assert hint, out + err


# --------------------------------------------------------------------------
# EB9 -- --json: one document, keys, exit_code == process status in every arm
# --------------------------------------------------------------------------
def _json_arm(tmp_path, monkeypatch, arm):
    if arm == "ok":
        cfg = _config(tmp_path, notify_cmd="echo hi")
    elif arm == "fail":
        cfg = _config(tmp_path, notify_cmd="echo boom >&2; exit 3")
    elif arm == "timeout":
        monkeypatch.setattr(foundry, "NOTIFY_TEST_TIMEOUT_SECONDS", 1)
        cfg = _config(tmp_path, notify_cmd="sleep 5")
    elif arm == "spawn":
        monkeypatch.setattr(subprocess, "run",
                            _RunRecorder(subprocess.run, raises=OSError("x")))
        cfg = _config(tmp_path, notify_cmd="true")
    else:
        cfg = _config(tmp_path, notify_cmd="")
    return _run("--config", str(cfg), "--json")


@pytest.mark.parametrize("arm,code,verdict", [
    ("ok", 0, "OK"), ("fail", 1, "FAILED"), ("timeout", 1, "FAILED"),
    ("spawn", 1, "FAILED"), ("unset", 2, "NOT CONFIGURED")])
def test_eb9_json_document(tmp_path, monkeypatch, arm, code, verdict):
    rc, out, err = _json_arm(tmp_path, monkeypatch, arm)
    doc = json.loads(out)  # exactly one document, nothing else on stdout
    assert isinstance(doc, dict)
    assert JSON_KEYS <= set(doc)
    assert rc == code
    assert doc["exit_code"] == rc
    assert doc["verdict"] == verdict
    assert doc["product"] == NAME
    assert doc["kind"] == "test"
    assert isinstance(doc["configured"], bool)
    assert doc["configured"] is (arm != "unset")
    assert isinstance(doc["timed_out"], bool)
    assert doc["timed_out"] is (arm == "timeout")
    assert doc["returncode"] is None or isinstance(doc["returncode"], int)
    assert doc["error"] is None or isinstance(doc["error"], str)
    if arm == "ok":
        assert doc["returncode"] == 0 and doc["error"] is None
        assert "hi" in doc["stdout"]
    if arm == "fail":
        assert doc["returncode"] == 3
        assert "boom" in doc["stderr"]
    if arm == "spawn":
        assert doc["returncode"] is None
        assert "OSError" in (doc["error"] or "")


def test_eb9_json_kind_flag(tmp_path):
    cfg = _config(tmp_path, notify_cmd="true")
    rc, out, _ = _run("--config", str(cfg), "--json", "--kind", "hotfix")
    assert rc == 0
    assert json.loads(out)["kind"] == "hotfix"


# --------------------------------------------------------------------------
# EB10 -- unreadable config: shared one-line stderr, empty stdout, no state dir
# --------------------------------------------------------------------------
@pytest.mark.parametrize("kind", ["missing", "badjson"])
def test_eb10_unreadable_config(tmp_path, kind):
    p = tmp_path / "config.json"
    if kind == "badjson":
        p.write_text("{not json")
    rc, out, err = _run("--config", str(p))
    assert rc not in (0, None)
    assert out == ""
    assert "foundry notify-test: cannot read config" in err
    assert len([ln for ln in err.splitlines() if ln.strip()]) == 1
    assert "Traceback" not in err


def test_eb10_real_cli_missing_config_no_traceback(tmp_path):
    proc = subprocess.run([sys.executable, str(_ROOT / "foundry.py"),
                           "notify-test", "--config", str(tmp_path / "nope.json")],
                          capture_output=True, text=True, cwd=str(tmp_path),
                          timeout=120)
    assert proc.returncode != 0
    assert proc.stdout == ""
    assert "foundry notify-test: cannot read config" in proc.stderr
    assert "Traceback" not in proc.stderr


def test_eb10_never_creates_state_dir(tmp_path):
    cfg = _config(tmp_path, notify_cmd="true", make_state=False)
    state = tmp_path / "wr" / "state"
    assert not state.exists()  # fixture sanity
    rc, out, err = _run("--config", str(cfg))
    assert rc == 0, (out, err)
    assert not state.exists()
    assert not (tmp_path / "wr").exists()


# --------------------------------------------------------------------------
# EB11 -- writes nothing, no log(), no events; dormant (only main() calls it)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("cmd,code", [("true", 0), ("echo boom >&2; exit 3", 1), ("", 2)])
def test_eb11_writes_nothing_and_never_logs(tmp_path, monkeypatch, cmd, code):
    cfg = _config(tmp_path, notify_cmd=cmd)
    state = tmp_path / "wr" / "state"
    (state / "events.jsonl").write_text('{"pre": 1}\n')
    logged = []
    monkeypatch.setattr(foundry, "log", lambda *a, **k: logged.append(a))
    before = _snapshot(tmp_path)
    rc, out, _ = _run("--config", str(cfg))
    assert rc == code
    assert "verdict:" in out  # the verb really ran (not an argparse reject)
    assert _snapshot(tmp_path) == before
    assert logged == []


def test_eb11_dormant_only_main_calls_it():
    src = (_ROOT / "foundry.py").read_text()
    calls = re.findall(r"(?<!def )\bnotify_test_cli\(", src)
    assert len(calls) == 1, calls
    assert "def notify_test_cli(" in src
    for other in ("dispatcher.py", "watchdog.py"):
        p = _ROOT / other
        if p.exists():
            assert "notify_test_cli" not in p.read_text()
            assert "notify-test" not in p.read_text()


def test_eb11_callable_signature_defaults(tmp_path, capsys):
    cfg = foundry.read_config(str(_config(tmp_path, notify_cmd="true")))
    assert foundry.notify_test_cli(cfg) == 0
    assert _last_line(capsys.readouterr().out) == "verdict: OK"


# --------------------------------------------------------------------------
# EB12 -- _notify_human_hold byte-identical to the pre-change tree
# --------------------------------------------------------------------------
def _func_block(src, name):
    lines = src.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith(f"def {name}("))
    end = start + 1
    while end < len(lines) and not re.match(r"^(def |class |@|[A-Za-z_])", lines[end]):
        end += 1
    # trailing column-0 comments / blanks belong to whatever follows
    while end > start + 1 and (not lines[end - 1].strip() or lines[end - 1].startswith("#")):
        end -= 1
    return "\n".join(lines[start:end]).rstrip()


def test_eb12_notify_human_hold_unchanged_vs_head():
    def _git(*a):
        return subprocess.run(["git", "-C", str(_ROOT), *a],
                              capture_output=True, text=True, timeout=60)
    road = _git("show", "HEAD:PLATFORM_ROADMAP.md")
    if road.returncode != 0:
        pytest.skip("no git history available")
    if "- iter 564 " in road.stdout:
        pytest.skip("iter 564 already committed; HEAD now holds the change")
    head = _git("show", "HEAD:foundry.py")
    assert head.returncode == 0
    now = (_ROOT / "foundry.py").read_text()
    assert _func_block(now, "_notify_human_hold") == _func_block(head.stdout, "_notify_human_hold")


def test_eb12_seam_still_fires_hold_env(tmp_path):
    """Behavioural guard on the seam itself: KIND/DETAIL reach its command."""
    import dataclasses
    target = tmp_path / "seam"
    cfg = foundry.read_config(str(_config(tmp_path)))
    cfg = dataclasses.replace(cfg, notify_cmd=_printf_cmd(target))
    pathlib.Path(cfg.state).mkdir(parents=True, exist_ok=True)
    foundry._notify_human_hold(cfg, "auth", "some detail")
    assert target.read_text() == "auth|some detail"
