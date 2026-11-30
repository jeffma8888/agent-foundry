"""Black-box behaviour tests for iter 566 -- the four INFORMATIONAL `Company*`
roll-ups (`CompanyChangelog`, `CompanyHistory`, `CompanyTiming`,
`CompanyEvents`) stop hand-copying `verdict` and share ONE module-level
`foundry._company_info_verdict(rollup)`; History/Timing/Events also stop
hand-copying their errors-first `exit_code` and share ONE
`foundry._company_info_exit_code(rollup)`. Changelog keeps its own exit_code.

ISOLATION CONTRACT (HONORED): written ONLY from the iter-566 PM spec's Expected
Behaviors (1-9), the conventions under `tests/` (esp. tests/test_iter556, the
structural mirror for the scan family, and tests/test_iter31/40/46/467 for the
public leaf factories), and the product's OBSERVABLE behaviour (public
factories, attributes, render()/to_dict()). The engineer's / reviewer's notes
and `git diff` were NOT read. `foundry.py` is opened only as `ast` input,
because Behaviors 3-5 are structural claims the spec directs be measured that
way.

Fully offline: no subprocess, no network, no git. Every roll-up is built by
direct construction through its public factory. The ledger check (Behavior 9)
reads the two TRACKED roadmap files by repo-relative path.
"""
import ast
import dataclasses
import pathlib
import re
import sys
import types

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))
import foundry  # noqa: E402

FOUR = ("CompanyChangelog", "CompanyHistory", "CompanyTiming", "CompanyEvents")
ERRORS_FIRST = ("CompanyHistory", "CompanyTiming", "CompanyEvents")
SCAN_FIVE = (
    "CompanyWeakTests",
    "CompanyConstantAsserts",
    "CompanySkippedTests",
    "CompanyTestQuality",
    "CompanyConfigLint",
)
OTHERS = ("CompanyStatus", "CompanyStops") + SCAN_FIVE
BASE_FIELDS = ["dispatch_path", "products", "disabled", "errors"]
EXPECTED_FIELDS = {
    "CompanyChangelog": BASE_FIELDS,
    "CompanyHistory": BASE_FIELDS,
    "CompanyTiming": BASE_FIELDS + ["threshold"],
    "CompanyEvents": BASE_FIELDS + ["kind_filter"],
}
TOKENS = {0: "OK", 1: "ERRORS", 2: "no enabled products"}
FOUNDRY_SRC = _ROOT / "foundry.py"


def _verdict_helper():
    fn = getattr(foundry, "_company_info_verdict", None)
    assert isinstance(fn, types.FunctionType), (
        "foundry._company_info_verdict must be a module-level function, got %r" % (fn,))
    return fn


def _exit_helper():
    fn = getattr(foundry, "_company_info_exit_code", None)
    assert isinstance(fn, types.FunctionType), (
        "foundry._company_info_exit_code must be a module-level function, got %r" % (fn,))
    return fn


# --------------------------------------------------------------------------
# builders -- every roll-up goes through its OWN public factory
# --------------------------------------------------------------------------
def _leaf_history(name):
    R = foundry.IterationRecord
    return foundry.HistorySummary(name, (R(1, "PUSHED", "HEALTHY"), R(2, None, "BROKEN")))


def _leaf_timing(name):
    recs = [foundry.TimingRecord(1, 3.0), foundry.TimingRecord(2, None)]
    return foundry.summarize_timing(product=name, records=recs, threshold=25.0)


def _leaf_events(name):
    records = ({"kind": "ship", "ts": "T0", "msg": "%s-0" % name},)
    return foundry.summarize_events(product=name, records=records, total=1, matched=1,
                                    parse_errors=0, kind_filter=None)


def _leaf_changelog(name, n_entries=1):
    entries = tuple(foundry.ChangelogEntry(iter_num=i + 1, prefix="feat", subject="s%d" % i)
                    for i in range(n_entries))
    return foundry.ChangelogSummary(product=name, entries=entries)


def _company(cname, products, disabled, errors):
    kw = dict(dispatch_path="dispatch/fleet.json", products=tuple(products),
              disabled=tuple(disabled), errors=tuple(errors))
    if cname == "CompanyChangelog":
        return foundry.summarize_company_changelog(**kw)
    if cname == "CompanyHistory":
        return foundry.summarize_company_history(**kw)
    if cname == "CompanyTiming":
        return foundry.summarize_company_timing(threshold=25.0, **kw)
    if cname == "CompanyEvents":
        return foundry.summarize_company_events(kind_filter=None, **kw)
    raise AssertionError(cname)  # pragma: no cover


LEAF = {
    "CompanyChangelog": _leaf_changelog,
    "CompanyHistory": _leaf_history,
    "CompanyTiming": _leaf_timing,
    "CompanyEvents": _leaf_events,
}


def _build(cname, scenario):
    """scenario in {ok, errors, empty} -> a real roll-up."""
    leaf = LEAF[cname]
    if scenario == "ok":
        return _company(cname, (leaf("alpha"), leaf("beta")), (), ())
    if scenario == "errors":
        return _company(cname, (leaf("alpha"),), (), (("gamma", "config load failed"),))
    if scenario == "empty":
        return _company(cname, (), ("delta",), ())
    raise AssertionError(scenario)  # pragma: no cover


SCENARIOS = (("ok", 0), ("errors", 1), ("empty", 2))


def _module_ast():
    return ast.parse(FOUNDRY_SRC.read_text(encoding="utf-8"))


def _class_nodes(names):
    found = {}
    for node in ast.walk(_module_ast()):
        if isinstance(node, ast.ClassDef) and node.name in names:
            found[node.name] = node
    assert set(found) == set(names), "missing classes in foundry.py: %r" % (
        sorted(set(names) - set(found)),)
    return found


def _defs_named(node, name):
    return [x.lineno for x in node.body
            if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name == name]


# --------------------------------------------------------------------------
# Behavior 1 -- verdict helper maps exit_code to the info token
# --------------------------------------------------------------------------
@pytest.mark.parametrize("code,token", sorted(TOKENS.items()))
def test_b1_verdict_helper_maps_exit_code(code, token):
    assert _verdict_helper()(types.SimpleNamespace(exit_code=code)) == token


def test_b1_verdict_helper_is_module_level_and_reads_only_exit_code():
    fn = _verdict_helper()
    assert fn.__module__ == "foundry"
    assert fn.__qualname__ == "_company_info_verdict"

    class OnlyExitCode:
        __slots__ = ()
        exit_code = 1

    assert fn(OnlyExitCode()) == "ERRORS"


# --------------------------------------------------------------------------
# Behavior 2 -- errors-first exit_code helper, every cell
# --------------------------------------------------------------------------
@pytest.mark.parametrize("errors", [[], ["x"]])
@pytest.mark.parametrize("n_products", [0, 1, 3])
def test_b2_exit_helper_every_cell(errors, n_products):
    expected = 1 if errors else (2 if n_products == 0 else 0)
    r = types.SimpleNamespace(errors=errors, n_products=n_products)
    assert _exit_helper()(r) == expected


def test_b2_exit_helper_reads_only_errors_and_n_products():
    fn = _exit_helper()
    assert fn.__module__ == "foundry"
    assert fn.__qualname__ == "_company_info_exit_code"

    class Minimal:
        __slots__ = ("errors", "n_products")

        def __init__(self, errors, n):
            self.errors, self.n_products = errors, n

    assert [fn(Minimal((), 0)), fn(Minimal((("a", "b"),), 0)), fn(Minimal((), 2))] == [2, 1, 0]


# --------------------------------------------------------------------------
# Behavior 3 -- verdict identity in all four, no `def verdict` left
# --------------------------------------------------------------------------
@pytest.mark.parametrize("cname", FOUR)
def test_b3_verdict_property_fget_is_the_shared_helper(cname):
    prop = vars(getattr(foundry, cname)).get("verdict")
    assert isinstance(prop, property), "%s.verdict must be a property in its body" % cname
    assert prop.fget is _verdict_helper(), "%s.verdict.fget is %r" % (cname, prop.fget)


def test_b3_no_def_verdict_in_the_four_class_bodies():
    for name, node in _class_nodes(FOUR).items():
        assert _defs_named(node, "verdict") == [], "%s still has `def verdict`" % name


# --------------------------------------------------------------------------
# Behavior 4 -- exit_code identity in three; Changelog keeps its own
# --------------------------------------------------------------------------
@pytest.mark.parametrize("cname", ERRORS_FIRST)
def test_b4_exit_code_property_fget_is_the_shared_helper(cname):
    prop = vars(getattr(foundry, cname)).get("exit_code")
    assert isinstance(prop, property), "%s.exit_code must be a property in its body" % cname
    assert prop.fget is _exit_helper(), "%s.exit_code.fget is %r" % (cname, prop.fget)


def test_b4_no_def_exit_code_in_the_three_but_changelog_keeps_its_own():
    nodes = _class_nodes(FOUR)
    for name in ERRORS_FIRST:
        assert _defs_named(nodes[name], "exit_code") == [], "%s still has `def exit_code`" % name
    assert len(_defs_named(nodes["CompanyChangelog"], "exit_code")) == 1
    prop = vars(foundry.CompanyChangelog)["exit_code"]
    assert isinstance(prop, property)
    assert prop.fget is not _exit_helper()


def test_b4_changelog_exit_code_behavior_unchanged():
    errs = _company("CompanyChangelog", (_leaf_changelog("a"),), (), (("e", "m"),))
    empty = _company("CompanyChangelog", (), ("x",), ())
    no_entries = _company("CompanyChangelog", (_leaf_changelog("a", 0),), (), ())
    ok = _company("CompanyChangelog", (_leaf_changelog("a", 2),), (), ())
    assert no_entries.total_entries == 0 and ok.total_entries == 2
    assert [errs.exit_code, empty.exit_code, no_entries.exit_code, ok.exit_code] == [1, 2, 1, 0]
    # the zero-entries cell is exactly where Changelog DIFFERS from the shared helper
    assert _exit_helper()(no_entries) == 0 != no_entries.exit_code


# --------------------------------------------------------------------------
# Behavior 5 -- not dataclass fields; plain Assign, not AnnAssign
# --------------------------------------------------------------------------
@pytest.mark.parametrize("cname", FOUR)
def test_b5_fields_unchanged(cname):
    assert [f.name for f in dataclasses.fields(getattr(foundry, cname))] == EXPECTED_FIELDS[cname]


def _assigns(node, name):
    plain = [x for x in node.body if isinstance(x, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == name for t in x.targets)]
    annotated = [x for x in node.body if isinstance(x, ast.AnnAssign)
                 and isinstance(x.target, ast.Name) and x.target.id == name]
    return plain, annotated


def test_b5_class_body_assignments_are_unannotated():
    nodes = _class_nodes(FOUR)
    wanted = [(c, "verdict", "property(_company_info_verdict)") for c in FOUR]
    wanted += [(c, "exit_code", "property(_company_info_exit_code)") for c in ERRORS_FIRST]
    for cname, attr, src in wanted:
        plain, annotated = _assigns(nodes[cname], attr)
        assert annotated == [], "%s.%s must not be an AnnAssign" % (cname, attr)
        assert len(plain) == 1, "%s: expected one `%s = ...` Assign, got %d" % (
            cname, attr, len(plain))
        assert ast.unparse(plain[0].value) == src, ast.unparse(plain[0].value)


# --------------------------------------------------------------------------
# Behavior 6 -- mixin surface and MRO unchanged
# --------------------------------------------------------------------------
def test_b6_mixin_keeps_exactly_three_properties():
    props = sorted(n for n, v in vars(foundry.CompanyRollupCounts).items()
                   if isinstance(v, property))
    assert props == ["n_disabled", "n_errors", "n_products"]


@pytest.mark.parametrize("cname", FOUR)
def test_b6_mro_length_three(cname):
    C = getattr(foundry, cname)
    assert [c.__name__ for c in C.__mro__] == [cname, "CompanyRollupCounts", "object"]


# --------------------------------------------------------------------------
# Behavior 7 -- other roll-ups do not adopt the new helpers
# --------------------------------------------------------------------------
@pytest.mark.parametrize("cname", OTHERS)
def test_b7_other_rollups_do_not_use_the_info_helpers(cname):
    C = getattr(foundry, cname)
    for attr in ("verdict", "exit_code"):
        prop = getattr(C, attr, None)
        assert isinstance(prop, property), "%s.%s should be a property" % (cname, attr)
        assert prop.fget is not _verdict_helper(), "%s.%s" % (cname, attr)
        assert prop.fget is not _exit_helper(), "%s.%s" % (cname, attr)


@pytest.mark.parametrize("cname", SCAN_FIVE)
def test_b7_scan_verdicts_still_use_scan_helper(cname):
    assert vars(getattr(foundry, cname))["verdict"].fget is foundry._company_scan_verdict


# --------------------------------------------------------------------------
# Behavior 8 -- observable output byte-identical; defect twin two-sided
# --------------------------------------------------------------------------
@pytest.mark.parametrize("cname", FOUR)
@pytest.mark.parametrize("scenario,code", SCENARIOS)
def test_b8_verdict_render_and_dict_agree(cname, scenario, code):
    r = _build(cname, scenario)
    token = TOKENS[code]
    assert r.exit_code == code, "%s/%s exit_code %r" % (cname, scenario, r.exit_code)
    assert r.verdict == token
    last = [ln for ln in r.render().splitlines() if ln.strip()][-1]
    assert last.endswith(token), "%s/%s last render line %r" % (cname, scenario, last)
    assert last.strip() == "verdict: %s" % token, last
    assert r.to_dict()["verdict"] == token


def test_b8_defect_twin_value_correct_but_fails_identity():
    """Two-sided proof: an identical-body subclass override returns the right
    token yet FAILS the `fget is` check the shipped four pass."""
    def verdict(self):
        return {0: "OK", 1: "ERRORS", 2: "no enabled products"}[self.exit_code]

    Twin = type("DefectTwin", (foundry.CompanyHistory,), {"verdict": property(verdict)})
    base = _build("CompanyHistory", "errors")
    twin = Twin(**{f.name: getattr(base, f.name) for f in dataclasses.fields(base)})
    assert twin.verdict == "ERRORS" == base.verdict
    assert vars(Twin)["verdict"].fget is not _verdict_helper()
    tree = ast.parse("class X:\n    @property\n    def verdict(self):\n        return 'OK'\n")
    assert _defs_named(tree.body[0], "verdict") == [3]
    assert all(vars(getattr(foundry, c))["verdict"].fget is _verdict_helper() for c in FOUR)


# --------------------------------------------------------------------------
# Behavior 9 -- docs moved; ledger rows present
# --------------------------------------------------------------------------
def test_b9_helpers_have_docs_carrying_the_moved_notes():
    assert (_verdict_helper().__doc__ or "").strip()
    doc = _exit_helper().__doc__ or ""
    flat = " ".join(doc.split())
    for note in ("parse_errors NEVER changes the verdict",
                 "a past BROKEN does not gate",
                 "zero measured timings still exits 0"):
        assert note in flat, "exit helper doc lacks %r" % note


def _ledger():
    idx = (_ROOT / "PLATFORM_ROADMAP.md").read_text(encoding="utf-8")
    arc = (_ROOT / "PLATFORM_ROADMAP_ARCHIVE.md").read_text(encoding="utf-8")
    return idx, arc


def test_b9_ledger_has_566_rows():
    idx, arc = _ledger()
    assert foundry.roadmap_ledger_gaps(idx, arc, (566,)) == []
    assert re.search(r"(?m)^- iter 566 ", idx), "PLATFORM_ROADMAP.md lacks `- iter 566 ` row"
    assert re.search(r"(?m)^- \*\*iter 566 ", arc), "archive lacks `- **iter 566 ` bullet"
    # the oracle itself can fire
    assert foundry.roadmap_ledger_gaps("", "", (566,)) == [566]
