"""Black-box behaviour tests for iter 581 -- `foundry history --since Nd|YYYY-MM-DD`
windows the per-product outcome ledger to the iterations whose own
"iteration N begins" event falls inside the calendar window, applied BEFORE
--limit, combinable with --json, and leaves the default `history` path
byte-identical.

ISOLATION CONTRACT (honored): written solely from the iter-581 PM spec's
Expected Behaviors (1-9), the README/roadmap, the conventions under `tests/`
and the product's OBSERVABLE runtime interface (public names, signatures,
`--help`, CLI output). The implementation source, the engineer's/reviewer's
notes and `git diff` were not read.

Fully offline: every config / state dir / events file lives under tmp_path;
the ambient events log and state dirs are never read.
"""
import copy
import inspect
import io
import json
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import foundry  # noqa: E402

DASH = "\u2014\u2014"
JSON_KEYS = {"product", "total", "shipped", "reverted", "broken", "exit_code", "records"}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _write_cfg(tmp_path, name="histprod"):
    base = pathlib.Path(tmp_path) / name
    base.mkdir(parents=True, exist_ok=True)
    data = {
        "name": name,
        "repo": str(base / "repo"),
        "allowed_push_repo": name,
        "vision": str(base / "VISION.md"),
        "work_root": str(base / "work"),
    }
    p = base / "config.json"
    p.write_text(json.dumps(data))
    return p


def _begin(n, ts):
    return {"ts": ts, "kind": "iteration",
            "msg": f"{DASH} iteration {n:02d} begins (origin/main abc1234; power: x) {DASH}"}


def _final(cfg, n, action):
    d = pathlib.Path(cfg.state) / f"iter-{n:02d}"
    d.mkdir(parents=True, exist_ok=True)
    if action is not None:
        (d / "final.md").write_text(f"# final\n\nsome detail\n\n{action}\n")
    return d


def _write_events(cfg, records, extra_lines=()):
    path = pathlib.Path(cfg.events_log)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r) for r in records] + list(extra_lines)
    path.write_text("\n".join(lines) + "\n")
    return path


def _fixture(tmp_path, with_events=True, iter5=False):
    cp = _write_cfg(tmp_path)
    cfg = foundry.load_config(str(cp))
    _final(cfg, 1, "ACTION: PUSHED abc1234")
    _final(cfg, 2, "ACTION: PUSHED abc1234")
    _final(cfg, 3, "ACTION: REVERTED")
    _final(cfg, 4, "ACTION: PUSHED abc1234")
    events = [
        _begin(1, "2026-01-01T12:00:00+00:00"),
        _begin(2, "2026-01-15T12:00:00+00:00"),
        _begin(3, "2026-01-15T12:00:00+00:00"),
    ]
    if iter5:
        _final(cfg, 5, None)
        events.append(_begin(5, "2026-01-15T12:00:00+00:00"))
    if with_events:
        _write_events(cfg, events)
    return cp, cfg


def _capture(fn, *a, **k):
    out, err = io.StringIO(), io.StringIO()
    old_out, old_err = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = out, err
    try:
        try:
            rc = fn(*a, **k)
        except SystemExit as exc:
            rc = ("SystemExit", exc.code)
    finally:
        sys.stdout, sys.stderr = old_out, old_err
    return rc, out.getvalue(), err.getvalue()


def _main(*args):
    return _capture(foundry.main, list(args))


def _snapshot(root):
    root = pathlib.Path(root)
    return sorted((str(p.relative_to(root)), p.stat().st_mtime_ns,
                   p.read_bytes().hex() if p.is_file() else "<dir>")
                  for p in root.rglob("*"))


# --------------------------------------------------------------------------
# Behavior 1 -- iterations_begun pure helper
# --------------------------------------------------------------------------
def test_b1_iterations_begun_matches_begin_messages():
    recs = [{"msg": f"{DASH} iteration 05 begins (origin/main abc; power: x) {DASH}"},
            {"msg": "iteration 7 begins"},
            {"msg": "iteration 7 begins again"}]
    before = copy.deepcopy(recs)
    got = foundry.iterations_begun(recs)
    assert got == {5, 7}
    assert isinstance(got, set)
    assert recs == before, "input must not be mutated"


def test_b1_iterations_begun_skips_non_matches_without_raising():
    recs = [{}, {"kind": "iteration"}, {"msg": None}, {"msg": 3}, {"msg": ["iteration 1 begins"]},
            {"msg": "iter 9 SHIPPED"}, {"msg": "iteration 8 shipped"},
            {"msg": "reiteration 4 beginsx"}]
    before = copy.deepcopy(recs)
    assert foundry.iterations_begun(recs) == set()
    assert recs == before
    assert foundry.iterations_begun([]) == set()


def test_b1_kind_is_ignored():
    assert foundry.iterations_begun([{"kind": "info", "msg": "iteration 2 begins"}]) == {2}


# --------------------------------------------------------------------------
# Behavior 2 -- windowed human report
# --------------------------------------------------------------------------
def test_b2_since_date_windows_text_report(tmp_path):
    cp, _ = _fixture(tmp_path)
    rc, out, _ = _main("history", "--config", str(cp), "--since", "2026-01-10")
    assert rc == 0, out
    assert "iter-02" in out and "iter-03" in out
    assert "iter-01" not in out and "iter-04" not in out
    assert "2 iterations: 1 shipped, 1 reverted, 0 broken" in out


# --------------------------------------------------------------------------
# Behavior 3 -- windowed --json
# --------------------------------------------------------------------------
def test_b3_since_json_shape(tmp_path):
    cp, _ = _fixture(tmp_path)
    rc, out, _ = _main("history", "--config", str(cp), "--since", "2026-01-10", "--json")
    assert rc == 0, out
    doc = json.loads(out)  # ONE JSON document, nothing else
    assert set(doc) == JSON_KEYS
    rc_plain, out_plain, _ = _main("history", "--config", str(cp), "--json")
    assert set(json.loads(out_plain)) == set(doc), "same keys as plain history --json"
    assert doc["total"] == 2
    assert [r["iteration"] for r in doc["records"]] == [2, 3]
    assert doc["shipped"] == 1 and doc["reverted"] == 1 and doc["broken"] == 0
    assert doc["exit_code"] == 0


# --------------------------------------------------------------------------
# Behavior 4 -- window BEFORE limit
# --------------------------------------------------------------------------
def test_b4_window_applies_before_limit(tmp_path):
    cp, _ = _fixture(tmp_path)
    rc, out, _ = _main("history", "--config", str(cp), "--since", "2026-01-10",
                       "--limit", "1", "--json")
    assert rc == 0, out
    doc = json.loads(out)
    assert [r["iteration"] for r in doc["records"]] == [3]
    assert doc["total"] == 1
    rc, out, _ = _main("history", "--config", str(cp), "--since", "2026-01-10", "--limit", "1")
    assert rc == 0
    assert "iter-03" in out and "iter-04" not in out and "iter-02" not in out


# --------------------------------------------------------------------------
# Behavior 5 -- empty window / no events log
# --------------------------------------------------------------------------
@pytest.mark.parametrize("variant", ["late_window", "no_events_log"])
def test_b5_empty_window_exit2(tmp_path, variant):
    if variant == "late_window":
        cp, cfg = _fixture(tmp_path)
        since = "2026-02-01"
    else:
        cp, cfg = _fixture(tmp_path, with_events=False)
        since = "2026-01-10"
        assert not pathlib.Path(cfg.events_log).exists()
    rc, out, _ = _main("history", "--config", str(cp), "--since", since)
    assert rc == 2, out
    assert "no iterations yet" in out
    assert "0 iterations: 0 shipped, 0 reverted, 0 broken" in out
    rc, out, _ = _main("history", "--config", str(cp), "--since", since, "--json")
    assert rc == 2
    doc = json.loads(out)
    assert doc["total"] == 0 and doc["records"] == [] and doc["exit_code"] == 2


# --------------------------------------------------------------------------
# Behavior 6 -- in-flight iteration reads no-ship
# --------------------------------------------------------------------------
def test_b6_begun_without_final_is_no_ship(tmp_path):
    cp, cfg = _fixture(tmp_path, iter5=True)
    rc, out, _ = _main("history", "--config", str(cp), "--since", "2026-01-10", "--json")
    doc = json.loads(out)
    by_iter = {r["iteration"]: r for r in doc["records"]}
    assert sorted(by_iter) == [2, 3, 5]
    plain = json.loads(_main("history", "--config", str(cp), "--json")[1])
    plain_by_iter = {r["iteration"]: r for r in plain["records"]}
    assert by_iter[5] == plain_by_iter[5], "same record/label as plain history"
    assert "no-ship" in json.dumps(by_iter[5])
    rc, out, _ = _main("history", "--config", str(cp), "--since", "2026-01-10")
    line5 = [ln for ln in out.splitlines() if "iter-05" in ln]
    assert line5 and "no-ship" in line5[0]


# --------------------------------------------------------------------------
# Behavior 7 -- bad --since is an argparse error
# --------------------------------------------------------------------------
def test_b7_bad_since_is_argparse_error(tmp_path):
    cp, _ = _fixture(tmp_path)
    rc, out, err = _main("history", "--config", str(cp), "--since", "7x")
    assert rc == ("SystemExit", 2)
    assert out == ""
    assert err.strip(), "argparse should explain the error on stderr"


# --------------------------------------------------------------------------
# Behavior 8 -- default path byte-identical, signatures pinned
# --------------------------------------------------------------------------
@pytest.mark.parametrize("as_json", [False, True])
def test_b8_default_path_byte_identical(tmp_path, as_json):
    cp, cfg = _fixture(tmp_path, iter5=True)
    argv = ["history", "--config", str(cp)] + (["--json"] if as_json else [])
    rc_main, out_main, _ = _main(*argv)
    rc_direct, out_direct, _ = _capture(foundry.history_cli, cfg, as_json=as_json)
    assert out_main == out_direct
    assert rc_main == rc_direct
    # without --since, ALL 5 iterations are shown (no window)
    if as_json:
        assert [r["iteration"] for r in json.loads(out_main)["records"]] == [1, 2, 3, 4, 5]
    else:
        assert "iter-01" in out_main and "iter-04" in out_main


def test_b8_signatures_unchanged():
    assert list(inspect.signature(foundry.history_cli).parameters) == ["cfg", "limit", "as_json"]
    assert list(inspect.signature(foundry.gather_history).parameters) == ["cfg", "limit"]


# --------------------------------------------------------------------------
# Behavior 9 -- seam bites; windowed verb writes nothing
# --------------------------------------------------------------------------
def test_b9_gather_events_seam_bites(tmp_path, monkeypatch):
    _, cfg = _fixture(tmp_path)
    real = foundry.gather_events(cfg)
    calls = []

    def stub(c, *a, **k):
        calls.append(c)
        s = copy.copy(real)
        try:
            s.records = [_begin(1, "2026-01-15T12:00:00+00:00")]
        except Exception:  # frozen dataclass
            import dataclasses
            s = dataclasses.replace(real, records=[_begin(1, "2026-01-15T12:00:00+00:00")])
        return s

    monkeypatch.setattr(foundry, "gather_events", stub)
    summ = foundry.gather_history_since(cfg, since=foundry.parse_since("2026-01-10"))
    assert calls, "gather_events seam must be called by bare name"
    assert [r.iteration if hasattr(r, "iteration") else r["iteration"]
            for r in summ.records] == [1]


def test_b9_since_none_applies_no_window(tmp_path):
    _, cfg = _fixture(tmp_path)
    summ = foundry.gather_history_since(cfg)
    assert summ.to_dict() == foundry.gather_history(cfg).to_dict()


def test_b9_windowed_verb_writes_nothing(tmp_path):
    cp, cfg = _fixture(tmp_path, iter5=True)
    # also a malformed events line and a non-dict record must be tolerated
    _write_events(cfg, [_begin(2, "2026-01-15T12:00:00+00:00"),
                        _begin(3, "2026-01-15T12:00:00+00:00")],
                  extra_lines=["{not json", "[1, 2]"])
    before = _snapshot(tmp_path)
    for extra in ([], ["--json"], ["--limit", "1"]):
        rc, out, _ = _main("history", "--config", str(cp), "--since", "2026-01-10", *extra)
        assert rc == 0, out
    rc, out, _ = _capture(foundry.history_since_cli, cfg, since=foundry.parse_since("2026-01-10"))
    assert rc == 0 and "iter-02" in out and "iter-03" in out and "iter-01" not in out
    assert _snapshot(tmp_path) == before
