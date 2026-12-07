"""iter 584 -- item (q): the four scan-family Company* roll-ups share ONE
module-level implementation of each count property.

Black-box: drives the public module surface (class dicts, module callables,
summarize_* factories, render/to_dict/exit_code/verdict) and a pre-change
module loaded from a FIXED historical sha. Every fixture is built in memory;
nothing is read from the ambient products/ tree (08-11 rule).
"""
import importlib.util
import pathlib
import subprocess
import sys
import types

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

PRE_SHA = "576f88c"  # fixed pre-change commit named by the spec (never HEAD)
CLASSES = ("CompanyWeakTests", "CompanyConstantAsserts",
           "CompanySkippedTests", "CompanyTestQuality")
SHARED3 = ("files_scanned", "total_findings", "n_flagged")
FOUR = SHARED3 + ("total_parse_errors",)
FN = {n: "_company_scan_" + n for n in FOUR}


def _ns(**kw):
    return types.SimpleNamespace(**kw)


# --------------------------------------------------------------------------
# pre-change module, loaded from git history into a private module object
# --------------------------------------------------------------------------
_OLD = {}


def _old_module():
    if "m" in _OLD:
        return _OLD["m"]
    try:
        src = subprocess.run(
            ["git", "show", f"{PRE_SHA}:foundry.py"], cwd=str(ROOT),
            capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:  # pragma: no cover
        pytest.skip(f"git unavailable: {e}")
    if src.returncode != 0:
        pytest.skip(f"pre-change sha {PRE_SHA} not in this clone's history")
    name = "_foundry_pre_iter584"
    spec = importlib.util.spec_from_loader(name, loader=None)
    mod = importlib.util.module_from_spec(spec)
    mod.__file__ = str(ROOT / "foundry.py")
    sys.modules[name] = mod
    exec(compile(src.stdout, str(ROOT / "foundry.py"), "exec"), mod.__dict__)
    _OLD["m"] = mod
    return mod


# --------------------------------------------------------------------------
# B1 -- four module-level callables returning int
# --------------------------------------------------------------------------
@pytest.mark.parametrize("name", FOUR)
def test_b1_module_level_callables_exist_and_return_int(name):
    fn = getattr(foundry, FN[name], None)
    assert callable(fn), f"foundry.{FN[name]} must be a module-level callable"
    a = _ns(files_scanned=1, total_findings=1, parse_errors=("e",),
            total_parse_errors=1)
    out = fn(_ns(products=(a,)))
    assert type(out) is int and out == 1


# --------------------------------------------------------------------------
# B2/B3 -- property objects wired to the shared functions
# --------------------------------------------------------------------------
@pytest.mark.parametrize("cname", CLASSES)
@pytest.mark.parametrize("name", SHARED3)
def test_b2_shared_properties_fget_is_module_fn(cname, name):
    C = getattr(foundry, cname)
    prop = vars(C).get(name)
    assert isinstance(prop, property), f"{cname}.{name} must be a property in the class dict"
    assert prop.fget is getattr(foundry, FN[name])


@pytest.mark.parametrize("cname", CLASSES[:3])
def test_b3_parse_errors_fget_is_module_fn(cname):
    prop = vars(getattr(foundry, cname)).get("total_parse_errors")
    assert isinstance(prop, property)
    assert prop.fget is foundry._company_scan_total_parse_errors


# --------------------------------------------------------------------------
# B4 -- CompanyTestQuality.total_parse_errors keeps its own body (outlier)
# --------------------------------------------------------------------------
def test_b4_test_quality_parse_errors_is_own_sum():
    prop = vars(foundry.CompanyTestQuality).get("total_parse_errors")
    assert isinstance(prop, property)
    assert prop.fget is not foundry._company_scan_total_parse_errors
    a = _ns(total_parse_errors=2, parse_errors=())
    b = _ns(total_parse_errors=3, parse_errors=("x",))
    assert prop.fget(_ns(products=(a, b))) == 5
    # the shared fn would count len(parse_errors) instead -> 1, proving divergence
    assert foundry._company_scan_total_parse_errors(_ns(products=(a, b))) == 1


# --------------------------------------------------------------------------
# B5/B6 -- direct calls on duck-typed roll-ups
# --------------------------------------------------------------------------
def _ab(a_parse=()):
    a = _ns(files_scanned=3, total_findings=0, parse_errors=a_parse)
    b = _ns(files_scanned=4, total_findings=2, parse_errors=("x",))
    return _ns(products=(a, b))


def test_b5_direct_values():
    r = _ab()
    assert foundry._company_scan_files_scanned(r) == 7
    assert foundry._company_scan_total_findings(r) == 2
    assert foundry._company_scan_n_flagged(r) == 1
    assert foundry._company_scan_total_parse_errors(r) == 1


def test_b5_parse_errors_alone_flags_a_product():
    r = _ab(a_parse=("y",))
    assert foundry._company_scan_n_flagged(r) == 2
    assert foundry._company_scan_total_parse_errors(r) == 2


def test_b5_accepts_any_products_iterable():
    r = _ab()
    gen_r = _ns(products=list(r.products))
    assert foundry._company_scan_files_scanned(gen_r) == 7


@pytest.mark.parametrize("name", FOUR)
def test_b6_empty_rollup_is_zero(name):
    out = getattr(foundry, FN[name])(_ns(products=()))
    assert out == 0 and type(out) is int


# --------------------------------------------------------------------------
# B7 -- golden preservation vs the fixed pre-change module
# --------------------------------------------------------------------------
LEAF = {"CompanyWeakTests": "summarize_weak_tests",
        "CompanyConstantAsserts": "summarize_constant_asserts",
        "CompanySkippedTests": "summarize_skipped_tests"}
ROLLUP = {"CompanyWeakTests": "summarize_company_weak_tests",
          "CompanyConstantAsserts": "summarize_company_constant_asserts",
          "CompanySkippedTests": "summarize_company_skipped_tests",
          "CompanyTestQuality": "summarize_company_test_quality"}


def _leaf(mod, fname, product, files, findings=(), parse=()):
    return getattr(mod, fname)(product=product, files_scanned=files,
                               findings=findings, parse_errors=parse)


def _products(mod, cname):
    """Same fixture for both modules: clean, findings-only, parse-only, zero-file."""
    rows = (
        ("alpha", 3, (), ()),
        ("beta", 4, (("t.py", "test_a"), ("t.py", "test_b")), ()),
        ("gamma", 2, (), (("bad.py", "SyntaxError: x"),)),
        ("delta", 0, (), ()),
    )
    if cname in LEAF:
        return tuple(_leaf(mod, LEAF[cname], *r) for r in rows)
    out = []
    for i, (p, n, fnd, prs) in enumerate(rows):
        lenses = []
        for j, f in enumerate(("summarize_weak_tests", "summarize_constant_asserts",
                               "summarize_skipped_tests")):
            own = (i + j) % 2 == 0
            lenses.append(_leaf(mod, f, p, n, fnd if own else (), prs if own else ()))
        out.append(mod.summarize_test_quality(
            product=p, weak=lenses[0], constant=lenses[1], skipped=lenses[2]))
    return tuple(out)


SCENARIOS = {
    "all": (slice(None), (), ()),
    "clean_only": (slice(0, 1), (), ()),
    "empty": (slice(0, 0), (), ()),
    "with_disabled_errors": (slice(1, 3), ("off",), (("broken", "bad config"),)),
}


def _snapshot(obj):
    return (obj.render(), obj.to_dict(), obj.exit_code, obj.verdict,
            tuple(getattr(obj, n) for n in FOUR))


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
@pytest.mark.parametrize("cname", CLASSES)
def test_b7_golden_matches_pre_change_module(cname, scenario):
    old = _old_module()
    sl, disabled, errors = SCENARIOS[scenario]
    snaps = []
    for mod in (foundry, old):
        inst = getattr(mod, ROLLUP[cname])(
            dispatch_path="/tmp/d.json", products=_products(mod, cname)[sl],
            disabled=disabled, errors=errors)
        assert type(inst).__name__ == cname
        snaps.append(_snapshot(inst))
    assert snaps[0] == snaps[1]


def test_b7_fixture_is_not_trivial():
    inst = foundry.summarize_company_weak_tests(
        dispatch_path="/tmp/d.json", products=_products(foundry, "CompanyWeakTests"),
        disabled=(), errors=())
    assert (inst.files_scanned, inst.total_findings, inst.n_flagged,
            inst.total_parse_errors) == (9, 2, 2, 1)
    tq = foundry.summarize_company_test_quality(
        dispatch_path="/tmp/d.json", products=_products(foundry, "CompanyTestQuality"),
        disabled=(), errors=())
    assert tq.n_flagged >= 2 and tq.total_parse_errors >= 1


# --------------------------------------------------------------------------
# B8 -- the category-weighted semantic note survives
# --------------------------------------------------------------------------
def _flat(s):
    return " ".join((s or "").split())


def test_b8_category_weighted_note_survives():
    docs = _flat(foundry.CompanyTestQuality.__doc__) + " || " + \
        _flat(foundry._company_scan_total_findings.__doc__)
    assert "category-weighted" in docs
    assert "NOT a de-duplicated" in docs


# --------------------------------------------------------------------------
# B9 -- mixin property set and MRO lengths unchanged from the pre-change module
# --------------------------------------------------------------------------
def _prop_names(C):
    return sorted(k for k, v in vars(C).items() if isinstance(v, property))


def test_b9_rollup_counts_mixin_unchanged():
    old = _old_module()
    assert _prop_names(foundry.CompanyRollupCounts) == _prop_names(old.CompanyRollupCounts)
    assert _prop_names(foundry.CompanyRollupCounts), "mixin must still declare properties"


@pytest.mark.parametrize("cname", CLASSES)
def test_b9_mro_length_unchanged(cname):
    old = _old_module()
    assert len(getattr(foundry, cname).__mro__) == len(getattr(old, cname).__mro__)


@pytest.mark.parametrize("cname", CLASSES)
def test_b9_class_property_set_unchanged(cname):
    old = _old_module()
    assert _prop_names(getattr(foundry, cname)) == _prop_names(getattr(old, cname))


# --------------------------------------------------------------------------
# B10 -- importability
# --------------------------------------------------------------------------
def test_b10_foundry_and_dispatcher_import():
    r = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"],
                       cwd=str(ROOT), capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
