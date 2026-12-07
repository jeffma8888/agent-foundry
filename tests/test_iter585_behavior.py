"""iter 585 -- seven old test files route their foundry.py parses through
iter 579's ``foundry._oracle_parse`` memo instead of a bare ``ast.parse``.

Black-box census over the TEST files' own source (never foundry.py, so the
census adds zero full-file parses). Each small test file is parsed fresh
with a bare ``ast.parse``.
"""

import ast
import pathlib

import pytest

TESTS_DIR = pathlib.Path(__file__).resolve().parent

# behavior 2: exact number of bare ``ast.parse(...)`` Call nodes per file.
BARE_EXPECTED = {
    "test_iter514_behavior.py": 0,
    "test_iter165_behavior.py": 0,
    "test_iter208_behavior.py": 0,
    "test_iter201_behavior.py": 0,
    "test_iter189_behavior.py": 1,
    "test_iter568_behavior.py": 1,
    "test_iter325_behavior.py": 0,
}

# behavior 3: minimum number of ``<x>._oracle_parse(...)`` Call nodes per file.
MEMO_MIN = {
    "test_iter514_behavior.py": 1,
    "test_iter165_behavior.py": 1,
    "test_iter208_behavior.py": 1,
    "test_iter201_behavior.py": 2,
    "test_iter189_behavior.py": 5,
    "test_iter568_behavior.py": 3,
    "test_iter325_behavior.py": 2,
}


def _is_bare_ast_parse(call):
    f = call.func
    return (
        isinstance(f, ast.Attribute)
        and f.attr == "parse"
        and isinstance(f.value, ast.Name)
        and f.value.id == "ast"
    )


def _is_memo_call(call):
    f = call.func
    return isinstance(f, ast.Attribute) and f.attr == "_oracle_parse"


def census(source):
    """Return (bare ast.parse count, _oracle_parse attribute-call count)."""
    tree = ast.parse(source)
    bare = memo = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if _is_bare_ast_parse(node):
                bare += 1
            if _is_memo_call(node):
                memo += 1
    return bare, memo


def census_violations(name, source):
    """Return a list of human-readable violations naming ``name``."""
    bare, memo = census(source)
    out = []
    if bare != BARE_EXPECTED[name]:
        out.append(f"{name}: bare ast.parse calls {bare} != {BARE_EXPECTED[name]}")
    if memo < MEMO_MIN[name]:
        out.append(f"{name}: _oracle_parse calls {memo} < {MEMO_MIN[name]}")
    return out


def _read(name):
    return (TESTS_DIR / name).read_text(encoding="utf-8")


def test_targets_cover_exactly_seven_files():
    assert set(BARE_EXPECTED) == set(MEMO_MIN)
    assert len(BARE_EXPECTED) == 7
    for name in BARE_EXPECTED:
        assert (TESTS_DIR / name).is_file(), name


def test_memo_minimums_total_fifteen():
    assert sum(MEMO_MIN.values()) == 15


@pytest.mark.parametrize("name", sorted(BARE_EXPECTED))
def test_b2_bare_ast_parse_census(name):
    bare, _ = census(_read(name))
    assert bare == BARE_EXPECTED[name], (name, bare)


@pytest.mark.parametrize("name", sorted(MEMO_MIN))
def test_b3_oracle_parse_census(name):
    _, memo = census(_read(name))
    assert memo >= MEMO_MIN[name], (name, memo)


def test_b3_total_oracle_parse_calls_at_least_fifteen():
    total = sum(census(_read(n))[1] for n in MEMO_MIN)
    assert total >= 15, total


def test_b1_survivors_are_the_small_sources():
    """189's survivor parses a synthetic snippet; 568's parses getsource()."""
    for name, needle in (
        ("test_iter189_behavior.py", None),
        ("test_iter568_behavior.py", "getsource"),
    ):
        src = _read(name)
        tree = ast.parse(src)
        survivors = [
            n for n in ast.walk(tree)
            if isinstance(n, ast.Call) and _is_bare_ast_parse(n)
        ]
        assert len(survivors) == 1, name
        call = survivors[0]
        arg_src = ast.get_source_segment(src, call.args[0]) or ""
        assert "FOUNDRY_SRC" not in arg_src, (name, arg_src)
        if needle:
            # the survivor's enclosing function feeds it inspect.getsource()
            funcs = [
                f for f in ast.walk(tree)
                if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
                and f.lineno <= call.lineno <= f.end_lineno
            ]
            assert funcs, name
            inner = min(funcs, key=lambda f: f.end_lineno - f.lineno)
            assert needle in (ast.get_source_segment(src, inner) or ""), name
        else:
            # synthetic literal: a string constant, not foundry.py text
            assert isinstance(survivors[0].args[0], ast.Constant), (name, arg_src)


def test_b1_iter514_imports_foundry():
    tree = ast.parse(_read("test_iter514_behavior.py"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
    assert "foundry" in names


@pytest.mark.parametrize("name", sorted(BARE_EXPECTED))
def test_census_clean_on_real_files(name):
    assert census_violations(name, _read(name)) == []


def _revert_one_swap(src):
    """Put ONE ``foundry._oracle_parse(`` call site back to ``ast.parse(``."""
    for token in ("foundry._oracle_parse(",):
        if token in src:
            return src.replace(token, "ast.parse(", 1)
    # fall back to any attribute spelling
    idx = src.index("._oracle_parse(")
    start = idx
    while start > 0 and (src[start - 1].isalnum() or src[start - 1] == "_"):
        start -= 1
    return src[:start] + "ast.parse(" + src[idx + len("._oracle_parse("):]


@pytest.mark.parametrize("name", sorted(BARE_EXPECTED))
def test_b5_negative_control_reverted_swap_is_named(name):
    src = _read(name)
    mutated = _revert_one_swap(src)
    assert mutated != src
    violations = census_violations(name, mutated)
    assert violations, name
    assert all(name in v for v in violations), violations
    assert any("bare ast.parse" in v for v in violations), violations


def test_b5_negative_control_dropped_memo_call_is_named():
    name = "test_iter201_behavior.py"
    src = _read(name)
    # remove every memo call spelling: replace with a plain call to compile()
    mutated = src.replace("_oracle_parse(", "_not_the_memo(")
    violations = census_violations(name, mutated)
    assert any("_oracle_parse calls" in v and name in v for v in violations), violations


def test_census_helper_on_fixture():
    assert census("import ast\nast.parse('x')\nfoundry._oracle_parse(s)\n") == (1, 1)
    assert census("parse('x')\nmod.ast.parse('y')\n") == (0, 0)
    assert census("") == (0, 0)
