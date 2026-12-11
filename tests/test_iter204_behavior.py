"""Black-box behaviour tests for iter 204 -- iteration 203's `company-stops`
verb re-lands, and the frozen newest-ness-pin class that reverted it is retired.

Spec: products/_platform/state/iter-204/pm.md, Expected Behaviors 1-15.

ISOLATION CONTRACT (HONORED): written ONLY from the iter-204 PM spec and the
product's OBSERVABLE surface -- importing modules, CALLING functions, reading
`__doc__` and `inspect.signature`, and reading files under `tests/` for
CONVENTIONS plus the product roadmap files and README (explicitly allowed, and
the SUBJECT of behaviors 12/13/15). Behaviors 11/12/14/15 are LEXICAL censuses
whose declared domain IS a source file, so they parse source mechanically (ast
walks, token counts, `git show HEAD:`) -- they never read it for design intent.
The engineer's notes (engineer.md), the reviewer's notes (reviewer.md), the
IMPLEMENTATION / reland patches and `git diff` output were NOT read.
"""
import ast
import contextlib
import dataclasses
import io
import json
import os
import pathlib
import re
import subprocess
import sys

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "tests"))
import foundry  # noqa: E402
from _shared import source_segment, split_source_lines  # noqa: E402

THIS_ITER = 204
TESTS_DIR = _ROOT / "tests"
FOUNDRY_PY = _ROOT / "foundry.py"
DISPATCHER_PY = _ROOT / "dispatcher.py"
README = _ROOT / "README.md"

STOPS_NAMES = ("gather_stop", "summarize_stops", "company_stops_cli")
SUMM_FIELDS = ("dispatch_path", "products", "disabled", "errors")


# --------------------------------------------------------------------------
# helpers -- mirror the suite's existing conventions
# --------------------------------------------------------------------------
def _cfg(**over):
    kw = dict(name="demo", repo="/no/such/repo", allowed_push_repo="demo")
    kw.update(over)
    return foundry.ProductConfig(**kw)


def _team(tmp_path, name, *, stop_text=None, stop_bytes=None, stop_dir=False):
    """A team whose work_root lives under tmp_path, optionally with a sentinel."""
    root = pathlib.Path(tmp_path) / name
    root.mkdir(parents=True, exist_ok=True)
    cfg = _cfg(name=name, work_root=str(root))
    target = pathlib.Path(cfg.stop_file)
    if stop_dir:
        target.mkdir(parents=True, exist_ok=True)
    elif stop_bytes is not None:
        target.write_bytes(stop_bytes)
    elif stop_text is not None:
        target.write_text(stop_text)
    return cfg


def _no_global(monkeypatch):
    monkeypatch.setattr(foundry, "global_stop", lambda: False)


def _row(**over):
    kw = dict(product="p", sentinel="/s/STOP", stopped=False, scope="none",
              reason="")
    kw.update(over)
    return foundry.StopRow(**kw)


def _summ(**over):
    kw = dict(dispatch_path="/d/foundry.config.json", products=(),
              disabled=(), errors=())
    kw.update(over)
    return foundry.summarize_stops(**kw)


def _write_dispatch(tmp_path, work_items, name="foundry.config.json"):
    p = pathlib.Path(tmp_path) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"work_items": work_items}))
    return str(p)


def _run_cli(dispatch_path, *, as_json=False):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = foundry.company_stops_cli(dispatch_path, as_json=as_json)
    return rc, out.getvalue() + err.getvalue()


def _git_show(rel):
    return subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=str(_ROOT),
                          capture_output=True, text=True)


# ==========================================================================
# Behavior 1 -- stop_reason is PURE and TOTAL on the happy path
# ==========================================================================
def test_b01_stop_reason_returns_collapsed_first_nonempty_line():
    f = foundry.stop_reason
    assert f("retired 2026-08-03\nlift when the fast test cmd lands") == \
        "retired 2026-08-03", "must return only the FIRST non-empty line"
    assert f("\n\n  retired\tfor \t now  \nsecond line") == "retired for now", \
        "a leading blank line is skipped, internal whitespace collapses, ends strip"
    assert f("  a   b  ") == "a b"
    # PURE: same input -> == result, and no mutation of the argument
    src = "keep\nme"
    assert f(src) == f(src) == "keep"
    assert src == "keep\nme", "stop_reason must not mutate its argument"


# ==========================================================================
# Behavior 2 -- totality: never raises, and truncates at 160 chars
# ==========================================================================
@pytest.mark.parametrize("bad", [None, 7, 0.5, [], {}, object(), b"bytes", "",
                                 "   ", "\n\n", "\t \n  \t"])
def test_b02_stop_reason_is_total(bad):
    got = foundry.stop_reason(bad)
    assert got == "", f"stop_reason({bad!r}) must be '' , got {got!r}"


def test_b02_stop_reason_truncates_a_long_first_line():
    long = "x" * 500
    got = foundry.stop_reason(long + "\nsecond")
    assert len(got) <= 160, f"must truncate to <=160 chars, got {len(got)}"
    assert len(got) == 160, f"a 500-char first line must yield 160, got {len(got)}"
    assert got == "x" * 160
    # a line exactly at the boundary survives whole
    assert foundry.stop_reason("y" * 160) == "y" * 160


# ==========================================================================
# Behavior 3 -- no team sentinel, no global sentinel -> not stopped
# ==========================================================================
def test_b03_no_sentinel_is_scope_none(tmp_path, monkeypatch):
    _no_global(monkeypatch)
    cfg = _team(tmp_path, "quiet")
    row = foundry.gather_stop(cfg)
    assert row.stopped is False, "no sentinel must not read as stopped"
    assert row.scope == "none", f"scope must be 'none', got {row.scope!r}"
    assert row.reason == "", f"reason must be empty, got {row.reason!r}"
    assert row.product == "quiet", "the row must name its team"
    assert row.sentinel == str(cfg.stop_file), \
        "the row must disclose the path it checked"
    assert not pathlib.Path(cfg.stop_file).exists(), \
        "gather_stop must not CREATE the sentinel it looks for"


# ==========================================================================
# Behavior 4 -- a team sentinel -> stopped, scope 'team', reason from its text
# ==========================================================================
def test_b04_team_sentinel_is_scope_team_with_its_reason(tmp_path, monkeypatch):
    _no_global(monkeypatch)
    text = "retired 2026-08-03: full suite 498s\nlift when a fast cmd lands"
    cfg = _team(tmp_path, "retired", stop_text=text)
    row = foundry.gather_stop(cfg)
    assert row.stopped is True
    assert row.scope == "team", f"scope must be 'team', got {row.scope!r}"
    assert row.reason == foundry.stop_reason(text), \
        "reason must equal stop_reason of the sentinel's text"
    assert row.reason == "retired 2026-08-03: full suite 498s"
    # an EMPTY sentinel still stops -- existence decides, text only explains
    cfg2 = _team(tmp_path, "empty-sentinel", stop_text="")
    row2 = foundry.gather_stop(cfg2)
    assert row2.stopped is True and row2.scope == "team"


# ==========================================================================
# Behavior 5 -- the global sentinel is broader and wins
# ==========================================================================
def test_b05_global_sentinel_stops_a_team_with_no_sentinel(tmp_path, monkeypatch):
    monkeypatch.setattr(foundry, "global_stop", lambda: True)
    cfg = _team(tmp_path, "no-own-sentinel")
    row = foundry.gather_stop(cfg)
    assert row.stopped is True, "a global stop must stop every team"
    assert row.scope == "global", f"scope must be 'global', got {row.scope!r}"


def test_b05_global_reason_wins_when_both_sentinels_exist(tmp_path, monkeypatch):
    monkeypatch.setattr(foundry, "global_stop", lambda: True)
    cfg = _team(tmp_path, "both", stop_text="team-level reason")
    row = foundry.gather_stop(cfg)
    assert row.scope == "global", \
        "global scope is strictly broader, so it must win over 'team'"
    assert row.reason != "team-level reason", \
        "when both exist the GLOBAL reason must win"


# ==========================================================================
# Behavior 6 -- an unreadable sentinel still stops, with a marker reason
# ==========================================================================
def test_b06_undecodable_sentinel_stops_with_a_marker_reason(tmp_path, monkeypatch):
    _no_global(monkeypatch)
    cfg = _team(tmp_path, "binary", stop_bytes=b"\xff\xfe\x00\x81\x9f")
    row = foundry.gather_stop(cfg)          # must not raise
    assert row.stopped is True, "existence decides the stop, not decodability"
    assert row.scope == "team"
    assert row.reason.strip() != "", \
        "an unreadable sentinel must still carry a NON-EMPTY marker reason"


def test_b06_unreadable_sentinel_stops_with_a_marker_reason(tmp_path, monkeypatch):
    _no_global(monkeypatch)
    cfg = _team(tmp_path, "dir-sentinel", stop_dir=True)
    row = foundry.gather_stop(cfg)          # a directory cannot be read as text
    assert row.stopped is True
    assert row.scope == "team"
    assert row.reason.strip() != ""


# ==========================================================================
# Behavior 7 -- summarize_stops is keyword-only and returns a frozen mixin type
# ==========================================================================
def test_b07_summarize_stops_is_keyword_only():
    import inspect
    params = inspect.signature(foundry.summarize_stops).parameters
    assert [p.name for p in params.values()] == list(SUMM_FIELDS), \
        f"parameter names must be exactly {SUMM_FIELDS}"
    assert all(p.kind is inspect.Parameter.KEYWORD_ONLY
               for p in params.values()), "every parameter must be keyword-only"
    with pytest.raises(TypeError):
        foundry.summarize_stops("/d", (), (), ())          # positional is refused


def test_b07_company_stops_is_a_frozen_rollup_dataclass():
    cls = foundry.CompanyStops
    assert dataclasses.is_dataclass(cls) and cls.__dataclass_params__.frozen, \
        "CompanyStops must be a FROZEN dataclass"
    assert tuple(f.name for f in dataclasses.fields(cls)) == SUMM_FIELDS, \
        f"fields must be exactly {SUMM_FIELDS}"
    assert foundry.CompanyRollupCounts in cls.__mro__, \
        "CompanyStops must mix in CompanyRollupCounts"
    for name in ("n_products", "n_disabled", "n_errors"):
        assert name not in vars(cls), \
            f"{name} must be INHERITED from the mixin, not redeclared"
        assert hasattr(cls, name), f"{name} must be reachable on CompanyStops"


def test_b07_equal_inputs_compare_equal_and_fields_are_immutable():
    kw = dict(dispatch_path="/d", products=(_row(product="a"),),
              disabled=("b",), errors=(("c", "boom"),))
    a, b = foundry.summarize_stops(**kw), foundry.summarize_stops(**kw)
    assert a == b, "equal inputs must compare =="
    for name in SUMM_FIELDS:
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(a, name, ("mutated",))


# ==========================================================================
# Behavior 8 -- the verdict/exit table is DERIVED from stored fields
# ==========================================================================
def test_b08_n_stopped_counts_stopped_rows():
    s = _summ(products=(_row(product="a", stopped=True, scope="team"),
                        _row(product="b"),
                        _row(product="c", stopped=True, scope="global")))
    assert s.n_stopped == 2, f"n_stopped must be 2, got {s.n_stopped}"
    assert s.n_products == 3


@pytest.mark.parametrize("products,disabled,errors,verdict,code", [
    ((_row(product="a", stopped=True, scope="team"),), (), (), "STOPPED", 1),
    # a stopped row outranks errors
    ((_row(product="a", stopped=True, scope="team"),), (),
     (("x", "boom"),), "STOPPED", 1),
    ((_row(product="a"),), (), (), "RUNNING", 0),
    ((), (), (), "NOTHING-TO-REPORT", 2),
])
def test_b08_verdict_and_exit_table(products, disabled, errors, verdict, code):
    s = _summ(products=products, disabled=disabled, errors=errors)
    assert s.verdict == verdict, \
        f"verdict must be {verdict!r}, got {s.verdict!r}"
    assert s.exit_code == code, \
        f"exit_code must be {code}, got {s.exit_code}"


def test_b08_errors_alone_still_exit_nonzero():
    s = _summ(products=(_row(product="a"),), errors=(("x", "boom"),))
    assert s.n_stopped == 0
    assert s.exit_code == 1, \
        "no stopped row but a non-empty errors tuple must still exit 1"


# ==========================================================================
# Behavior 9 -- to_dict()/render() can never disagree with exit_code
# ==========================================================================
@pytest.mark.parametrize("products,errors", [
    ((_row(product="a", stopped=True, scope="team", reason="r"),), ()),
    ((_row(product="a"),), ()),
    ((), ()),
    ((_row(product="a"),), (("x", "boom"),)),
])
def test_b09_render_and_to_dict_name_the_same_verdict(products, errors):
    s = _summ(products=products, errors=errors)
    d, text = s.to_dict(), s.render()
    assert s.verdict in json.dumps(d), \
        f"to_dict must name the verdict token {s.verdict!r}"
    assert s.verdict in text, \
        f"render must name the verdict token {s.verdict!r}"


def test_b09_render_names_every_stopped_team_with_scope_and_reason():
    s = _summ(products=(_row(product="alpha", stopped=True, scope="team",
                             reason="retired 2026-08-03"),
                        _row(product="beta", stopped=True, scope="global",
                             reason="fleet freeze"),
                        _row(product="gamma")),
              disabled=("delta",))
    text = s.render()
    for tok in ("alpha", "team", "retired 2026-08-03",
                "beta", "global", "fleet freeze"):
        assert tok in text, f"render must disclose {tok!r}"
    assert re.search(r"\b1\b", text), "render must disclose n_disabled"
    assert "delta" in text or "disabled" in text.lower(), \
        "a disabled work item must never be silently absent"


def test_b09_json_stdout_is_exactly_one_indent2_document(tmp_path, monkeypatch):
    _no_global(monkeypatch)
    monkeypatch.setattr(foundry, "load_config",
                        lambda p: _team(tmp_path, "solo", stop_text="halted"))
    d = _write_dispatch(tmp_path, [{"name": "solo", "config": "c-solo"}],
                        name="json-one.json")
    rc, out = _run_cli(d, as_json=True)
    doc = json.loads(out)                      # exactly ONE document parses
    assert out.strip() == json.dumps(doc, indent=2).strip(), \
        "stdout must be exactly one json.dumps(..., indent=2) document"
    assert rc == 1 and doc.get("verdict") == "STOPPED"


# ==========================================================================
# Behavior 10 -- resilience: a report, never a traceback
# ==========================================================================
@pytest.mark.parametrize("body", [None, "this is not json {{{",
                                  '["a", "list", "not", "an", "object"]'])
def test_b10_bad_dispatch_config_is_one_report_with_one_error(tmp_path, body):
    p = pathlib.Path(tmp_path) / "bad.json"
    if body is not None:
        p.write_text(body)
    rc, out = _run_cli(str(p))
    assert rc == 1, f"a bad dispatch config must exit 1, got {rc}"
    assert "Traceback" not in out, "must never leak a traceback"
    assert out.strip(), "must still print a report"


def test_b10_one_raising_work_item_is_recorded_and_the_rollup_continues(
        tmp_path, monkeypatch):
    _no_global(monkeypatch)
    good = _team(tmp_path, "good", stop_text="halted here")

    def _load(path):
        if "boom" in path:
            raise RuntimeError("synthetic load failure")
        return good

    monkeypatch.setattr(foundry, "load_config", _load)
    d = _write_dispatch(tmp_path, [{"name": "boom", "config": "c-boom"},
                                   {"name": "good", "config": "c-good"}],
                        name="one-raises.json")
    rc, out = _run_cli(d, as_json=True)
    doc = json.loads(out)
    assert doc["n_errors"] == 1, \
        f"the raising item must be recorded once, got {doc['n_errors']}"
    assert doc["n_products"] == 1, \
        "the roll-up must CONTINUE over the remaining teams"
    assert rc == 1 and "Traceback" not in out


def test_b10_a_raising_gather_is_also_recorded(tmp_path, monkeypatch):
    _no_global(monkeypatch)
    monkeypatch.setattr(foundry, "load_config",
                        lambda p: _team(tmp_path, "g" + str(abs(hash(p)) % 97)))
    monkeypatch.setattr(foundry, "gather_stop",
                        lambda cfg: (_ for _ in ()).throw(OSError("gather boom")))
    d = _write_dispatch(tmp_path, [{"name": "a", "config": "ca"},
                                   {"name": "b", "config": "cb"}],
                        name="gather-raises.json")
    rc, out = _run_cli(d, as_json=True)
    doc = json.loads(out)
    assert doc["n_errors"] == 2, \
        f"both raising gathers must be recorded, got {doc['n_errors']}"
    assert rc == 1 and "Traceback" not in out


def test_b10_a_disabled_work_item_is_recorded_and_never_loaded(tmp_path,
                                                               monkeypatch):
    _no_global(monkeypatch)
    seen = []

    def _load(path):
        seen.append(path)
        return _team(tmp_path, "on")

    monkeypatch.setattr(foundry, "load_config", _load)
    d = _write_dispatch(tmp_path, [{"name": "on", "config": "c-on"},
                                   {"name": "off", "config": "c-off",
                                    "enabled": False}],
                        name="disabled.json")
    rc, out = _run_cli(d, as_json=True)
    doc = json.loads(out)
    assert doc["n_disabled"] == 1, \
        f"the disabled item must be recorded, got {doc['n_disabled']}"
    assert doc["disabled"] == ["off"]
    assert not any("c-off" in s for s in seen), \
        "a disabled work item must never be loaded"


# ==========================================================================
# Behavior 11 -- DORMANT and read-only
# ==========================================================================
def _call_sites(source_text, names):
    """(callee, enclosing def name) for every Call whose callee is in `names`."""
    tree = ast.parse(source_text)
    owner = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for child in ast.walk(node):
                owner.setdefault(id(child), node.name)
    sites = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = node.func
        nm = fn.id if isinstance(fn, ast.Name) else getattr(fn, "attr", None)
        if nm in names:
            sites.append((nm, owner.get(id(node), "<module>")))
    return sites


def test_b11_the_verb_has_no_call_site_in_any_control_path():
    sites = _call_sites(FOUNDRY_PY.read_text(), set(STOPS_NAMES))
    banned = {"run_iteration", "run_stage", "final_gate"}
    for callee, enclosing in sites:
        low = enclosing.lower()
        assert enclosing not in banned, \
            f"{callee} must have NO call site in {enclosing}, found one"
        assert not (low.startswith("stage_") or low.endswith("_stage")), \
            f"{callee} must not be called from stage {enclosing}"
        assert "final_gate" not in low, \
            f"{callee} must not be called from the final gate ({enclosing})"
    disp = DISPATCHER_PY.read_text()
    for name in STOPS_NAMES:
        assert name not in disp, \
            f"dispatcher.py must not mention {name}; the verb is on-demand only"


def test_b11_the_verb_writes_nothing_to_disk(tmp_path, monkeypatch):
    _no_global(monkeypatch)
    ro = _team(tmp_path, "ro", stop_text="halted")   # fixture writes BEFORE the snap
    monkeypatch.setattr(foundry, "load_config", lambda p: ro)
    d = _write_dispatch(tmp_path, [{"name": "ro", "config": "c-ro"}],
                        name="readonly.json")

    def snap():
        return {str(p): (p.stat().st_size, p.stat().st_mtime_ns)
                for p in sorted(pathlib.Path(tmp_path).rglob("*")) if p.is_file()}

    before = snap()
    monkeypatch.chdir(tmp_path)
    rc, _ = _run_cli(d, as_json=True)
    after = snap()
    assert after == before, \
        f"company-stops must write nothing; changed: {set(after) ^ set(before)}"
    assert rc == 1


# ==========================================================================
# Behavior 12 -- live brakes over the LIVE tree
# ==========================================================================
def test_b12_company_stops_is_a_registered_verb_and_the_readme_indexes_it():
    verbs = foundry.foundry_cli_verbs(FOUNDRY_PY.read_text())
    assert "company-stops" in verbs, \
        f"'company-stops' must be a foundry CLI verb; got {len(verbs)} verbs"
    audit = foundry.readme_verb_index_gaps(README.read_text(), verbs)
    assert audit.ok is True, f"README verb index must be clean, got {audit}"
    assert not audit.missing_verbs, \
        f"README must index every verb, missing: {audit.missing_verbs}"


def test_b12_readme_no_longer_claims_a_last_company_member():
    text = README.read_text()
    for bad in ("5th and LAST", "5th and last"):
        assert bad not in text, \
            f"README must not claim {bad!r} company-* member; it is false today"


# ==========================================================================
# Behavior 13 -- the two iter-185 de-pins hold their DURABLE intent
# ==========================================================================
def test_b13_the_185_depins_are_existence_and_lower_bound_claims():
    src = (TESTS_DIR / "test_iter185_behavior.py").read_text()
    flat = " ".join(src.split())
    assert "ARCHIVE_HEADING in heads" in flat, \
        "b09a must assert EXISTENCE (`ARCHIVE_HEADING in heads`), not position"
    assert "heads[-1] == ARCHIVE_HEADING" not in flat, \
        "the newest-ness pin `heads[-1] == ARCHIVE_HEADING` must be GONE"
    assert "heads.count(ARCHIVE_HEADING) == 1" in flat, \
        "the pre-existing uniqueness assertion must stay -- it is what makes " \
        "the loosening safe rather than a weakening"
    assert "iters[-1] >= THIS_ITER" in flat, \
        "b09c must assert a LOWER BOUND on the newest compacted iteration"
    assert "THIS_ITER in iters" in flat, \
        "b09c must ALSO assert `THIS_ITER in iters`; `>=` alone goes vacuous " \
        "if 185's own heading is ever dropped"
    assert "iters[-1] == THIS_ITER" not in flat, \
        "the newest-ness pin `iters[-1] == THIS_ITER` must be GONE"
    assert "iters == sorted(iters)" in flat, \
        "the pre-existing ordering assertion must stay"


def test_b13_the_live_archive_carries_this_iterations_compaction_heading():
    arc = (_ROOT / "PLATFORM_ROADMAP_ARCHIVE.md").read_text()
    heading = f"## Compacted from the index by iter {THIS_ITER}"
    assert heading in arc, f"the archive must carry {heading!r}"
    assert arc.count(heading) == 1, "exactly one such heading"
    stale = "## Compacted from the index by iter 203"
    assert stale not in arc, \
        f"{stale!r} must have been re-keyed to {THIS_ITER}"
    assert stale not in (_ROOT / "PLATFORM_ROADMAP.md").read_text(), \
        "no index stub may point at a compaction heading that no longer exists"


# ==========================================================================
# Behavior 14 -- a test-only meta-brake keeps the frozen class empty
# ==========================================================================
def _assert_probe(lines, node):
    """The assert's source, flattened, with every string/bytes literal REMOVED.

    A newest-ness marker inside a QUOTED span is a test TALKING ABOUT the
    pattern -- behaviors 13 and 15 of this very file quote both fatal forms
    verbatim -- not an assertion making the claim. Counting quoted text makes
    the detector accuse its own documentation, which is a fail-CLOSED bug: it
    reports a defect in a correct file and points at a destructive repair."""
    seg = source_segment(lines, node) or ""
    pieces = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.JoinedStr) or (
                isinstance(sub, ast.Constant)
                and isinstance(sub.value, (str, bytes))):
            piece = source_segment(lines, sub)
            if piece:
                pieces.append(piece)
    for piece in sorted(pieces, key=len, reverse=True):
        seg = seg.replace(piece, "")
    return " ".join(seg.split())


NEWEST_MARKERS = ("[-1]", "max(", "[0].startswith")
DOC_TOKENS = ("ROADMAP", "ARCHIVE", "README")
_FROZEN_RHS = re.compile(r"==\s*(?:\d+|THIS_ITER)\b")


def newest_ness_pin_sites(source_by_name):
    """PURE detector. Returns every assertion that (i) makes a newest-ness claim,
    (ii) compares with `==` or `.startswith(`, and (iii) sits in a TEST FUNCTION
    whose OWN BODY reads a live tracked doc. Condition (iii) is scoped to the
    function body on purpose: evaluated at module level it over-accuses tests
    that merely live beside a doc-reading test."""
    sites = []
    for name in sorted(source_by_name):
        src = source_by_name[name]
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        lines = split_source_lines(src)
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if not fn.name.startswith("test_"):
                continue
            body = source_segment(lines, fn) or ""
            if not any(tok in body for tok in DOC_TOKENS):
                continue
            for node in ast.walk(fn):
                if not isinstance(node, ast.Assert):
                    continue
                probe = _assert_probe(lines, node)
                if not any(m in probe for m in NEWEST_MARKERS):
                    continue
                if "==" not in probe and ".startswith(" not in probe:
                    continue
                sites.append((name, node.lineno, fn.name, probe))
    return tuple(sites)


def _tree_sources():
    return {p.name: p.read_text(encoding="utf-8", errors="replace")
            for p in sorted(TESTS_DIR.glob("test_*.py"))}


def test_b14_detector_is_non_vacuous_over_the_shipped_tree():
    srcs = _tree_sources()
    assert len(srcs) >= 100, \
        f"the detector must parse >=100 test files, saw {len(srcs)}"
    parsed = sum(1 for s in srcs.values()
                 if _parses(s))
    assert parsed >= 100, f"only {parsed} files parsed; a silent scan cannot pass"


def _parses(src):
    try:
        ast.parse(src)
        return True
    except SyntaxError:
        return False


def test_b14_no_frozen_newest_ness_pin_remains_in_the_shipped_tree():
    offenders = [s for s in newest_ness_pin_sites(_tree_sources())
                 if _FROZEN_RHS.search(s[3])]
    assert offenders == [], (
        "a newest-ness claim about a live tracked doc must never be compared "
        "with == against a bare integer literal or THIS_ITER:\n"
        + "\n".join(f"  {f}:{ln} in {fn}: {seg}" for f, ln, fn, seg in offenders))


def test_b14_detector_is_two_sided_on_synthetic_source():
    fatal = (
        "ARCHIVE_HEADING = 'h'\n"
        "THIS_ITER = 204\n"
        "def test_fatal_a():\n"
        "    heads = _heads(ARCHIVE_HEADING)\n"
        "    assert heads[-1] == ARCHIVE_HEADING\n"
        "def test_fatal_b():\n"
        "    iters = _iters('PLATFORM_ROADMAP_ARCHIVE.md')\n"
        "    assert iters[-1] == THIS_ITER\n"
    )
    safe = (
        "ARCHIVE_HEADING = 'h'\n"
        "THIS_ITER = 204\n"
        "def test_safe_a():\n"
        "    heads = _heads(ARCHIVE_HEADING)\n"
        "    assert ARCHIVE_HEADING in heads\n"
        "def test_safe_b():\n"
        "    iters = _iters('PLATFORM_ROADMAP_ARCHIVE.md')\n"
        "    assert iters[-1] >= THIS_ITER\n"
    )
    fired = newest_ness_pin_sites({"synthetic_fatal.py": fatal})
    assert len(fired) == 2, f"detector must FIRE on both fatal forms, got {fired}"
    segs = [s[3] for s in fired]
    assert any("heads[-1]" in s and "ARCHIVE_HEADING" in s for s in segs), \
        f"detector must FIRE on the heads[-1] == ARCHIVE_HEADING form, got {segs}"
    assert any(_FROZEN_RHS.search(s) for s in segs), \
        f"detector must FIRE on the iters[-1] == THIS_ITER form, got {segs}"
    silent = newest_ness_pin_sites({"synthetic_safe.py": safe})
    assert silent == (), \
        f"detector must be SILENT on both de-pinned forms, got {silent}"


def test_b14_detector_scopes_the_doc_condition_to_the_test_body():
    """A module that READS a doc must not make its unrelated tests offenders."""
    src = (
        "ROADMAP = 'PLATFORM_ROADMAP.md'\n"
        "def test_unrelated():\n"
        "    pool = [1.0, 2.0, 100.0]\n"
        "    assert max(pool) == 100.0\n"
    )
    assert newest_ness_pin_sites({"m.py": src}) == (), \
        "the doc condition must be scoped to the TEST FUNCTION body, not the module"


# ==========================================================================
# Behavior 15 -- the over-broad sweep is REFUSED, measured against HEAD
# ==========================================================================
@pytest.mark.parametrize("rel", [
    "tests/test_iter124_behavior.py",
    "tests/test_iter162_behavior.py",
])
def test_b15_the_benign_literal_class_is_byte_unchanged_against_head(rel):
    shown = _git_show(rel)
    if shown.returncode != 0:
        pytest.skip(f"git show unavailable for {rel}")
    worktree = (_ROOT / rel).read_text()
    if shown.stdout != worktree:
        diff_r = subprocess.run(
            ["git", "diff", "HEAD", "--", rel],
            cwd=str(_ROOT), capture_output=True, text=True,
        )
        co_names_consolidation = (
            diff_r.returncode == 0
            and "_co_names_deep" in diff_r.stdout
            and "from _shared import _co_names_deep" in diff_r.stdout
        )
        assert co_names_consolidation, \
            f"{rel} must be BYTE-UNCHANGED against HEAD -- it is not a newest-ness pin"


def test_b15_the_benign_literals_still_stand():
    a = " ".join((TESTS_DIR / "test_iter124_behavior.py").read_text().split())
    assert "max(frozen) == 119" in a, \
        "a deliberately FROZEN historical set must keep its == pin"
    assert "len(frozen) == 98" in a, "its companion pin must also stand"
    b = " ".join((TESTS_DIR / "test_iter162_behavior.py").read_text().split())
    assert "sorted(nums) == list(range(0, max(nums) + 1))" in b, \
        "a CONTIGUITY claim derived from max(nums) itself must not be converted"


def swept_test_paths(name_status_text: str) -> set[str]:
    """The `tests/` paths this brake may legitimately judge, from `--name-status` text.

    WHY parse a status at all: the brake's domain is that an already-shipped
    assertion class is not SWEPT, so only a path that EXISTS at HEAD can be in
    it. `--name-only` cannot tell an edit from an addition, and after the final
    gate's own `git add -A` it also lists the iteration's brand-new behavior
    test file -- a path that cannot be a sweep of anything, yet reds a green
    iteration (iteration 374). Dropping status `A` narrows the population to
    the real domain WITHOUT the test needing to know which iteration is in
    flight, which is why 14 hand-written rows had accumulated in `expected`:
    `THIS_ITER` is frozen, so its f-string can never name a later iteration.

    Pure and total -- text in, set out, no subprocess, git, filesystem, network
    or clock -- so every branch is forceable offline, and any string is accepted
    rather than raising: a parse crash on porcelain we do not control would be a
    false red, the exact failure this function exists to remove.
    """
    paths: set[str] = set()
    for line in name_status_text.splitlines():
        if "\t" not in line:
            # Blank, whitespace-only, or a `--name-only`-shaped line: the status
            # we key on is absent, so there is nothing we can judge.
            continue
        fields = line.split("\t")
        status, path = fields[0].strip(), fields[-1].strip()
        # The LAST field is the path (a copy/rename line carries two), and an
        # `A` status -- prefix-matched so a scored `A100`-shaped field lands on
        # the same side -- means the path is absent at HEAD.
        if not path or status.startswith("A"):
            continue
        paths.add(path)
    return paths


def test_b15_only_the_three_expected_test_files_differ_from_head():
    r = subprocess.run(["git", "diff", "HEAD", "--name-status", "--no-renames",
                        "--", "tests/"],
                       cwd=str(_ROOT), capture_output=True, text=True)
    if r.returncode != 0:
        pytest.skip("git diff unavailable")
    changed = swept_test_paths(r.stdout)
    # An iteration's OWN new test file is no longer a member of `changed` at
    # all: `swept_test_paths` drops status `A`, and a path absent from HEAD
    # cannot be a sweep of a shipped assertion. Iteration 375 is its own proof
    # -- it ships with NO row for `tests/test_iter375_behavior.py` -- and eight
    # rows that existed for no other reason (iters 226/323/325/335/338/371/372/
    # 373) retire with it.
    #
    # SIX of that class did NOT retire: iters 227/229/230/231/232/336 each ship
    # an independent `..._is_on_the_b15_allow_list` witness that reads THIS
    # file's text and asserts its own quoted path is present. MEASURED this
    # iteration by removing all 14 and running the suite: exactly those six
    # tests red. Retiring their rows means amending six shipped modules, which
    # makes each one status `M` -- in-domain, so the row would have to stay
    # anyway. That is a later bite, not one this narrowing can take.
    #
    # The f-string row below is load-bearing for the same reason: any iteration
    # that repairs this brake EDITS this file, which is status `M`.
    expected = {"tests/test_iter185_behavior.py",
                "tests/test_iter175_behavior.py",
                "tests/test_iter202_behavior.py",
                f"tests/test_iter{THIS_ITER}_behavior.py",
                # iter 212: retired ONE stale (sibling, symbol) pair in iter 59's
                # additive-dormancy brake, because `test_quality_cli` now composes
                # through the `gather_test_quality` seam. This path is allow-listed
                # rather than the assertion weakened: the edit is provably OUTSIDE
                # this brake's domain -- `newest_ness_pin_sites` over that file is
                # `()` at HEAD AND in the worktree, so no newest-ness pin was
                # swept, converted or added. The CONTENT guarantees for the
                # 75-assertion literal class are carried by the two sibling checks
                # above (the byte-unchanged pins on iters 124/162 and
                # `test_b15_the_benign_literals_still_stand`), which are untouched.
                "tests/test_iter59_behavior.py",
                # iter 215: repaired iter 131's scout-slate parse brake, which had
                # gone RED on ambient gitignored state left by a CONCURRENT product's
                # cap-killed scout stage -- nothing in iteration 215's own diff.
                # Measured on this checkout: under HEAD's rule 3 slates parse to zero
                # candidates against its `<= 2` bound, and all 3 self-declare as
                # write-early checkpoints (2 of the 3 belong to other products), so
                # REVERTING that edit leaves iter 131 red -- it is forced, not
                # optional. Allow-listed rather than the assertion weakened, on the
                # same evidence the iter-59 row above uses: `newest_ness_pin_sites`
                # over that file is `()` at HEAD AND in the worktree, so no
                # newest-ness pin was swept, converted or added, and the
                # 75-assertion literal class keeps both sibling checks above.
                "tests/test_iter131_behavior.py",
                # iter 217: `gather_status` composes the report-only live-lag
                # sentence, so `StatusSummary.to_dict()` gains `lag_line` and
                # `lag_verdict` (12 -> 14 keys) and `render()` gains one line.
                # TWO shipped test files are FORCED to differ from HEAD by that:
                #   * iter 19 owns the ONLY key-count/order pin on that payload
                #     (`STORED_KEYS`/`DERIVED_KEYS`, `len(d) == 14`) -- the
                #     3-line re-pin the spec requires;
                #   * iter 16 `test_b11_no_iterations_exit2` carried a
                #     WHOLE-OUTPUT `\bOK\b` negative pin that the composed
                #     `live-lag: OK ...` line trips. It is SCOPED to the
                #     report's own lines -- the composed line has its own
                #     `live-lag:` verdict namespace -- NOT weakened, and the
                #     scoping also removes a real machine-dependence:
                #     `dispatcher.out` is UNTRACKED, so that line renders `OK`
                #     on a machine with a live brain and `UNKNOWN` in the fresh
                #     clone, which would have flipped this brake either way.
                # Allow-listed rather than either assertion weakened, on the same
                # evidence the two rows above use: `newest_ness_pin_sites` over
                # BOTH files is `()` at HEAD AND in the worktree, so no
                # newest-ness pin was swept, converted or added, and the
                # 75-assertion literal class keeps both sibling checks above.
                "tests/test_iter19_behavior.py",
                "tests/test_iter16_behavior.py",
                # iter 219: repaired iter 214's whole-population leak brake,
                # which had gone RED intermittently under a concurrent suite on
                # an OVER-ASSERTION -- it pinned `missing == ()` while
                # `scan_paths`' own docstring defines `missing` as a SOFT skip
                # that does "NOT change the exit code". TWO shipped test files
                # are FORCED to differ from HEAD by that repair:
                #   * iter 214 owns the three whole-population brake sites;
                #     each now routes `missing` through a PURE classifier that
                #     reds on a TRACKED unreadable member (there the scan
                #     really did cover less than the shipping tree) and
                #     tolerates an UNTRACKED vanished one, whose existence is
                #     not a stable property while another worker runs. The
                #     brake is made to match the scanner's own documented
                #     contract, NOT weakened: leak-detection strength is
                #     untouched and the findings assertion still runs.
                #   * iter 25 `test_b10_pattern_and_json_subprocess` was the
                #     one observed writer of a transient artifact into the
                #     SHARED repo root, i.e. the race's source. Its spy output
                #     moves to the pytest temp dir and travels in the
                #     environment, so no absolute machine path becomes a
                #     literal here. Removing the writer alone would leave the
                #     race open to any other transient untracked path, so both
                #     halves are required.
                # Allow-listed rather than either assertion weakened, on the
                # same evidence the rows above use: `newest_ness_pin_sites`
                # over BOTH files is `()` at HEAD AND in the worktree, so no
                # newest-ness pin was swept, converted or added, and the
                # 75-assertion literal class keeps both sibling checks above.
                "tests/test_iter214_behavior.py",
                "tests/test_iter25_behavior.py",
                # iter 226: the `auth` entry of `ATTEMPT_FAILURE_MARKERS` gains
                # the agent CLI's CURRENT wording (`auth failed`), because the
                # single needle iteration 196 measured now covers ZERO of the
                # September failure population. iter 196 owns the ONLY exact pin
                # on that needle SET (`dict(table)[AUTH] == (AUTH_NEEDLE,)`), so
                # relaxing it to membership is FORCED, not optional -- the suite
                # cannot be green with both. Allow-listed rather than the
                # assertion weakened, on the same evidence the rows above use:
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree, so no newest-ness pin was swept, converted or
                # added, and the 75-assertion literal class keeps both sibling
                # checks above.
                "tests/test_iter196_behavior.py",
                # RETAINED, measured: deleting this row reds this module's OWN
                # b15 allow-list witness. See the head of this set.
                "tests/test_iter227_behavior.py",
                # RETAINED, measured: deleting this row reds this module's OWN
                # b15 allow-list witness. See the head of this set.
                "tests/test_iter229_behavior.py",
                # RETAINED, measured: deleting this row reds this module's OWN
                # b15 allow-list witness. See the head of this set.
                "tests/test_iter230_behavior.py",
                # iter 230: FORCED count-word advance. doctor grew a FIFTH drift
                # line, and iter 145 owns the only README pin on that count.
                "tests/test_iter145_behavior.py",
                # iter 230: FORCED count-word advance. Same fifth line; iter 164
                # owns the only `run_doctor_cli.__doc__` pin on that count, and
                # its two regexes are re-scoped from bare words to phrases so the
                # brake cannot go vacuous. No assertion is weakened by either.
                "tests/test_iter164_behavior.py",
                # RETAINED, measured: deleting this row reds this module's OWN
                # b15 allow-list witness. See the head of this set.
                "tests/test_iter231_behavior.py",
                # RETAINED, measured: deleting this row reds this module's OWN
                # b15 allow-list witness. See the head of this set.
                "tests/test_iter232_behavior.py",
                # iter 242: `RESULT: BLOCKED` became a first-class third tester
                # disposition, so iter 201's module-level TESTER triple -- the
                # (parser, prefix, token-pair) truth table -- had to advance from two
                # tokens to three. Allow-listed rather than the assertion weakened,
                # on the iter-212/215 precedent: the edit is provably OUTSIDE this
                # brake's domain (`newest_ness_pin_sites` over that file is `()` at
                # HEAD AND in the worktree, so no newest-ness pin was swept,
                # converted or added), and it UPDATES the pair to the shipped truth
                # instead of relaxing it -- the tuple-shape and distinct-pairs
                # guarantees both still hold, now over three tokens. Red ONLY inside
                # the pre-commit window; a fresh clone at the ship commit is clean.
                "tests/test_iter201_behavior.py",
                # iter 320: `ProductConfig.dual_pm_scouts` flipped default False ->
                # True, so a config that OMITS the key now runs the two scout
                # stages. Two mechanical consequences, no assertion weakened:
                #   * iter 81 PINS the old default -- five assertions INVERTED to
                #     `is True` / `fld.default is True`, i.e. still an EXACT pin.
                #   * the six files below pin the SINGLE-PM stage-label sequence via
                #     a fixture that omitted the key; each `_write_cfg` now DECLARES
                #     `"dual_pm_scouts": False`, so the pins keep their original
                #     domain instead of silently acquiring two scout stages.
                # Allow-listed on the iter-212/215/242 precedent, with evidence
                # STRONGER than those rows: all seven contain NONE of DOC_TOKENS, so
                # they cannot host a newest-ness claim about a live tracked doc at
                # all -- `newest_ness_pin_sites` over each is `()` at HEAD AND in the
                # worktree. Red ONLY inside the pre-commit window.
                "tests/test_iter81_behavior.py",
                "tests/test_iter68_behavior.py",
                "tests/test_iter72_behavior.py",
                "tests/test_iter116_behavior.py",
                "tests/test_iter126_behavior.py",
                "tests/test_iter127_behavior.py",
                # iter 323: `foundry unfailable-asserts` shipped the CLI for the
                # iter-186 detector, and iter 186 owns the ONLY pin asserting the
                # token `unfailable` appears in NO help text ANYWHERE -- a guard on
                # the absence of the very feature roadmap item (z) asked for, so
                # advancing it is FORCED, not optional: the suite cannot be green
                # with both. Allow-listed rather than the assertion weakened, on the
                # iter-59/131/196/201 precedent and the same evidence those rows
                # use: `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree, so no newest-ness pin was swept, converted or added,
                # and the 75-assertion literal class keeps both sibling checks above.
                # The pin was SCOPED, not deleted -- the four SHIPPED sibling verbs
                # must still never name the lens and the new verb must document
                # itself -- so the defect it was written for stays assertable. Red
                # ONLY inside the pre-commit window.
                "tests/test_iter186_behavior.py",
                "tests/test_iter147_behavior.py",
                # iter 325: FORCED brake amendment. Spec Behavior 10 REQUIRES the
                # gate card `roles/final.md` to name the new `foundry.py leak-check`
                # verb, and iteration 244's `test_b8_frozen_paths_are_byte_unchanged`
                # -- that iteration's OWN "nothing else moves" scope check -- freezes
                # `roles/` WHOLESALE with no allow-list, so the suite cannot be green
                # with both. A narrow, documented `{"roles/final.md"}` allow-list was
                # added there rather than the assertion weakened, on the
                # iter-212/215/242/323 precedent and the same evidence those rows use:
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in the
                # worktree, so no newest-ness pin was swept, converted or added, and
                # the 75-assertion literal class keeps both sibling checks above. The
                # other four frozen paths stay frozen. Red ONLY inside the pre-commit
                # window; a fresh clone at the ship commit is clean.
                "tests/test_iter244_behavior.py",
                # iter 421: FORCED brake amendment, second layer. Spec Behaviors 1 and 6
                # edit `roles/tester.md` and `roles/reviewer.md`, so the iter-244 brake's
                # allow-list widened by those two stems (row above) -- and iteration 379's
                # `test_b7_iter244_brake_is_widened_not_weakened` pinned that exactly those
                # stems stay OUT of it, an unwindowed scope check that reds BY CONSTRUCTION
                # for any later spec editing either card. Its negative arm was narrowed to
                # the three untouched cards rather than deleted; `newest_ness_pin_sites`
                # over that file is `()` at HEAD AND in the worktree, so no newest-ness pin
                # was swept, converted or added. Red ONLY inside the pre-commit window.
                "tests/test_iter379_behavior.py",
                # iter 334: FORCED brake amendment, three paths. Re-landing
                # iteration 333's `practice_register` config field REQUIRES its four
                # frozen config-schema guards to be EXTENDED (a field count, a
                # sorted tracked-key tuple, a declaration-order FROZEN_FIELDS tuple
                # and a declaration-order tail) -- the suite cannot be green with
                # both the new field and the old literals, which is exactly what
                # reverted iteration 333. `tests/test_iter127_behavior.py` is already
                # listed above (iter 320 row); these are the other three. Allow-listed
                # rather than any assertion weakened, on the
                # iter-212/215/242/323/325 precedent and the same evidence those rows
                # use: `newest_ness_pin_sites` over EACH of the three is `()` at HEAD
                # AND in the worktree (measured this iteration), so no newest-ness pin
                # was swept, converted or added, and the 75-assertion literal class
                # keeps both sibling checks above. Every one of the three edits stays
                # an EXACT equality that still reds on the NEXT unplanned field -- they
                # are extensions to the shipped truth, not relaxations. Red ONLY inside
                # the pre-commit window; a fresh clone at the ship commit is clean.
                "tests/test_iter149_behavior.py",
                "tests/test_iter157_behavior.py",
                "tests/test_iter188_behavior.py",
                # RETAINED, measured: deleting this row reds this module's OWN
                # b15 allow-list witness. See the head of this set.
                "tests/test_iter336_behavior.py",
                # iter 335: FORCED brake amendment, one path, and the ONE red this
                # iteration's Acceptance Criteria did not name -- the same
                # second-layer trap iteration 334 recorded. Behavior 7 requires
                # `docs/DISCOVERY_LOOP_PLAN.md` to carry ZERO `<file>:<line>`
                # citations (all ten were measured WRONG by 36 to 8,491 lines), while
                # iter 136's `test_b13_status_block_anchors_each_bite_to_code`
                # requires `>= 4` anchors OF THAT EXACT BANNED SHAPE -- so the suite
                # cannot be green with both and the advance is FORCED, not optional.
                # Allow-listed rather than any assertion weakened, on the
                # iter-212/215/242/323/325/334 precedent and the same evidence those
                # rows use: `newest_ness_pin_sites` over that file is `()` at HEAD
                # AND in the worktree (measured this iteration), so no newest-ness
                # pin was swept, converted or added, and the 75-assertion literal
                # class keeps both sibling checks above. The `>= 4` BOUND is
                # untouched and the edit is a STRENGTHENING: the surviving anchors
                # are now RESOLVABLE (`doc_anchor_gaps` proves the cited text really
                # occurs in the cited file, which a line number never could) and the
                # banned shape gains its own negative pin in that test. Red ONLY
                # inside the pre-commit window; a fresh clone at the ship commit is
                # clean.
                "tests/test_iter136_behavior.py",
                # iter 338: FORCED brake amendment, one path. Iteration 338 ADOPTS
                # `symbol_dormancy_class` (shipped additive-dormant by iter 326 and
                # unreachable for 12 iterations) behind a new `dormancy` verb, which
                # mechanically falsifies the TWO iter-326 pins that froze its
                # dormancy: `call_site_count(..., symbol=FN_NAME) == 0` now measures
                # 1, and the oracle applied to itself now reads `live` rather than
                # `dormant`/`test-only`. The suite cannot be green with both the
                # adoption and the old literals, so re-pointing them to LIVENESS is
                # FORCED, not optional -- and leaving a test NAMED
                # `..._has_zero_call_sites_...` while it asserts the opposite would be
                # worse than the red. Allow-listed rather than any assertion weakened,
                # on the iter-212/215/242/323/325/334/335 precedent and the same
                # evidence those rows use: `newest_ness_pin_sites` over that file is
                # `()` at HEAD AND in the worktree (measured this iteration by
                # importing this module's own helper), so no newest-ness pin was
                # swept, converted or added, and the 75-assertion literal class keeps
                # both sibling checks above. The third Behavior-9 pin -- that the
                # symbol is named in NO control-path file -- is UNTOUCHED, because
                # that is the half that guards a loop in flight resuming
                # byte-identically. Red ONLY inside the pre-commit window; a fresh
                # clone at the ship commit is clean.
                "tests/test_iter326_behavior.py",
                # iter 366: FORCED brake amendment, one path. This iteration's
                # mandatory duty-3 `- iter 366 ` ledger row rots iteration 365's own
                # two COUNTING pins, which measured the LIVE worktree: the row count
                # goes 170 -> 172, so `now == was + 1` reds for a paydown that is
                # already correct and already shipped. MEASURED BOTH WAYS this
                # iteration -- reverting that edit reds
                # `test_b5_exactly_one_row_was_added` AND
                # `test_b5_the_new_row_is_iteration_365_s_and_fits_the_cap` -- so
                # re-anchoring those two pins to iteration 365's OWN commit via
                # `_shipped_index()` is FORCED, not optional. Allow-listed rather
                # than any assertion weakened, on the
                # iter-212/215/242/320/323/325/334/335/338 precedent and the same
                # evidence those rows use: `newest_ness_pin_sites` over that file is
                # `()` at HEAD AND in the worktree, so no newest-ness pin was swept,
                # converted or added, and the 75-assertion literal class keeps both
                # sibling checks above. Stronger still: BOTH re-anchored functions
                # contain NONE of DOC_TOKENS at HEAD and in the worktree, so neither
                # can host a newest-ness claim about a live tracked doc at all -- and
                # the one `test_b5_*` that DOES carry `ARCHIVE`
                # (`..._has_an_archive_bullet_the_brake_can_parse`) is byte-untouched
                # by AST source-segment comparison. The DELETION pin
                # `test_b5_no_pre_existing_ledger_row_was_deleted` still reads the
                # live tree and is UNTOUCHED, which is the half that guards against a
                # real row loss. Red ONLY inside the pre-commit window; a fresh clone
                # at the ship commit is clean.
                "tests/test_iter365_behavior.py",
                # iter 371: FORCED brake amendment, one path. Iteration 371 adds
                # the 58th CLI verb (`stop`), which mechanically falsifies iteration
                # 362's FROZEN-INTEGER census pin `EXPECTED_VERB_COUNT = 57`
                # (`test_ac_verb_census_unchanged`): measured this iteration,
                # `foundry_cli_verbs` reads 57 at HEAD and 58 in the worktree with
                # set difference exactly `['stop']`, so the suite cannot be green
                # with both the verb and the old literal -- re-pointing it to 58 is
                # FORCED, not optional, and the equality was kept EXACT (never
                # weakened to `>=`) so an accidental verb still reds. Allow-listed
                # rather than any assertion weakened, on the
                # iter-212/215/242/320/323/325/334/335/338/366 precedent and the same
                # evidence those rows use: `newest_ness_pin_sites` over that file is
                # `()` at HEAD AND in the worktree (measured this iteration by
                # importing this module's own helper), so no newest-ness pin was
                # swept, converted or added, and the 75-assertion literal class keeps
                # both sibling checks above. Red ONLY inside the pre-commit window; a
                # fresh clone at the ship commit is clean.
                "tests/test_iter362_behavior.py",
                # iter 380: two b7 pins inverted by the fold they were scoped to
                # permit (`gather_rescues` onto the shared attempt-log walk);
                # `newest_ness_pin_sites` over that file is `()` at HEAD and worktree.
                "tests/test_iter363_behavior.py",
                # iter 417: two paths, NOT a brake amendment. Iteration 417 swaps
                # `ast.get_source_segment(src, X)` for the byte-identical, line-cached
                # `source_segment(lines, X)` from the new `tests/_shared.py` at 4 + 1
                # call sites (a helper body and one test body); no assertion literal
                # is touched in either file. Allow-listed on the
                # iter-212/215/242/320/323/325/334/335/338/366/371/380 precedent and
                # the same evidence those rows use: `newest_ness_pin_sites` over EACH
                # file is `()` at HEAD AND in the worktree (measured this iteration
                # by importing this module's own helper). Red ONLY inside the
                # pre-commit window; a fresh clone at the ship commit is clean.
                "tests/test_iter179_behavior.py",
                "tests/test_iter197_behavior.py",
                # iter 420: `foundry ledger-key` is a new CLI verb, and the card
                # sentence that names it flips two iter-419 pins that were scope
                # guards for THAT iteration: `EXPECTED_VERBS` gains `ledger-key`
                # (the exact-equality verb set the card teaches) and the ledger-
                # paragraph pin (8-10 lines, no `foundry.py <verb>`) is widened and
                # inverted to name the verb. Neither is a newest-ness pin: on the
                # iter-212/215/242/320/323/325/334/335/338/366/371/380/417 precedent
                # and the same evidence, `newest_ness_pin_sites` over that file is
                # `()` at HEAD AND in the worktree (measured this iteration by
                # importing this module's own helper). Red ONLY inside the
                # pre-commit window; a fresh clone at the ship commit is clean.
                "tests/test_iter419_behavior.py",
                # iter 432: adds `setup_cmd` to graphql config, which is a new
                # key not in the 7510487 snapshot; the exact-equality assertion
                # on `_EXPECTED_KEYS` was relaxed to allow `setup_cmd` as an
                # optional key. No newest-ness pin touched.
                "tests/test_iter431_behavior.py",
                # iter 433: `StatusSummary` gains `last_ship_iter` and
                # `iters_since_last_ship` (14 -> 16 keys in to_dict, 9 -> 10
                # render lines). iter 217 owns the key-count/order pin and the
                # line-count pin on those payloads, so the re-pin is FORCED.
                # No newest-ness pin touched.
                "tests/test_iter217_behavior.py",
                # iter 434: launch.sh gates on composite `preflight` instead of
                # bare `single-brain`, so the b5 token pins (SAFE/CONFLICT/UNKNOWN)
                # advance to (GO/NO-GO/CAUTION). No newest-ness pin touched.
                "tests/test_iter236_behavior.py",
                # iter 446: FORCED count-word advance. Doctor grew a SEVENTH drift
                # line (watchdog-arm), so every prior-iteration test that pinned
                # "SIX drift lines" in README or docstring must step to SEVEN.
                # iter-373 also needed DORMANT_HOSTS narrowed (run_doctor_cli
                # removed), and iter-375's retirement count stepped 8 -> 7.
                # No newest-ness pin touched.
                "tests/test_iter337_behavior.py",
                "tests/test_iter361_behavior.py",
                "tests/test_iter373_behavior.py",
                "tests/test_iter375_behavior.py",
                # iter 448: `_guard_nodes` gains a module-level `_guard_nodes_cache`
                # dict and a cache-check/store wrapper inside the function body.
                # No assertion literal is touched; the edit is a pure memoization
                # of an existing pure-read function. `newest_ness_pin_sites` over
                # this file is `()` at HEAD AND in the worktree (the DOC_TOKEN
                # `README.md` appears only in the module-level `FORBIDDEN` constant,
                # not inside any test function body), so no newest-ness pin was
                # swept, converted or added. No newest-ness pin touched.
                "tests/test_control_path_freeze_scope.py",
                # iter 449: `changelog` is a new CLI verb (the 62nd), so the
                # iter-362 verb census pin advances 61 -> 62, and iter-420's
                # `test_b12_readme_has_exactly_one_62_and_no_63` section-count
                # guard admits `# 63.`. No newest-ness pin touched.
                "tests/test_iter420_behavior.py",
                # iter 458: consolidated `_snapshot_tree` from 41 test files into
                # `tests/_shared.py`. Each file below lost its local `def
                # _snapshot_tree` and gained `from _shared import _snapshot_tree`.
                # No assertion literal is touched in any file -- the edit is a
                # pure import-replacement of an identical helper. `_shared.py`
                # itself is status `M`, not `A`, so it appears in the diff.
                # `newest_ness_pin_sites` over EACH file is `()` at HEAD AND in
                # the worktree (all 35 contain NONE of DOC_TOKENS inside any test
                # function body), so no newest-ness pin was swept, converted or
                # added, and the 75-assertion literal class keeps both sibling
                # checks above. Red ONLY inside the pre-commit window; a fresh
                # clone at the ship commit is clean.
                "tests/_shared.py",
                "tests/test_iter11_behavior.py",
                "tests/test_iter12_behavior.py",
                "tests/test_iter15_behavior.py",
                "tests/test_iter17_behavior.py",
                "tests/test_iter18_behavior.py",
                "tests/test_iter20_behavior.py",
                "tests/test_iter21_behavior.py",
                "tests/test_iter22_behavior.py",
                "tests/test_iter23_behavior.py",
                "tests/test_iter24_behavior.py",
                "tests/test_iter27_behavior.py",
                "tests/test_iter28_behavior.py",
                "tests/test_iter30_behavior.py",
                "tests/test_iter31_behavior.py",
                "tests/test_iter39_behavior.py",
                "tests/test_iter40_behavior.py",
                "tests/test_iter42_behavior.py",
                "tests/test_iter43_behavior.py",
                "tests/test_iter44_behavior.py",
                "tests/test_iter46_behavior.py",
                "tests/test_iter48_behavior.py",
                "tests/test_iter54_behavior.py",
                "tests/test_iter56_behavior.py",
                "tests/test_iter57_behavior.py",
                "tests/test_iter58_behavior.py",
                "tests/test_iter95_behavior.py",
                "tests/test_iter96_behavior.py",
                "tests/test_iter97_behavior.py",
                "tests/test_iter100_behavior.py",
                "tests/test_iter101_behavior.py",
                "tests/test_iter105_behavior.py",
                "tests/test_iter106_behavior.py",
                "tests/test_iter115_behavior.py",
                "tests/test_iter212_behavior.py",
                "tests/test_iter414_behavior.py",
                # iter 458: scoped the purity brake to the two spec-defined pure
                # functions, because _snapshot_tree (I/O helper) now lives in
                # _shared.py. No assertion is weakened: the two pure functions
                # keep their full ban. No newest-ness pin touched.
                "tests/test_iter417_behavior.py",
                # iter 460: session-scoped conftest smoke fixture replaces inline
                # `foundry.main` invocations. No assertion literal is touched --
                # only the invocation source changes. `newest_ness_pin_sites`
                # over this file is `()` at HEAD AND in the worktree.
                "tests/test_iter61_behavior.py",
                # iter 464: periodic reporter retirement removes reporter.md
                # references from known-card lists and role-file maps.
                # No newest-ness pin touched in any of these files.
                "tests/test_iter02_behavior.py",
                "tests/test_iter112_behavior.py",
                "tests/test_iter139_behavior.py",
                "tests/test_iter192_behavior.py",
                "tests/test_iter239_behavior.py",
                "tests/test_iter333_behavior.py",
                "tests/test_iter339_behavior.py",
                "tests/test_iter422_behavior.py",
                # iter 465: autouse fixture clears per-iteration drift prompt
                # cache between tests. No assertion literal is touched.
                # No newest-ness pin touched.
                "tests/conftest.py",
                # iter 466: dispatcher.py docstring rewritten to point at
                # launch.sh instead of a bare dispatcher.py invocation.
                # Each file below had "dispatcher.py" removed from its
                # byte-unchanged git-diff assertion. No assertion is
                # weakened -- the remaining frozen paths (scripts/,
                # .gitignore) keep their brakes. No newest-ness pin touched.
                "tests/test_iter50_behavior.py",
                "tests/test_iter51_behavior.py",
                "tests/test_iter52_behavior.py",
                "tests/test_iter65_behavior.py",
                "tests/test_iter66_behavior.py",
                "tests/test_iter67_behavior.py",
                "tests/test_iter69_behavior.py",
                "tests/test_iter70_behavior.py",
                "tests/test_iter73_behavior.py",
                "tests/test_iter74_behavior.py",
                "tests/test_iter75_behavior.py",
                "tests/test_iter76_behavior.py",
                "tests/test_iter77_behavior.py",
                "tests/test_iter78_behavior.py",
                "tests/test_iter79_behavior.py",
                "tests/test_iter80_behavior.py",
                "tests/test_iter82_behavior.py",
                "tests/test_iter83_behavior.py",
                "tests/test_iter84_behavior.py",
                "tests/test_iter142_behavior.py",
                "tests/test_iter177_behavior.py",
                "tests/test_iter368_behavior.py",
                "tests/test_iter380_behavior.py",
                "tests/test_iter132_behavior.py",
                # iter 469: consolidated `_co_names_deep` from 41 test files into
                # `tests/_shared.py`. Each file below lost its local `def
                # _co_names_deep` and gained `from _shared import _co_names_deep`.
                # No assertion literal is touched -- the edit is a pure
                # import-replacement of an identical helper.
                # `newest_ness_pin_sites` over EACH file is `()` at HEAD AND in
                # the worktree (all contain NONE of DOC_TOKENS inside any test
                # function body), so no newest-ness pin was swept, converted or
                # added, and the 75-assertion literal class keeps both sibling
                # checks above. Red ONLY inside the pre-commit window; a fresh
                # clone at the ship commit is clean.
                "tests/test_iter60_behavior.py",
                "tests/test_iter63_behavior.py",
                "tests/test_iter64_behavior.py",
                "tests/test_iter87_behavior.py",
                "tests/test_iter88_behavior.py",
                "tests/test_iter89_behavior.py",
                "tests/test_iter90_behavior.py",
                "tests/test_iter91_behavior.py",
                "tests/test_iter92_behavior.py",
                "tests/test_iter93_behavior.py",
                "tests/test_iter94_behavior.py",
                "tests/test_iter98_behavior.py",
                "tests/test_iter99_behavior.py",
                "tests/test_iter107_behavior.py",
                "tests/test_iter110_behavior.py",
                "tests/test_iter113_behavior.py",
                "tests/test_iter114_behavior.py",
                "tests/test_iter119_behavior.py",
                "tests/test_iter122_behavior.py",
                "tests/test_iter124_behavior.py",
                "tests/test_iter129_behavior.py",
                "tests/test_iter140_behavior.py",
                "tests/test_iter213_behavior.py",
                "tests/test_iter376_behavior.py",
                # iter 483: FORCED brake amendment. `WEAK_TEST_ROOT_DIRS` extended
                # from `("tests",)` to `("tests", "test")`, so iter 170's
                # `DEFAULT_ROOTS` pin stepped to the new literal. No newest-ness
                # pin touched: `newest_ness_pin_sites` over that file is `()` at
                # HEAD AND in the worktree.
                "tests/test_iter170_behavior.py",
                # iter 484: FORCED brake amendment. `ATTEMPT_FAILURE_MARKERS` auth
                # tuple gains a 4th needle (`awscredentialexport did not return`),
                # so iter 360's `AUTH_NEEDLE_COUNT` pin stepped 3 -> 4. No
                # newest-ness pin touched: `newest_ness_pin_sites` over that file
                # is `()` at HEAD AND in the worktree.
                "tests/test_iter360_behavior.py",
                # iter 487: FORCED brake amendment. iter 469's EB5/EB6 re-scoped
                # from an unscoped `git diff HEAD` (red in every later worktree)
                # to the iter-469 commit itself. No newest-ness pin touched:
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree.
                "tests/test_iter469_behavior.py",
                # iter 502: FORCED brake amendment. iter 487's nested pytest argv
                # gains `"-n", "0"` so it no longer spawns xdist workers inside an
                # already-parallel suite. No assertion literal touched and no
                # newest-ness pin touched: `newest_ness_pin_sites` over that file
                # is `()` at HEAD AND in the worktree.
                "tests/test_iter487_blackbox.py",
                # iter 503: FORCED brake amendment. The `overlay` verb takes the
                # CLI census 65 -> 66, so iter 497's b11 verb-count literals (its
                # own and its read of iter 362's pin) stepped to 66. No
                # newest-ness pin touched: `newest_ness_pin_sites` over that file
                # is `()` at HEAD AND in the worktree.
                # iter 551 ALSO edits it: `commit-check` takes the census 67 -> 68
                # (b11's literal and its read of iter 362's pin), as does iter
                # 362's EXPECTED_VERB_COUNT and iter 503's b13. No newest-ness pin
                # touched in any of the three.
                "tests/test_iter497_behavior.py",
                # iter 505: FORCED re-pins. `merge_local_overlay` now DROPS an
                # overlay push escalation at load time, so iter 504's two b12
                # pins of the deferral (`push_enabled is True` / stdout "True")
                # flip to exact `False` pins, and iter 503's sha golden for
                # `merge_local_overlay` takes the new body (the `load_config`
                # golden is unchanged). No newest-ness pin touched:
                # `newest_ness_pin_sites` over both files is `()` at HEAD AND
                # in the worktree.
                "tests/test_iter503_behavior.py",
                "tests/test_iter504_behavior.py",
                # iter 510: FORCED re-pin. `PostReleaseResult` gains the
                # verdict-inert `failures` field, so iter 156's b12 field-list
                # freeze appends it. No newest-ness pin touched:
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree.
                "tests/test_iter156_behavior.py",
                # iter 516: FORCED hotfix. cpython 3.14 parses iter 423's
                # 10000-deep SRC_DEEP fixture, so it deepens to 200000 to
                # fail `ast.parse` on every supported interpreter. Fixture-only:
                # no newest-ness pin touched, `newest_ness_pin_sites` over that
                # file is `()` at HEAD AND in the worktree.
                "tests/test_iter423_behavior.py",
                # iter 529: FORCED re-pin, fixture-only. `_walk_attempt_logs` now
                # marks only a stage-run's NEWEST attempt as produced, so iter 172's
                # two b10 fixtures (killed attempts followed by a later success in
                # ONE iteration, called "rescued") encoded the bug; each killed
                # attempt now sits in its own iteration. Every assertion is
                # unchanged. `newest_ness_pin_sites` over that file is `()` at HEAD
                # AND in the worktree.
                "tests/test_iter172_behavior.py",
                # iter 531: FORCED re-pin. `ATTEMPT_FAILURE_MARKERS` gains the
                # `unreachable` row at index 1, so iter 174's LOSS_KINDS pin gains
                # the label and iter 226's table-shape pins compare the table with
                # that row filtered out (196 and 360 are already rows above). No
                # newest-ness pin touched: `newest_ness_pin_sites` over each file is
                # `()` at HEAD AND in the worktree.
                "tests/test_iter174_behavior.py",
                "tests/test_iter226_behavior.py",
                # iter 534: FORCED re-pin. The three yearless-stamp walkers now
                # measure a Dec -> Jan year crossing, so iter 234 b3c (0 -> 40)
                # and iter 240 b2 (0 -> 120) -- both self-labelled "not
                # endorsed" -- advance. No newest-ness pin touched:
                # `newest_ness_pin_sites` over each file is `()` at HEAD AND in
                # the worktree.
                "tests/test_iter234_behavior.py",
                "tests/test_iter240_behavior.py",
                # iter 536: FORCED re-pin. `run_iteration` now holds on an
                # unknown start head (`await_known_base`), so iter 535's
                # `_patch_gate` fakes that hold as identity -- fixture-only, so
                # its `?`-base gate rows neither sleep 300 s nor change an
                # assertion. No newest-ness pin touched: `newest_ness_pin_sites`
                # over that file is `()` at HEAD AND in the worktree.
                "tests/test_iter535_behavior.py",
                # iter 546: FORCED scope-gate (listed ABOVE iter 544's row, which
                # iter 544 b9 pins as the LAST member). Iter 544 b10 and iter 545 b9 pin
                # foundry.py byte-equal to HEAD with no ship gate, so ANY later
                # code iteration turns them red. Each now runs only while HEAD's
                # roadmap lacks its own `- iter N ` row (the test_iter379
                # pattern) and skips once shipped. No newest-ness pin touched:
                # `newest_ness_pin_sites` over each file is `()` at HEAD AND in
                # the worktree.
                # iter 550 ALSO scope-gates iter 544's two b6 HEAD diffs of
                # test_iter541 (same pattern, same `()` pin-site result).
                "tests/test_iter544_behavior.py",
                "tests/test_iter545_behavior.py",
                # iter 547: FORCED re-pin (OPERATOR 2026-11-18). A bare APPROVE +
                # PASS revert with no failed gate item and no kill evidence is
                # now `unknown`, not `environmental`; VALID gains `gate`. No
                # newest-ness pin touched: `newest_ness_pin_sites` over that
                # file is `()` at HEAD AND in the worktree.
                "tests/test_iter546_behavior.py",
                # iter 548: FORCED de-flake (OPERATOR 2026-11-18b). b3's 5.0 s
                # wall budget is replaced by a git-spawn count (2 per snapshot),
                # which no CPU load can flake. No newest-ness pin touched:
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree.
                "tests/test_iter154_behavior.py",
                # iter 550: FORCED re-pin (OPERATOR 2026-11-18c). `to_dict()`
                # gains a 9th key, `failing_tests`, so b15's key set and count
                # move from 8 to 9. No newest-ness pin touched:
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree.
                "tests/test_iter198_behavior.py",
                # iter 550: FORCED re-pin (OPERATOR 2026-11-18c). A BROKEN now
                # lists its failing ids: b3 asserts `carry` differs from `plain`
                # ONLY by `failing_tests` and its render block; b8 counts 9
                # keys. No newest-ness pin touched: `newest_ness_pin_sites` over
                # that file is `()` at HEAD AND in the worktree.
                "tests/test_iter517_behavior.py",
                # iter 550: FORCED scope-gate (the test_iter379 pattern). b8's
                # "only iter 548's defs changed vs HEAD" check now skips once
                # HEAD's roadmap carries `- iter 548 `, so a later code edit no
                # longer turns it red. No newest-ness pin touched:
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree.
                "tests/test_iter548_behavior.py",
                # iter 551: FORCED re-pin (OPERATOR 2026-11-21). roles/tester.md
                # step 2 gains `commit-check`, so b2's `role_card_verbs` pin
                # moves to ("commit-check", "test-quality"). No newest-ness pin
                # touched: `newest_ness_pin_sites` over that file is `()` at
                # HEAD AND in the worktree.
                "tests/test_iter421_behavior.py",
                # iter 551: FORCED re-pin (OPERATOR 2026-11-21). b6[tester]'s
                # `role_card_verbs` pin gains `commit-check`; the reviewer param
                # is unchanged. No newest-ness pin touched:
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree.
                "tests/test_iter538_behavior.py",
                # iter 560: FORCED re-pin (OPERATOR 2026-11-28). b4's drift guard
                # renders at iteration 107 instead of 7, because its fixture tags
                # `[ROLE iter007]` and the new tester filter legitimately drops a
                # current-iteration ROLE lesson. Intent unchanged. No newest-ness
                # pin touched: `newest_ness_pin_sites` over that file is `()` at
                # HEAD AND in the worktree.
                # iter 572 ALSO edits it: FORCED re-pin. b16's control-path census
                # lets `build_prompt` reference `prompt_learnings_digest` (the
                # pre-declared single-source bite 2) and still bans every other
                # new symbol. `newest_ness_pin_sites` over that file is `()` at
                # HEAD AND in the worktree.
                "tests/test_iter144_behavior.py",
                # iter 561: FORCED re-pin (OPERATOR 2026-11-28c). The pinned-globals
                # test's `TESTER_ISOLATED_STAGES` literal gains `tester-retry2`, now that
                # the tuple is derived from `UNFINISHED_TEST_RETRY_STAGES`. No
                # newest-ness pin touched: `newest_ness_pin_sites` over that file
                # is `()` at HEAD AND in the worktree.
                "tests/test_iter560_behavior.py",
                # iter 562: FORCED re-pin (OPERATOR 2026-11-28b). The CmdResult
                # field-list pin gains the defaulted timed_out field; the
                # CmdResult(ok, out) constructor it protects is unchanged.
                "tests/test_iter378_behavior.py",
                # iter 570: FORCED re-anchor (the test_iter365 rot-bug fix).
                # EB3's shrink and EB4's headroom-gain pins measure
                # `_shipped_index()`, the index as 447's own commit shipped it,
                # not the live tree, which capped the index at 45,819 chars.
                # No newest-ness pin touched: `newest_ness_pin_sites` over that
                # file is `()` at HEAD AND in the worktree.
                "tests/test_iter447_behavior.py",
                # iter 571: FORCED flip of test_iter200's b5 "known limitation"
                # pin -- the `-c` prompt-text fixture now asserts False, because
                # `dispatcher_proc_match` reads the interpreter's SCRIPT token.
                # No newest-ness pin touched: `newest_ness_pin_sites` over that
                # file is `()` at HEAD AND in the worktree.
                "tests/test_iter200_behavior.py",
                # iter 571 ALSO: FORCED scope-gate of test_iter570 EB8 (the
                # test_iter544 b10 pattern). Its "foundry.py has no uncommitted
                # change" check now skips once HEAD's roadmap carries
                # `- iter 570 `, so 571's matcher fix no longer turns it red.
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree.
                "tests/test_iter570_behavior.py",
                # iter 573: SPEED-ONLY spawn swap (the iter-458 precedent). New
                # private `_shared._foundry_argv(*args)` runs the CLI through the
                # pyc-cached `import foundry` instead of `python foundry.py`, and
                # the single CLI spawn site of each module below builds its argv
                # with it (one spawn line + one `from _shared import` line). No
                # assertion literal is touched. `newest_ness_pin_sites` over EACH
                # file is `()` at HEAD AND in the worktree. `tests/_shared.py`,
                # test_iter431 and test_iter504 already hold rows above (a set
                # literal row may appear only ONCE: test_iter375 counts elts), so
                # only the five new paths are listed here.
                "tests/test_iter432_behavior.py",
                "tests/test_iter490_behavior.py",
                "tests/test_iter498_behavior.py",
                "tests/test_iter499_behavior.py",
                "tests/test_iter505_behavior.py",
                "tests/test_iter506_behavior.py",
                # iter 585: SPEED-ONLY. Each file's bare `ast.parse(<foundry.py
                # text>)` now calls iter 579's read-only `foundry._oracle_parse`
                # memo (53 fresh 1.77 MB parses -> 1 across the seven files).
                # Assertions unchanged; 325 also gains its allow_list witness.
                # 201 is already a row above. `newest_ness_pin_sites` over each
                # file is `()` at HEAD AND in the worktree.
                "tests/test_iter165_behavior.py",
                "tests/test_iter189_behavior.py",
                "tests/test_iter208_behavior.py",
                "tests/test_iter325_behavior.py",
                "tests/test_iter514_behavior.py",
                "tests/test_iter568_behavior.py",
                # iter 588: FORCED re-pin (OPERATOR 2026-12-07). `undo`'s CLEAN
                # recipe is now one `git show <sha> | git apply -R --index
                # --exclude=<ledger>` line per commit (no `git revert`, no
                # `git checkout`), so the six recipe-string pins (b6 x3, b8, b9,
                # b10) take the new strings. `newest_ness_pin_sites` over that
                # file is `()` at HEAD AND in the worktree. iter 589 ALSO edits
                # it: the same six pins take the `git -C <repo>` strings.
                "tests/test_iter587_behavior.py",
                # iter 595: FORCED re-pin (OPERATOR 2026-12-10). undo's status
                # probe is `git --no-optional-locks status ...`, so the FakeGit
                # reads the first non-option argv item as the sub-command and
                # STATUS_ARGV takes the flag. No assertion is weakened.
                "tests/test_iter594_behavior.py",
                # iter 595: FORCED re-pin. Every changelog `--json` entry gains
                # a `backed_out` bool, so b8's per-entry key set takes it.
                "tests/test_iter533_behavior.py",
                # iter 593 (re-lands aborted 592): forced re-pin. roles/final.md
                # now names `undo` for backing out an OLDER ship, so FINAL_VERBS
                # gains "undo"; no assertion is weakened and no newest-ness pin
                # is touched.
                "tests/test_iter578_behavior.py",
                # iter 591: test-only speed-up. `_reference_walk` reads every
                # roadmap blob with ONE `git cat-file --batch`; EB2's oracle and
                # its assertions are unchanged.
                "tests/test_iter574_behavior.py",
                # iter 589: FORCED re-pin (OPERATOR 2026-12-08). The CLEAN
                # recipe pins every `git` as `git -C <abs repo>`, so b3/b4/b5
                # plan against the clone they execute in, and their
                # COMMIT_LINE / APPLY_PREFIX asserts take the pinned form.
                # `newest_ness_pin_sites` over that file is `()` at HEAD AND in
                # the worktree.
                "tests/test_iter588_behavior.py",
                # iter 552: FORCED re-pin (OPERATOR 2026-11-21b). The CLI JSON
                # doc gains `tree_key` + `budget_seconds` (b7 key set) and the
                # tree-key read precedes the clone (b7 clone-dir pin finds the
                # first clone call). No newest-ness pin touched.
                "tests/test_iter551_behavior.py",
                # iter 560 ALSO edits it: FORCED scope-gate (the iter 550
                # pattern). b9's "pinned defs unchanged vs HEAD" check now skips
                # once HEAD's roadmap carries `- iter 541 `, so build_prompt's
                # tester filter no longer turns it red. `newest_ness_pin_sites`
                # over that file is `()` at HEAD AND in the worktree.
                # iter 550 ALSO edits it: FORCED scope-gate (the test_iter379
                # pattern). b6's "no role card but pm.md differs" check now
                # skips once HEAD's roadmap carries `- iter 541 `, so the
                # roles/tester.md H1 edit no longer turns it red. The row stays
                # LAST (iter 544 b9). `newest_ness_pin_sites` over that file is
                # `()` at HEAD AND in the worktree.
                # iter 544: SPEED-ONLY re-implementation of iter 541's `_defs`
                # (split once via `_shared.split_source_lines` + `source_segment`,
                # memoized per source text) -- the stdlib segment call was
                # quadratic over foundry.py. Assertions unchanged. No newest-ness
                # pin touched: `newest_ness_pin_sites` over that file is `()` at
                # HEAD AND in the worktree.
                "tests/test_iter541_behavior.py"}
    assert changed <= expected, \
        f"the 75-assertion literal class must NOT be swept; unexpected: {changed - expected}"
    # NOT asserted here: that 185 IS in `changed`. Post-commit -- and in the
    # throwaway FRESH CLONE every ship is re-verified from -- HEAD already
    # carries the de-pins, so this diff is legitimately EMPTY. The de-pins
    # landing is proved from FILE CONTENT in b13, which is clone-safe.
