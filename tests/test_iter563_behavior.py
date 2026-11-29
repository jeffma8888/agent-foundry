"""Black-box behaviour tests for iter 563 -- `postrelease_step` fires the
opt-in `notify_cmd` (via `_notify_human_hold(cfg, "hotfix", detail)`) exactly
when it moves HOTFIX_NEEDED.md from absent to present (a BROKEN verdict, or a
second INCOMPLETE in a row). No verdict or flag semantics change.

ISOLATION: written from the PM spec (EB1-EB9), the README/roadmap and the
existing tests/ conventions ONLY (tests/test_iter562_behavior.py helper
shapes). The implementation source, the engineer/reviewer notes and `git diff`
were NOT read. Every fixture lives in tmp_path; no gitignored ambient state is
read. The only real subprocess is EB9's tmp-file-writing notify_cmd.
"""
import pathlib
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import foundry  # noqa: E402

SHA = "abc1234"
ITER = 7
BROKEN_DETAIL = "post-release BROKEN raised HOTFIX_NEEDED.md for abc1234: tests failed"


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _cfg(tmp_path, **over):
    state = tmp_path / "state"
    state.mkdir(parents=True, exist_ok=True)
    work = tmp_path / "work"
    work.mkdir(parents=True, exist_ok=True)
    night = tmp_path / "night.log"
    night.write_text("")
    data = dict(name="demo", repo=str(tmp_path / "repo"), branch="main",
                state=state, work_root=work, postrelease_enabled=True,
                night_log=night, notify_cmd="")
    data.update(over)
    cfg = SimpleNamespace(**data)
    (state / f"iter-{ITER:02d}").mkdir(parents=True, exist_ok=True)
    return cfg


def _script(monkeypatch, result):
    calls = {"verify": 0}

    def _verify(*a, **k):
        calls["verify"] += 1
        return result
    monkeypatch.setattr(foundry, "verify_fresh_clone", _verify)
    return calls


def _recorder(monkeypatch, raises=False):
    rec = []

    def _notify(cfg, kind, detail):
        rec.append((cfg, kind, detail))
        if raises:
            raise RuntimeError("pager exploded")
    monkeypatch.setattr(foundry, "_notify_human_hold", _notify)
    return rec


def _flag(cfg):
    return pathlib.Path(foundry.hotfix_flag_path(cfg))


def _raise_flag(cfg):
    f = _flag(cfg)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("pre-existing hotfix flag\n")
    return f


def _artifact(cfg, n=ITER):
    return pathlib.Path(cfg.state) / f"iter-{n:02d}" / "postrelease.md"


def _last_line(path):
    lines = [ln for ln in pathlib.Path(path).read_text().splitlines() if ln.strip()]
    return lines[-1].strip()


def _write_prev_incomplete(cfg, n=ITER - 1):
    d = pathlib.Path(cfg.state) / f"iter-{n:02d}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "postrelease.md").write_text(
        "post-release verification report\n\nPOSTRELEASE: INCOMPLETE\n")


def _broken(detail="tests failed"):
    return foundry.PostReleaseResult(False, False, detail)


def _healthy():
    return foundry.PostReleaseResult(True, False, "ok")


def _incomplete():
    return foundry.PostReleaseResult(False, False, "timeout", incomplete=True)


# ==========================================================================
# EB1 -- BROKEN with no prior flag notifies exactly once
# ==========================================================================
def test_eb1_broken_raise_notifies_once(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    _script(monkeypatch, _broken())
    rec = _recorder(monkeypatch)
    assert not _flag(cfg).exists()
    foundry.postrelease_step(cfg, ITER, SHA)
    assert len(rec) == 1
    got_cfg, kind, detail = rec[0]
    assert got_cfg is cfg
    assert kind == "hotfix"
    assert detail == BROKEN_DETAIL
    assert _flag(cfg).exists()
    assert _last_line(_artifact(cfg)) == "POSTRELEASE: BROKEN"


# ==========================================================================
# EB2 -- BROKEN over an existing flag stays silent; flag still present
# ==========================================================================
def test_eb2_broken_over_existing_flag_silent(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    _raise_flag(cfg)
    _script(monkeypatch, _broken())
    rec = _recorder(monkeypatch)
    foundry.postrelease_step(cfg, ITER, SHA)
    assert rec == []
    assert _flag(cfg).exists()
    assert _last_line(_artifact(cfg)) == "POSTRELEASE: BROKEN"


def test_eb2_control_two_brokens_page_once(tmp_path, monkeypatch):
    """Control: an unfixed break across two runs pages once, not twice."""
    cfg = _cfg(tmp_path)
    _script(monkeypatch, _broken())
    rec = _recorder(monkeypatch)
    foundry.postrelease_step(cfg, ITER, SHA)
    (pathlib.Path(cfg.state) / "iter-08").mkdir(parents=True, exist_ok=True)
    foundry.postrelease_step(cfg, 8, SHA)
    assert len(rec) == 1
    assert _flag(cfg).exists()


# ==========================================================================
# EB3 -- HEALTHY never notifies; flag cleared as before
# ==========================================================================
@pytest.mark.parametrize("pre_flag", [False, True])
def test_eb3_healthy_silent_and_clears_flag(tmp_path, monkeypatch, pre_flag):
    cfg = _cfg(tmp_path)
    if pre_flag:
        _raise_flag(cfg)
    _script(monkeypatch, _healthy())
    rec = _recorder(monkeypatch)
    foundry.postrelease_step(cfg, ITER, SHA)
    assert rec == []
    assert not _flag(cfg).exists()
    assert _last_line(_artifact(cfg)) == "POSTRELEASE: HEALTHY"


# ==========================================================================
# EB4 -- a single INCOMPLETE raises no flag and notifies nothing
# ==========================================================================
def test_eb4_single_incomplete_silent(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    _script(monkeypatch, _incomplete())
    rec = _recorder(monkeypatch)
    foundry.postrelease_step(cfg, ITER, SHA)
    assert rec == []
    assert not _flag(cfg).exists()
    assert _last_line(_artifact(cfg)) == "POSTRELEASE: INCOMPLETE"


# ==========================================================================
# EB5 -- a second INCOMPLETE in a row raises the flag and notifies once
# ==========================================================================
def test_eb5_second_incomplete_notifies(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    _write_prev_incomplete(cfg)
    _script(monkeypatch, _incomplete())
    rec = _recorder(monkeypatch)
    foundry.postrelease_step(cfg, ITER, SHA)
    assert len(rec) == 1
    _, kind, detail = rec[0]
    assert kind == "hotfix"
    assert detail.startswith(
        "post-release INCOMPLETE raised HOTFIX_NEEDED.md for abc1234")
    assert _flag(cfg).exists()


def test_eb5_second_incomplete_over_existing_flag_silent(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    _write_prev_incomplete(cfg)
    _raise_flag(cfg)
    _script(monkeypatch, _incomplete())
    rec = _recorder(monkeypatch)
    foundry.postrelease_step(cfg, ITER, SHA)
    assert rec == []
    assert _flag(cfg).exists()


# ==========================================================================
# EB6 -- infra-skipped HEALTHY and a disabled post-release never notify
# ==========================================================================
def test_eb6_infra_skipped_healthy_silent(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    _script(monkeypatch, foundry.PostReleaseResult(True, True, "net down"))
    rec = _recorder(monkeypatch)
    foundry.postrelease_step(cfg, ITER, SHA)
    assert rec == []
    assert not _flag(cfg).exists()


def test_eb6_disabled_postrelease_silent(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path, postrelease_enabled=False)
    calls = _script(monkeypatch, _broken())
    rec = _recorder(monkeypatch)
    foundry.postrelease_step(cfg, ITER, SHA)
    assert rec == []
    assert calls["verify"] == 0
    assert not _flag(cfg).exists()


# ==========================================================================
# EB7 -- a raising notifier never changes the release verdict
# ==========================================================================
def test_eb7_raising_notifier_does_not_propagate(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    _script(monkeypatch, _broken())
    rec = _recorder(monkeypatch, raises=True)
    ret = foundry.postrelease_step(cfg, ITER, SHA)
    assert len(rec) == 1                      # it really was called (and raised)
    assert ret.sentinel == "POSTRELEASE: BROKEN"
    assert _flag(cfg).exists()
    assert _last_line(_artifact(cfg)) == "POSTRELEASE: BROKEN"


# ==========================================================================
# EB8 -- the notified detail is capped at HOTFIX_NOTIFY_DETAIL_CHARS (500)
# ==========================================================================
def test_eb8_constant_value():
    assert foundry.HOTFIX_NOTIFY_DETAIL_CHARS == 500


def test_eb8_long_detail_truncated(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    _script(monkeypatch, _broken("x" * 2000))
    rec = _recorder(monkeypatch)
    foundry.postrelease_step(cfg, ITER, SHA)
    assert len(rec) == 1
    detail = rec[0][2]
    assert len(detail) == foundry.HOTFIX_NOTIFY_DETAIL_CHARS
    assert detail.startswith("post-release BROKEN raised HOTFIX_NEEDED.md for abc1234: x")


# ==========================================================================
# EB9 -- end to end through the real _notify_human_hold and a shell notify_cmd
# ==========================================================================
def _notify_cmd(out):
    return f'printf "%s|%s" "$FOUNDRY_HOLD_KIND" "$FOUNDRY_HOLD_DETAIL" > "{out}"'


def test_eb9_end_to_end_broken_runs_notify_cmd(tmp_path, monkeypatch):
    out = tmp_path / "notified.txt"
    cfg = _cfg(tmp_path, notify_cmd=_notify_cmd(out))
    _script(monkeypatch, _broken())
    foundry.postrelease_step(cfg, ITER, SHA)
    assert out.exists()
    assert out.read_text().rstrip("\n") == "hotfix|" + BROKEN_DETAIL
    assert _flag(cfg).exists()


def test_eb9_end_to_end_healthy_never_runs_notify_cmd(tmp_path, monkeypatch):
    out = tmp_path / "notified.txt"
    cfg = _cfg(tmp_path, notify_cmd=_notify_cmd(out))
    _script(monkeypatch, _healthy())
    foundry.postrelease_step(cfg, ITER, SHA)
    assert not out.exists()
    assert _last_line(_artifact(cfg)) == "POSTRELEASE: HEALTHY"


def test_eb9_empty_notify_cmd_sends_nothing(tmp_path, monkeypatch):
    """Default (empty notify_cmd) through the REAL seam: no error, verdict intact."""
    cfg = _cfg(tmp_path)
    _script(monkeypatch, _broken())
    ret = foundry.postrelease_step(cfg, ITER, SHA)
    assert ret.sentinel == "POSTRELEASE: BROKEN"
    assert _flag(cfg).exists()
