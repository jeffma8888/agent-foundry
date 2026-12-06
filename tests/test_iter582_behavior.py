"""Black-box behaviour tests for iter 582 -- the `history`, `history --since`
and `company-history` text rollups gain an `, N no-ship` term so that
`shipped + reverted + no-ship == total` on every rollup line; JSON unchanged.

ISOLATION CONTRACT (honored): written solely from the iter-582 PM spec's
Expected Behaviors (1-8), the README/roadmap, the conventions under `tests/`
and the product's OBSERVABLE runtime interface (public names, CLI output).
The implementation source, the engineer's/reviewer's notes and `git diff`
were not read.

Fully offline: every config / state dir / events file / dispatch config lives
under tmp_path; no ambient products/ state is read.
"""
import io
import json
import pathlib
import re
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import foundry  # noqa: E402

R = foundry.IterationRecord
DASH = "\u2014\u2014"
HISTORY_JSON_KEYS = {"product", "total", "shipped", "reverted", "broken",
                     "exit_code", "records"}
COMPANY_JSON_KEYS = {"dispatch_config", "products", "disabled", "errors",
                     "n_products", "n_disabled", "n_errors",
                     "total", "shipped", "reverted", "broken",
                     "exit_code", "verdict"}
RECORD_JSON_KEYS = {"iteration", "action", "postrelease", "label"}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _hs(records, product="alpha"):
    return foundry.HistorySummary(product, tuple(records))


def _spec_example():
    """B2's example: PUSHED/HEALTHY, PUSHED/BROKEN, REVERTED, None, None."""
    return (R(1, "PUSHED", "HEALTHY"), R(2, "PUSHED", "BROKEN"),
            R(3, "REVERTED", None), R(4, None, None), R(5, None, None))


def _write_cfg(base, name):
    base = pathlib.Path(base) / name
    base.mkdir(parents=True, exist_ok=True)
    (base / "repo").mkdir(exist_ok=True)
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


def _iter(cfg, n, action_line=None, postrelease=None):
    d = pathlib.Path(cfg.state) / f"iter-{n:02d}"
    d.mkdir(parents=True, exist_ok=True)
    if action_line is not None:
        (d / "final.md").write_text(f"# final\n\ndetail\n\n{action_line}\n")
    if postrelease is not None:
        (d / "postrelease.md").write_text(f"report\n\nPOSTRELEASE: {postrelease}\n")
    return d


def _begin(n, ts):
    return {"ts": ts, "kind": "iteration",
            "msg": f"{DASH} iteration {n:02d} begins (origin/main abc1234; power: x) {DASH}"}


def _write_events(cfg, records):
    path = pathlib.Path(cfg.events_log)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n")


def _three_product(tmp_path, name="histprod"):
    """One PUSHED, one REVERTED, one iteration with no final.md (B4)."""
    cp = _write_cfg(tmp_path, name)
    cfg = foundry.load_config(str(cp))
    _iter(cfg, 1, "ACTION: PUSHED abc1234")
    _iter(cfg, 2, "ACTION: REVERTED")
    _iter(cfg, 3, None)
    return cp, cfg


def _since_product(tmp_path):
    """iter 1 shipped (old), iter 2 shipped (in window), iter 3 reverted (old),
    iter 4 no-ship (in window)."""
    cp = _write_cfg(tmp_path, "winprod")
    cfg = foundry.load_config(str(cp))
    _iter(cfg, 1, "ACTION: PUSHED abc1234")
    _iter(cfg, 2, "ACTION: PUSHED abc1234")
    _iter(cfg, 3, "ACTION: REVERTED")
    _iter(cfg, 4, None)
    _write_events(cfg, [
        _begin(1, "2026-01-01T12:00:00+00:00"),
        _begin(2, "2026-01-15T12:00:00+00:00"),
        _begin(3, "2026-01-02T12:00:00+00:00"),
        _begin(4, "2026-01-16T12:00:00+00:00"),
    ])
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


def _rollup_lines(text):
    return [ln for ln in text.splitlines() if re.search(r"\d+ iterations: ", ln)]


def _terms_add_up(line):
    m = re.search(r"(\d+) iterations: (\d+) shipped, (\d+) reverted, "
                  r"(\d+) broken, (\d+) no-ship$", line)
    assert m, f"rollup line lacks the full 4-term shape ending in no-ship: {line!r}"
    total, shipped, reverted, _broken, no_ship = map(int, m.groups())
    return total == shipped + reverted + no_ship


def _company(tmp_path):
    cpA, cfgA = _three_product(tmp_path, "alpha")          # 3: 1/1/0/1
    cpB = _write_cfg(tmp_path, "beta")                       # 4: 1/0/1/3
    cfgB = foundry.load_config(str(cpB))
    _iter(cfgB, 1, "ACTION: PUSHED abc1234", postrelease="BROKEN")
    _iter(cfgB, 2, None)
    _iter(cfgB, 3, "prose but no sentinel")
    _iter(cfgB, 4, None)
    disp = pathlib.Path(tmp_path) / "foundry.config.json"
    disp.write_text(json.dumps({"work_items": [
        {"name": "alpha", "config": str(cpA), "enabled": True},
        {"name": "beta", "config": str(cpB), "enabled": True},
    ]}))
    return disp


# --------------------------------------------------------------------------
# Behavior 1 -- HistorySummary.no_ship + partition identity
# --------------------------------------------------------------------------
def test_b1_no_ship_counts_action_none():
    s = _hs(_spec_example())
    assert s.no_ship == 2
    assert isinstance(s.no_ship, int)
    assert s.shipped + s.reverted + s.no_ship == s.total == 5


@pytest.mark.parametrize("records", [
    (),
    (R(1, "PUSHED", None),),
    (R(1, "REVERTED", None), R(2, "REVERTED", "BROKEN")),
    (R(1, None, None), R(2, None, "HEALTHY"), R(3, None, "BROKEN")),
    tuple(R(i, ("PUSHED", "REVERTED", None)[i % 3],
            ("HEALTHY", "BROKEN", None)[i % 2]) for i in range(1, 30)),
])
def test_b1_partition_identity_holds(records):
    s = _hs(records)
    assert s.no_ship == sum(1 for r in records if r.action is None)
    assert s.shipped + s.reverted + s.no_ship == s.total == len(records)


def test_b1_none_action_broken_counts_in_both():
    s = _hs((R(1, None, "BROKEN"),))
    assert s.no_ship == 1
    assert s.broken == 1
    assert s.shipped == 0 and s.reverted == 0


def test_b1_no_ship_is_read_only():
    s = _hs(_spec_example())
    with pytest.raises(Exception):
        s.no_ship = 99
    assert s.no_ship == 2


# --------------------------------------------------------------------------
# Behavior 2 -- render() rollup line exact shape
# --------------------------------------------------------------------------
def test_b2_render_spec_example_line():
    r = _hs(_spec_example()).render()
    assert "5 iterations: 2 shipped, 1 reverted, 1 broken, 2 no-ship" in r.splitlines(), r


def test_b2_render_rollup_line_is_exact_and_adds_up():
    r = _hs((R(1, "PUSHED", None), R(2, None, "BROKEN"), R(3, None, None))).render()
    lines = _rollup_lines(r)
    assert lines == ["3 iterations: 1 shipped, 0 reverted, 1 broken, 2 no-ship"], r
    assert _terms_add_up(lines[0])


# --------------------------------------------------------------------------
# Behavior 3 -- zero records
# --------------------------------------------------------------------------
def test_b3_empty_summary_render_and_exit_code():
    s = _hs(())
    r = s.render()
    assert "no iterations yet" in r
    assert "0 iterations: 0 shipped, 0 reverted, 0 broken, 0 no-ship" in r.splitlines(), r
    assert s.exit_code == 2
    assert s.no_ship == 0


# --------------------------------------------------------------------------
# Behavior 4 -- CLI `history` default path
# --------------------------------------------------------------------------
def test_b4_cli_history_default_prints_no_ship_term(tmp_path):
    cp, _ = _three_product(tmp_path)
    rc, out, _ = _main("history", "--config", str(cp))
    assert rc == 0, out
    assert "3 iterations: 1 shipped, 1 reverted, 0 broken, 1 no-ship" in out, out
    lines = _rollup_lines(out)
    assert len(lines) == 1 and _terms_add_up(lines[0]), out


def test_b4_cli_history_counts_postrelease_broken(tmp_path):
    cp, cfg = _three_product(tmp_path)
    _iter(cfg, 4, "ACTION: PUSHED abc1234", postrelease="BROKEN")
    _iter(cfg, 5, "prose only, no action sentinel")
    rc, out, _ = _main("history", "--config", str(cp))
    assert rc == 0, out
    assert "5 iterations: 2 shipped, 1 reverted, 1 broken, 2 no-ship" in out, out


# --------------------------------------------------------------------------
# Behavior 5 -- CLI `history --since` path (windowed records only)
# --------------------------------------------------------------------------
def test_b5_since_rollup_counts_windowed_records_only(tmp_path):
    cp, _ = _since_product(tmp_path)
    rc, out, _ = _main("history", "--config", str(cp), "--since", "2026-01-10")
    assert rc == 0, out
    assert "2 iterations: 1 shipped, 0 reverted, 0 broken, 1 no-ship" in out, out
    lines = _rollup_lines(out)
    assert len(lines) == 1 and _terms_add_up(lines[0]), out
    # the unwindowed view still counts all four
    rc, full, _ = _main("history", "--config", str(cp))
    assert "4 iterations: 2 shipped, 1 reverted, 0 broken, 1 no-ship" in full, full


# --------------------------------------------------------------------------
# Behavior 6 -- CompanyHistory.no_ship + company/per-product rollups
# --------------------------------------------------------------------------
def test_b6_company_no_ship_is_sum_of_products():
    pA = _hs(_spec_example(), "alpha")                          # no_ship 2
    pB = _hs((R(1, None, "BROKEN"), R(2, "PUSHED", None)), "beta")  # no_ship 1
    cs = foundry.summarize_company_history(
        dispatch_path="/d/fc.json", products=(pA, pB), disabled=(), errors=())
    assert cs.no_ship == sum(p.no_ship for p in cs.products) == 3
    assert cs.shipped + cs.reverted + cs.no_ship == cs.total == 7


def test_b6_company_render_lines_end_in_no_ship():
    pA = _hs(_spec_example(), "alpha")
    pB = _hs((R(1, None, "BROKEN"), R(2, "PUSHED", None)), "beta")
    cs = foundry.summarize_company_history(
        dispatch_path="/d/fc.json", products=(pA, pB), disabled=(), errors=())
    lines = cs.render().splitlines()
    company = [ln for ln in lines if "products:" in ln]
    assert len(company) == 1, cs.render()
    assert company[0].endswith("7 iterations: 3 shipped, 1 reverted, 2 broken, 3 no-ship"), company
    a = [ln for ln in lines if ln.startswith("  - alpha:")]
    b = [ln for ln in lines if ln.startswith("  - beta:")]
    assert len(a) == 1 and a[0].endswith(", 2 no-ship"), lines
    assert len(b) == 1 and b[0].endswith(", 1 no-ship"), lines
    assert a[0].endswith("5 iterations: 2 shipped, 1 reverted, 1 broken, 2 no-ship")
    assert b[0].endswith("2 iterations: 1 shipped, 0 reverted, 1 broken, 1 no-ship")


def test_b6_company_history_cli_end_to_end(tmp_path):
    disp = _company(tmp_path)
    rc, out, _ = _capture(foundry.company_history_cli, str(disp))
    assert rc == 0, out
    lines = out.splitlines()
    company = [ln for ln in lines if "products:" in ln]
    assert company and company[0].endswith(
        "7 iterations: 2 shipped, 1 reverted, 1 broken, 4 no-ship"), out
    assert any(ln.startswith("  - alpha:") and
               ln.endswith("3 iterations: 1 shipped, 1 reverted, 0 broken, 1 no-ship")
               for ln in lines), out
    assert any(ln.startswith("  - beta:") and
               ln.endswith("4 iterations: 1 shipped, 0 reverted, 1 broken, 3 no-ship")
               for ln in lines), out
    verdicts = [ln for ln in lines if ln.startswith("verdict:")]
    assert verdicts == ["verdict: OK"], out
    for ln in _rollup_lines(out):
        assert _terms_add_up(ln), ln


def test_b6_company_exit_codes_and_verdicts_unchanged():
    ok = foundry.summarize_company_history(
        dispatch_path="/d", products=(_hs((R(1, None, None),)),), disabled=(), errors=())
    assert ok.exit_code == 0 and ok.verdict == "OK"
    err = foundry.summarize_company_history(
        dispatch_path="/d", products=(_hs((R(1, None, None),)),), disabled=(),
        errors=(("x", "boom"),))
    assert err.exit_code == 1 and err.verdict == "ERRORS"
    none = foundry.summarize_company_history(
        dispatch_path="/d", products=(), disabled=("only",), errors=())
    assert none.verdict == "no enabled products"
    assert none.no_ship == 0


# --------------------------------------------------------------------------
# Behavior 7 -- JSON unchanged (fixed key-set literals, no no_ship key)
# --------------------------------------------------------------------------
def test_b7_history_to_dict_exactly_seven_keys():
    d = _hs(_spec_example()).to_dict()
    assert set(d) == HISTORY_JSON_KEYS and len(d) == 7, sorted(d)
    assert "no_ship" not in d and "no_ship" not in json.dumps(d)
    # per-record labels (pre-existing) are unchanged
    assert [r["label"] for r in d["records"]][-2:] == ["no-ship", "no-ship"]
    assert (d["total"], d["shipped"], d["reverted"], d["broken"]) == (5, 2, 1, 1)


def test_b7_history_cli_json_key_sets(tmp_path):
    cp, _ = _since_product(tmp_path)
    for extra in ((), ("--since", "2026-01-10")):
        rc, out, _ = _main("history", "--config", str(cp), *extra, "--json")
        assert rc == 0, out
        doc = json.loads(out)
        assert set(doc) == HISTORY_JSON_KEYS, (extra, sorted(doc))
        assert all(set(r) == RECORD_JSON_KEYS for r in doc["records"]), doc
        assert "no_ship" not in out
    rc, out, _ = _main("history", "--config", str(cp), "--since", "2026-01-10", "--json")
    doc = json.loads(out)
    assert (doc["total"], doc["shipped"], doc["reverted"], doc["broken"]) == (2, 1, 0, 0)


def test_b7_company_history_json_key_set(tmp_path):
    disp = _company(tmp_path)
    rc, out, _ = _capture(foundry.company_history_cli, str(disp), as_json=True)
    assert rc == 0, out
    doc = json.loads(out)
    assert set(doc) == COMPANY_JSON_KEYS, sorted(doc)
    assert all(set(p) == HISTORY_JSON_KEYS for p in doc["products"]), doc["products"]
    assert "no_ship" not in out
    assert (doc["total"], doc["shipped"], doc["reverted"], doc["broken"]) == (7, 2, 1, 1)


# --------------------------------------------------------------------------
# Behavior 8 -- pre-existing 3-term substring still appears verbatim
# --------------------------------------------------------------------------
def test_b8_old_three_term_prefix_still_present(tmp_path):
    r = _hs(_spec_example()).render()
    assert "5 iterations: 2 shipped, 1 reverted, 1 broken" in r
    idx = r.index("5 iterations: 2 shipped, 1 reverted, 1 broken")
    assert r[idx:].startswith("5 iterations: 2 shipped, 1 reverted, 1 broken, 2 no-ship")
    cp, _ = _three_product(tmp_path)
    _, out, _ = _main("history", "--config", str(cp))
    assert "3 iterations: 1 shipped, 1 reverted, 0 broken" in out
    cs = foundry.summarize_company_history(
        dispatch_path="/d", products=(_hs(_spec_example()),), disabled=(), errors=())
    assert "5 iterations: 2 shipped, 1 reverted, 1 broken" in cs.render()
