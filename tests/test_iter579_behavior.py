"""Black-box behavior tests for foundry iter 579: the five test-only AST oracles
(`notify_trigger_kinds`, `call_site_count`, `prompt_learnings_constants`,
`tester_disposition_tokens`, `infra_cooldown_owners`) parse a LARGE source at most once
per process through one size-gated, bounded memo (`_oracle_parse` ->
`_oracle_parse_cached`), while small sources bypass it and parse errors propagate
uncached.

Hermetic: foundry.py is read via `pathlib.Path(foundry.__file__)`; every large synthetic
source is built in-memory. No timing assertion, no HEAD-relative diff.
"""
from __future__ import annotations

import ast
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

ORACLES = ("notify_trigger_kinds", "call_site_count", "prompt_learnings_constants",
           "tester_disposition_tokens", "infra_cooldown_owners")


def _src() -> str:
    return pathlib.Path(foundry.__file__).read_text(encoding="utf-8")


def _call(name: str, source: str):
    fn = getattr(foundry, name)
    if name == "call_site_count":
        return fn(source, symbol="run_stage")
    return fn(source)


def _ref_run_stage_calls(tree: ast.AST) -> int:
    n = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            tail = f.id if isinstance(f, ast.Name) else (
                f.attr if isinstance(f, ast.Attribute) else None)
            if tail == "run_stage":
                n += 1
    return n


@pytest.fixture
def clean_memo():
    foundry._oracle_parse_cached.cache_clear()
    yield
    foundry._oracle_parse_cached.cache_clear()


# ---- b1 -----------------------------------------------------------------------------
def test_b1_constants_and_maxsize():
    assert foundry.ORACLE_PARSE_MEMO_MIN_CHARS == 262144
    assert type(foundry.ORACLE_PARSE_MEMO_MIN_CHARS) is int
    assert foundry.ORACLE_PARSE_MEMO_SIZE == 2
    assert type(foundry.ORACLE_PARSE_MEMO_SIZE) is int
    assert foundry._oracle_parse_cached.cache_info().maxsize == 2


# ---- b2 -----------------------------------------------------------------------------
def test_b2_ten_oracle_calls_one_large_parse(clean_memo, monkeypatch):
    S = _src()
    assert len(S) >= foundry.ORACLE_PARSE_MEMO_MIN_CHARS
    real = ast.parse
    large = []

    def counting(source, *a, **k):
        if hasattr(source, "__len__") and len(source) >= foundry.ORACLE_PARSE_MEMO_MIN_CHARS:
            large.append(len(source))
        return real(source, *a, **k)

    monkeypatch.setattr(foundry.ast, "parse", counting)
    for name in ORACLES:
        _call(name, S)
        _call(name, S)
    assert len(large) == 1, large
    assert foundry._oracle_parse_cached.cache_info().hits >= 9


# ---- b3 -----------------------------------------------------------------------------
@pytest.mark.parametrize("name", ORACLES)
def test_b3_miss_equals_hit_equals_reference(clean_memo, name):
    S = _src()
    miss = _call(name, S)
    hit = _call(name, S)
    foundry._oracle_parse_cached.cache_clear()
    again = _call(name, S)
    assert miss == hit == again
    if name == "call_site_count":
        assert miss == _ref_run_stage_calls(ast.parse(S))
        assert miss > 0
    else:
        assert len(miss) > 0


# ---- b4 -----------------------------------------------------------------------------
def test_b4_same_object_and_equal_dump(clean_memo):
    S = _src()
    a = foundry._oracle_parse(S)
    b = foundry._oracle_parse(S)
    assert a is b
    assert isinstance(a, ast.Module)
    assert ast.dump(a) == ast.dump(ast.parse(S))


# ---- b5 -----------------------------------------------------------------------------
def test_b5_oracles_do_not_mutate_shared_tree(clean_memo):
    S = _src()
    fresh = ast.dump(ast.parse(S))
    for name in ORACLES:
        _call(name, S)
    cached = foundry._oracle_parse(S)
    assert foundry._oracle_parse_cached.cache_info().hits >= len(ORACLES)
    assert ast.dump(cached) == fresh


# ---- b6 -----------------------------------------------------------------------------
def test_b6_small_source_bypasses_memo(clean_memo):
    small = "x = 1\n"
    assert len(small) < foundry.ORACLE_PARSE_MEMO_MIN_CHARS
    info0 = foundry._oracle_parse_cached.cache_info()
    t1 = foundry._oracle_parse(small)
    t2 = foundry._oracle_parse(small)
    assert t1 is not t2
    assert ast.dump(t1) == ast.dump(ast.parse(small))
    for name in ORACLES:
        _call(name, small)
        info = foundry._oracle_parse_cached.cache_info()
        assert (info.currsize, info.misses, info.hits) == (
            info0.currsize, info0.misses, info0.hits), name


def test_b6_non_str_bypasses_memo(clean_memo):
    info0 = foundry._oracle_parse_cached.cache_info()
    big_bytes = ("x = 1\n" + "#" * 300000).encode()
    t = foundry._oracle_parse(big_bytes)
    assert isinstance(t, ast.Module)
    assert foundry._oracle_parse_cached.cache_info().currsize == info0.currsize


# ---- b7 -----------------------------------------------------------------------------
BAD = "x = (\n" + "#" * 300000


def test_b7_large_invalid_source_contracts(clean_memo):
    assert len(BAD) >= foundry.ORACLE_PARSE_MEMO_MIN_CHARS
    size0 = foundry._oracle_parse_cached.cache_info().currsize
    assert foundry.call_site_count(BAD, symbol="f") is None
    assert foundry.tester_disposition_tokens(BAD) == ()
    assert foundry.prompt_learnings_constants(BAD) == ()
    assert foundry.infra_cooldown_owners(BAD + "COOLDOWNS") == ()
    with pytest.raises(SyntaxError):
        foundry.notify_trigger_kinds(BAD)
    with pytest.raises(SyntaxError):
        foundry._oracle_parse(BAD)
    with pytest.raises(SyntaxError):
        foundry._oracle_parse(BAD)
    assert foundry._oracle_parse_cached.cache_info().currsize == size0


def test_b7_exception_type_matches_bare_parse(clean_memo):
    for bad in (BAD, "x = (\n"):
        with pytest.raises(SyntaxError) as bare:
            ast.parse(bad)
        with pytest.raises(SyntaxError) as memo:
            foundry._oracle_parse(bad)
        assert type(memo.value) is type(bare.value)


# ---- b8 -----------------------------------------------------------------------------
def test_b8_bound_holds(clean_memo):
    m = foundry.ORACLE_PARSE_MEMO_MIN_CHARS
    sources = ["x = 1\n" + "#" * (m + k) for k in (1, 2, 3)]
    for s in sources:
        assert len(s) >= m
        foundry._oracle_parse(s)
    info = foundry._oracle_parse_cached.cache_info()
    assert info.misses == 3
    assert info.currsize <= 2


# ---- b9 -----------------------------------------------------------------------------
def test_b9_exactly_five_callers():
    S = _src()
    assert foundry.call_site_count(S, symbol="_oracle_parse") == 5
    assert foundry.call_site_count(S, symbol="_oracle_parse_cached") == 1
