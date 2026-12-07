"""Black-box behaviour tests for iter 568 -- ARCHITECTURE.md documents the
`notify_cmd` pager, and two dormant pure functions keep that doc honest:
`foundry.notify_trigger_kinds(source)` derives the pager trigger kinds from
`_notify_human_hold(...)` call sites via `ast`, and
`foundry.notify_doc_gaps(arch_text, kinds)` reports kinds the
"Human escalation" bullet does not name.

ISOLATION CONTRACT (HONORED): written ONLY from the iter-568 PM spec's Expected
Behaviors (1-8), the conventions under `tests/` and the product's OBSERVABLE
behaviour (public functions on synthetic inputs, plus the tracked
foundry.py / dispatcher.py / ARCHITECTURE.md texts the spec names). The
engineer's / reviewer's notes and `git diff` were NOT read. Function source is
opened only via `inspect.getsource` for EB5/EB7, which are structural claims.

No gitignored state, no git, no network, no commit sha or line number pinned.
"""
import ast
import inspect
import pathlib
import subprocess
import sys

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))
import foundry  # noqa: E402

FOUNDRY_SRC = (_ROOT / "foundry.py").read_text(encoding="utf-8")
DISPATCHER_SRC = (_ROOT / "dispatcher.py").read_text(encoding="utf-8")
ARCH = (_ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")

BULLET_HEAD = "- **Human escalation (`notify_cmd`).**"

kinds_of = getattr(foundry, "notify_trigger_kinds", None)
gaps_of = getattr(foundry, "notify_doc_gaps", None)


def _section(text):
    """Independent reading of the EB3 section rule (test-side oracle)."""
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("- **Human escalation"):
            out = [ln]
            for nxt in lines[i + 1:]:
                if nxt.startswith("- **") or nxt.startswith("#"):
                    break
                out.append(nxt)
            return "\n".join(out)
    return None


# ---------------------------------------------------------------- EB1/EB2
def test_eb1_functions_exist_and_are_module_level():
    assert callable(kinds_of), "foundry.notify_trigger_kinds missing"
    assert callable(gaps_of), "foundry.notify_doc_gaps missing"
    tree = foundry._oracle_parse(FOUNDRY_SRC)
    top = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    assert {"notify_trigger_kinds", "notify_doc_gaps"} <= top


def test_eb2_spec_example_literal_and_module_name():
    src = 'X = "pg"\nf(1)\n_notify_human_hold(c, X, "d")\n_notify_human_hold(c, "hotfix", "d")\n'
    assert kinds_of(src) == ["pg", "hotfix"]


def test_eb2_unbound_name_is_question_mark():
    assert kinds_of('_notify_human_hold(c, k, "d")\n') == ["?"]


def test_eb2_no_call_returns_empty():
    assert kinds_of("x = 1\nprint(x)\n") == []
    assert kinds_of("") == []


def test_eb1_def_is_not_counted():
    src = (
        "def _notify_human_hold(cfg, kind, detail):\n"
        "    return None\n"
    )
    assert kinds_of(src) == []
    src2 = src + '_notify_human_hold(c, "auth", "d")\n'
    assert kinds_of(src2) == ["auth"]


def test_eb1_attribute_callee_and_kind_keyword():
    src = (
        'foundry._notify_human_hold(c, "a1", "d")\n'
        '_notify_human_hold(c, kind="kw", detail="d")\n'
        'obj.inner._notify_human_hold(cfg=c, kind="deep", detail="x")\n'
    )
    assert kinds_of(src) == ["a1", "kw", "deep"]


def test_eb1_other_callees_ignored():
    src = (
        '_notify_human_hold_x(c, "no", "d")\n'
        'notify_human_hold(c, "no2", "d")\n'
        'obj.notify(c, "no3", "d")\n'
        '_notify_human_hold(c, "yes", "d")\n'
    )
    assert kinds_of(src) == ["yes"]


def test_eb1_source_order_and_duplicates_kept():
    src = (
        "def a():\n"
        '    _notify_human_hold(c, "z", "d")\n'
        "def b():\n"
        '    _notify_human_hold(c, "a", "d")\n'
        '    _notify_human_hold(c, "z", "d")\n'
    )
    assert kinds_of(src) == ["z", "a", "z"]


def test_eb2_fstring_and_other_exprs_are_question_mark():
    src = (
        'k = "bound"\n'
        '_notify_human_hold(c, f"x{k}", "d")\n'
        '_notify_human_hold(c, obj.kind, "d")\n'
        '_notify_human_hold(c, 3, "d")\n'
        '_notify_human_hold(c, k, "d")\n'
    )
    assert kinds_of(src) == ["?", "?", "?", "bound"]


def test_eb2_function_local_binding_does_not_resolve():
    # only MODULE-level NAME = "<str>" resolves
    src = (
        "def f():\n"
        '    loc = "local"\n'
        '    _notify_human_hold(c, loc, "d")\n'
    )
    assert kinds_of(src) == ["?"]


def test_eb2_module_name_bound_to_non_string_is_question_mark():
    src = 'N = 5\n_notify_human_hold(c, N, "d")\n'
    assert kinds_of(src) == ["?"]


def test_eb1_pure_does_not_mutate_or_execute():
    # the source is parsed, never executed: a raise at module level is harmless
    src = 'raise SystemExit(9)\n_notify_human_hold(c, "p", "d")\n'
    assert kinds_of(src) == ["p"]
    assert kinds_of(src) == kinds_of(src)


# ---------------------------------------------------------------- EB3
SYN = (
    "# Doc\n"
    "- **Other.** mentions `ghost`\n"
    "- **Human escalation (`notify_cmd`).** pages on `auth` and\n"
    "  `hotfix` triggers.\n"
    "- **Next.** mentions `budget`\n"
    "## after\n"
    "`late`\n"
)


def test_eb3_documented_kinds_have_no_gap():
    assert gaps_of(SYN, ["auth", "hotfix"]) == []


def test_eb3_section_ends_at_next_bullet():
    # `budget` and `ghost` appear in the doc but OUTSIDE the section
    assert gaps_of(SYN, ["budget", "auth", "ghost"]) == ["budget", "ghost"]


def test_eb3_section_ends_at_heading():
    text = (
        "- **Human escalation.** `auth`\n"
        "continued `hotfix`\n"
        "# heading\n"
        "`late`\n"
    )
    assert gaps_of(text, ["late", "hotfix"]) == ["late"]


def test_eb3_section_runs_to_end_of_text():
    text = "- **Human escalation.** `auth`\nmore\n`tail`\n"
    assert gaps_of(text, ["tail", "auth"]) == []


def test_eb3_backticked_form_required():
    text = "- **Human escalation.** pages on auth (no backticks)\n"
    assert gaps_of(text, ["auth"]) == ["auth"]


def test_eb3_question_mark_always_gap():
    text = "- **Human escalation.** `?` `auth`\n"
    assert gaps_of(text, ["?", "auth"]) == ["?"]


def test_eb3_no_section_every_distinct_kind_is_gap():
    text = "# nothing\n- **Other.** `auth` `hotfix`\n"
    assert gaps_of(text, ["hotfix", "auth", "hotfix"]) == ["auth", "hotfix"]


def test_eb3_empty_kinds_empty_result():
    assert gaps_of(SYN, []) == []
    assert gaps_of("", []) == []


def test_eb3_sorted_and_deduplicated():
    text = "- **Human escalation.** `auth`\n"
    assert gaps_of(text, ["zz", "bb", "zz", "auth", "bb"]) == ["bb", "zz"]


def test_eb3_first_section_only():
    text = (
        "- **Human escalation one.** `auth`\n"
        "- **Human escalation two.** `hotfix`\n"
    )
    assert gaps_of(text, ["auth", "hotfix"]) == ["hotfix"]


def test_eb3_accepts_generic_iterable_kinds():
    text = "- **Human escalation.** `auth`\n"
    assert gaps_of(text, ("auth", "x")) == ["x"]


# ---------------------------------------------------------------- EB4
def test_eb4_shipped_tree_trigger_kinds():
    kinds = kinds_of(FOUNDRY_SRC) + kinds_of(DISPATCHER_SRC)
    assert kinds == ["hotfix", "auth"]
    assert len(kinds) == 2


def test_eb4_shipped_architecture_has_no_gap():
    kinds = kinds_of(FOUNDRY_SRC) + kinds_of(DISPATCHER_SRC)
    assert gaps_of(ARCH, kinds) == []


def test_eb4_agrees_with_independent_ast_count():
    # independent call-site count over the AST (not grep: docstrings mention the call)
    n = 0
    for src in (FOUNDRY_SRC, DISPATCHER_SRC):
        for node in ast.walk(foundry._oracle_parse(src)):
            if isinstance(node, ast.Call):
                f = node.func
                name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", None)
                if name == "_notify_human_hold":
                    n += 1
    assert n == len(kinds_of(FOUNDRY_SRC) + kinds_of(DISPATCHER_SRC)) == 2


# ---------------------------------------------------------------- EB5
def test_eb5_auth_call_site_passes_constant():
    assert foundry.AUTH_HOLD_KIND == "auth"
    src = inspect.getsource(foundry.run_stage)
    calls = [
        n for n in ast.walk(ast.parse(src.lstrip() if src.startswith(" ") else src))
        if isinstance(n, ast.Call)
        and (getattr(n.func, "id", None) == "_notify_human_hold"
             or getattr(n.func, "attr", None) == "_notify_human_hold")
    ]
    assert len(calls) == 1
    call = calls[0]
    arg = call.args[1] if len(call.args) >= 2 else next(
        k.value for k in call.keywords if k.arg == "kind")
    assert isinstance(arg, ast.Name) and arg.id == "AUTH_HOLD_KIND"


def test_eb5_run_stage_resolves_to_auth_via_module_constant():
    # resolved through the module-level AUTH_HOLD_KIND binding of foundry.py
    assert kinds_of(FOUNDRY_SRC).count("auth") == 1


# ---------------------------------------------------------------- EB6
def test_eb6_bullet_present_once():
    assert sum(1 for ln in ARCH.splitlines() if ln.startswith(BULLET_HEAD)) == 1


@pytest.mark.parametrize("token", [
    "`auth`", "`hotfix`", "`run_stage`", "`auth_resume_max`",
    "`HOTFIX_NOTIFY_DETAIL_CHARS`", "`FOUNDRY_HOLD_KIND`", "`FOUNDRY_HOLD_DETAIL`",
    "notify-test", "lint-config", "live-lag", "restart", "30 s",
])
def test_eb6_bullet_states_contract(token):
    sec = _section(ARCH)
    assert sec is not None and sec.startswith(BULLET_HEAD)
    assert token in sec, token


def test_eb6_bullet_mentions_fail_open_and_once():
    sec = _section(ARCH).lower()
    assert "fail-open" in sec or "fail open" in sec
    assert "once" in sec
    assert "+ 1" in sec or "+1" in sec


def test_eb6_line_notifying_no_human_kept():
    assert "notifying no human" in ARCH


def test_eb6_invariant_count_unchanged():
    # VISION fixes five invariants; the new bullet must not inflate the counted list
    names = foundry.architecture_invariant_names(ARCH)
    assert len(names) == 5


# ---------------------------------------------------------------- EB7
def test_eb7_seam_docstring_names_both_triggers():
    doc = inspect.getdoc(foundry._notify_human_hold) or ""
    first = doc.strip().splitlines()[0].lower()
    assert "auth" in first or "hold" in first
    assert "hotfix" in first or "post-release" in first or "postrelease" in first


def test_eb7_productconfig_comment_names_both_triggers():
    src = inspect.getsource(foundry.ProductConfig)
    lines = src.splitlines()
    idx = [i for i, ln in enumerate(lines) if ln.strip().startswith("notify_cmd")]
    assert idx, "notify_cmd field missing"
    i = idx[0]
    # comment block immediately around the field (above lines + same line)
    j = i
    while j > 0 and lines[j - 1].strip().startswith("#"):
        j -= 1
    k = i + 1
    while k < len(lines) and lines[k].strip().startswith("#"):
        k += 1
    blob = "\n".join(lines[j:k]).lower()
    assert "hotfix" in blob or "post-release" in blob
    assert "auth" in blob or "hold" in blob


# ---------------------------------------------------------------- EB8
def test_eb8_extra_kind_caught():
    kinds = kinds_of(FOUNDRY_SRC) + kinds_of(DISPATCHER_SRC)
    assert gaps_of(ARCH, kinds + ["budget"]) == ["budget"]


def test_eb8_bullet_missing_hotfix_caught():
    sec = _section(ARCH)
    stripped = ARCH.replace(sec, sec.replace("`hotfix`", "hotfix"))
    assert stripped != ARCH
    assert gaps_of(stripped, ["hotfix", "auth"]) == ["hotfix"]


def test_eb8_bullet_removed_reports_all():
    sec = _section(ARCH)
    gone = ARCH.replace(sec, "")
    assert gaps_of(gone, ["hotfix", "auth"]) == ["auth", "hotfix"]


# ---------------------------------------------------------------- dormant / import
def test_dormant_zero_call_sites_in_pipeline():
    for name in ("notify_trigger_kinds", "notify_doc_gaps"):
        for src in (FOUNDRY_SRC, DISPATCHER_SRC):
            calls = [
                n for n in ast.walk(foundry._oracle_parse(src))
                if isinstance(n, ast.Call)
                and (getattr(n.func, "id", None) == name
                     or getattr(n.func, "attr", None) == name)
            ]
            assert calls == [], name


def test_import_foundry_and_dispatcher():
    r = subprocess.run(
        [sys.executable, "-c", "import foundry, dispatcher"],
        cwd=str(_ROOT), capture_output=True, text=True, timeout=60,
    )
    assert r.returncode == 0, r.stderr
