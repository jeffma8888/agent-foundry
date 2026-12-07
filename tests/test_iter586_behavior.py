"""iter 586 -- roles/final.md names the gate's REAL ship readers.

The live final gate reads the ACTION token with ``contains`` and hands it to
``ship_decision`` (SHIP / RETRY / REVERT); the ledgers re-read the file with
``parse_ship_action``. Two new pure oracles lock the card prose to the AST of
``run_iteration``'s final gate:

* ``final_gate_ship_readers(source) -> (action_readers, decider)``
* ``ship_reader_card_gaps(card_text, action_readers, decider) -> tuple[str, ...]``

Black-box: drives the public functions and reads the shipped card / docstring.
"""

import ast
import inspect
import pathlib
import re
import subprocess
import textwrap

import pytest

import foundry

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARD = ROOT / "roles" / "final.md"

PRE_SHA = "72659cd"

# Lines 14-21 of roles/final.md at 72659cd (the card BEFORE iter 586), verbatim.
OLD_EXCEPTION_PARAGRAPH = """\
**EXCEPTION for this card -- the `ACTION:` line is VERIFY-FIRST, never write-early.**
Checkpoint your evidence and reasoning as early as you like, but that last line IS the
ship decision: `parse_ship_action` recognises ONLY `PUSHED` and `REVERTED`, so any other
last line (`PENDING`, a placeholder, prose) is unrecognised and the loop REVERTS the
iteration. Run the gate checklist first, then write the `ACTION:` line ONCE, only after
the decision is real -- never as a placeholder you intend to overwrite. Four iterations of
already-green work were lost exactly that way, each killed AFTER its own gates passed
while holding a placeholder verdict.
"""

OLD_CARD = "# ROLE: Final gate\n\nintro line\n\n" + OLD_EXCEPTION_PARAGRAPH + "\n## Next\n"

FOUR_ITERATIONS_SENTENCE = (
    "Four iterations of already-green work were lost exactly that way, each "
    "killed AFTER its own gates passed while holding a placeholder verdict."
)

HEADLINE = (
    "**EXCEPTION for this card -- the `ACTION:` line is VERIFY-FIRST, never write-early.**"
)


def _run_iteration_source():
    return textwrap.dedent(inspect.getsource(foundry.run_iteration))


def _live_card():
    return CARD.read_text(encoding="utf-8")


def _exception_paragraph(text):
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if foundry.WRITE_EARLY_EXCEPTION_ANCHOR in line:
            out = []
            for ln in lines[i:]:
                if not ln.strip():
                    break
                out.append(ln)
            return out
    return None


def _card(paragraph):
    return "# ROLE\n\nintro\n\n" + paragraph + "\n\n## Other\n`parse_ship_action` the loop gate.\n"


# ---------------------------------------------------------------- B1 oracle reader


def test_b1_live_run_iteration_readers():
    assert foundry.final_gate_ship_readers(_run_iteration_source()) == (
        ("contains",),
        "ship_decision",
    )


def test_b1_readers_sorted_dedup_and_nested_calls():
    src = "action = zed(a(x)) or a(y) or mid(z)\ndecision = d(action)\n"
    assert foundry.final_gate_ship_readers(src) == (("a", "mid", "zed"), "d")


def test_b1_decider_is_outer_call_name():
    src = "action = f(x)\ndecision = outer(inner(action), more(1))\n"
    assert foundry.final_gate_ship_readers(src) == (("f",), "outer")


def test_b1_decider_skips_non_call_assignment():
    src = "decision = placeholder\ndecision = real(x)\n"
    assert foundry.final_gate_ship_readers(src) == ((), "real")


def test_b1_decider_skips_attribute_func():
    src = "decision = mod.d(x)\n"
    assert foundry.final_gate_ship_readers(src) == ((), None)


def test_b1_first_decider_wins():
    src = "decision = first(x)\ndecision = second(y)\n"
    assert foundry.final_gate_ship_readers(src)[1] == "first"


def test_b1_indented_source_is_dedented():
    src = "    action = f(x)\n    decision = d(action)\n"
    assert foundry.final_gate_ship_readers(src) == (("f",), "d")


def test_b1_inside_function_body():
    src = textwrap.dedent(
        """\
        def gate(final):
            other = q(final)
            action = contains(final, "ACTION: PUSHED")
            decision = ship_decision(action=action)
            return decision
        """
    )
    assert foundry.final_gate_ship_readers(src) == (("contains",), "ship_decision")


def test_b1_missing_pieces():
    assert foundry.final_gate_ship_readers("x = 1\n") == ((), None)
    assert foundry.final_gate_ship_readers("action = f(x)\n") == (("f",), None)
    assert foundry.final_gate_ship_readers("decision = d(x)\n") == ((), "d")


# ---------------------------------------------------------------- B2 totality


@pytest.mark.parametrize("bad", [None, 42, b"x", "", "def (:\n  ??", "action = (\n"])
def test_b2_total_on_bad_input(bad):
    assert foundry.final_gate_ship_readers(bad) == ((), None)


def test_b2_or_expression():
    assert foundry.final_gate_ship_readers("action = f(x) or g(y)\n") == (("f", "g"), None)


def test_b2_attribute_callees_not_counted():
    src = "action = self.f(x) or mod.f(x) or h(z)\n"
    assert foundry.final_gate_ship_readers(src) == (("h",), None)


def test_b2_later_action_assignment_ignored():
    src = "action = f(x)\naction = g(y)\n"
    assert foundry.final_gate_ship_readers(src) == (("f",), None)


def test_b2_tuple_target_not_counted():
    assert foundry.final_gate_ship_readers("action, b = f(x)\n") == ((), None)


def test_b2_returns_tuples():
    readers, decider = foundry.final_gate_ship_readers("action = f(x)\n")
    assert isinstance(readers, tuple)
    assert decider is None


# ---------------------------------------------------------------- B3 card gaps

CLEAN_PARA = (
    "**EXCEPTION for this card -- headline.**\n"
    "The gate reads with `contains` and hands it to `ship_decision`.\n"
    "Ledgers use `parse_ship_action` for history."
)


def test_b3_clean_paragraph():
    assert foundry.ship_reader_card_gaps(_card(CLEAN_PARA), ("contains",), "ship_decision") == ()


def test_b3_decider_not_named():
    gaps = foundry.ship_reader_card_gaps(_card(CLEAN_PARA), ("contains",), "zz_decider")
    assert gaps == ("decider not named: zz_decider",)


def test_b3_decider_none_is_not_checked():
    assert foundry.ship_reader_card_gaps(_card(CLEAN_PARA), ("contains",), None) == ()


def test_b3_reader_not_named_each_and_sorted():
    gaps = foundry.ship_reader_card_gaps(
        _card(CLEAN_PARA), ("zeta", "contains", "alpha", "alpha"), "ship_decision"
    )
    assert gaps == ("reader not named: alpha", "reader not named: zeta")


def test_b3_reader_must_be_backticked():
    para = (
        "**EXCEPTION for this card -- headline.**\n"
        "The gate reads with contains and hands it to `ship_decision`."
    )
    assert foundry.ship_reader_card_gaps(_card(para), ("contains",), "ship_decision") == (
        "reader not named: contains",
    )


def test_b3_credits_non_gate_reader_same_sentence():
    para = (
        "**EXCEPTION for this card -- headline.**\n"
        "Uses `contains` and `ship_decision`. Then `parse_ship_action` decides\n"
        "and the LOOP reverts. Other text."
    )
    gaps = foundry.ship_reader_card_gaps(_card(para), ("contains",), "ship_decision")
    assert gaps == ("credits non-gate reader: parse_ship_action",)


def test_b3_non_gate_reader_different_sentence_is_clean():
    para = (
        "**EXCEPTION for this card -- headline.**\n"
        "The gate uses `contains` and `ship_decision`. Ledgers use `parse_ship_action`."
    )
    assert foundry.ship_reader_card_gaps(_card(para), ("contains",), "ship_decision") == ()


def test_b3_whole_word_only():
    para = (
        "**EXCEPTION for this card -- headline.**\n"
        "Uses `contains` and `ship_decision`. The gateway and loopback use `parse_ship_action`."
    )
    assert foundry.ship_reader_card_gaps(_card(para), ("contains",), "ship_decision") == ()


def test_b3_no_credit_gap_when_parse_ship_action_is_a_reader():
    para = (
        "**EXCEPTION for this card -- headline.**\n"
        "The gate uses `parse_ship_action` and `ship_decision`."
    )
    assert (
        foundry.ship_reader_card_gaps(_card(para), ("parse_ship_action",), "ship_decision") == ()
    )


def test_b3_scope_stops_at_first_blank_line():
    # The text after the blank line names parse_ship_action with "loop gate"
    # and lacks contains; it must be ignored.
    assert foundry.ship_reader_card_gaps(_card(CLEAN_PARA), ("contains",), "ship_decision") == ()
    gaps = foundry.ship_reader_card_gaps(_card(CLEAN_PARA), ("other_reader",), "ship_decision")
    assert gaps == ("reader not named: other_reader",)


def test_b3_scope_excludes_text_before_anchor():
    card = "`gate_only_before` here\n" + CLEAN_PARA + "\n"
    gaps = foundry.ship_reader_card_gaps(card, ("gate_only_before",), "ship_decision")
    assert gaps == ("reader not named: gate_only_before",)


@pytest.mark.parametrize("card", [None, 42, b"x", "", "no anchor `contains` `ship_decision`\n"])
def test_b3_paragraph_absent(card):
    assert foundry.ship_reader_card_gaps(card, ("contains",), "ship_decision") == (
        "exception paragraph absent",
    )


# ---------------------------------------------------------------- B4 live card clean


def test_b4_live_card_clean():
    readers, decider = foundry.final_gate_ship_readers(_run_iteration_source())
    assert foundry.ship_reader_card_gaps(_live_card(), readers, decider) == ()


# ---------------------------------------------------------------- B5 two-sided


def test_b5_pre_change_card_has_exact_gaps():
    readers, decider = foundry.final_gate_ship_readers(_run_iteration_source())
    assert foundry.ship_reader_card_gaps(OLD_CARD, readers, decider) == (
        "credits non-gate reader: parse_ship_action",
        "decider not named: ship_decision",
        "reader not named: contains",
    )


def test_b5_constant_matches_history_when_available():
    try:
        proc = subprocess.run(
            ["git", "show", PRE_SHA + ":roles/final.md"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        pytest.skip("git unavailable")
    if proc.returncode != 0:
        pytest.skip("pre-change sha not in this clone")
    old_lines = proc.stdout.splitlines()[13:21]
    assert old_lines == OLD_EXCEPTION_PARAGRAPH.splitlines()


# ---------------------------------------------------------------- B6 flip


def test_b6_flip_on_reroute():
    card = _live_card()
    gaps = foundry.ship_reader_card_gaps(card, ("parse_ship_action",), "ship_decision")
    assert "credits non-gate reader: parse_ship_action" not in gaps
    gaps2 = foundry.ship_reader_card_gaps(card, ("contains",), "other_decider")
    assert "decider not named: other_decider" in gaps2


# ---------------------------------------------------------------- B7 card content


def test_b7_headline_first_and_unchanged():
    para = _exception_paragraph(_live_card())
    assert para is not None
    assert para[0] == HEADLINE


def test_b7_paragraph_names_all_three():
    text = "\n".join(_exception_paragraph(_live_card()))
    for name in ("`contains`", "`ship_decision`", "`parse_ship_action`"):
        assert name in text


def test_b7_retry_and_no_ship_words():
    text = "\n".join(_exception_paragraph(_live_card()))
    assert re.search(r"\bRETRY\b|\bretry\b", text)
    assert "no-ship" in text


def test_b7_imperative_preserved():
    text = "\n".join(_exception_paragraph(_live_card()))
    for word in ("PENDING", "placeholder", "LAST non-empty line", "ONCE"):
        assert word in text, word
    normalized = " ".join(text.split())
    assert FOUR_ITERATIONS_SENTENCE in normalized


def test_b7_card_ascii_only():
    assert _live_card().isascii()


def test_b7_old_wrong_sentence_removed():
    normalized = " ".join("\n".join(_exception_paragraph(_live_card())).split())
    assert "recognises ONLY `PUSHED` and `REVERTED`" not in normalized


# ---------------------------------------------------------------- B8 docstring + comment


def test_b8_ship_decision_docstring():
    doc = inspect.getdoc(foundry.ship_decision)
    assert doc
    assert "`parse_ship_action`'s output" not in doc
    assert "contains" in doc


def _sentinel_comment_block():
    lines = (ROOT / "foundry.py").read_text(encoding="utf-8").splitlines()
    idx = [i for i, ln in enumerate(lines) if ln.startswith("SENTINEL_VERDICT_CARDS")]
    assert len(idx) == 1
    block = []
    j = idx[0] - 1
    while j >= 0 and lines[j].lstrip().startswith("#"):
        block.insert(0, lines[j])
        j -= 1
    return "\n".join(block)


def test_b8_sentinel_comment_mentions_revert_and_retry():
    block = _sentinel_comment_block()
    assert block
    assert "REVERT" in block
    assert "RETRY" in block


def test_b8_sentinel_value_unchanged():
    assert foundry.SENTINEL_VERDICT_CARDS == ("final.md", "tester.md")


# ---------------------------------------------------------------- B9 dormant + neutral

NEW_FUNCS = ("final_gate_ship_readers", "ship_reader_card_gaps")


@pytest.mark.parametrize("fname", ["foundry.py", "dispatcher.py"])
def test_b9_no_call_sites(fname):
    tree = ast.parse((ROOT / fname).read_text(encoding="utf-8"))
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", None)
            if name in NEW_FUNCS:
                hits.append((name, node.lineno))
    assert hits == []


def test_b9_new_functions_are_module_level_with_docstrings():
    tree = ast.parse((ROOT / "foundry.py").read_text(encoding="utf-8"))
    tops = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    for name in NEW_FUNCS:
        assert name in tops, name
        assert ast.get_docstring(tops[name]), name


def _code_dump(source, name):
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            body = list(node.body)
            if (
                body
                and isinstance(body[0], ast.Expr)
                and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)
            ):
                body = body[1:]
            node.body = body
            return ast.dump(node)
    return None


def _git(*args):
    try:
        proc = subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=60
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None


@pytest.mark.parametrize("name", ["ship_decision", "run_iteration", "parse_ship_action"])
def test_b9_gate_code_unchanged_vs_pre_change(name):
    # Only meaningful while this iteration's change is uncommitted or is the
    # single commit on top of PRE_SHA; later iterations may legitimately edit
    # these functions, so skip then (no H1 time bomb).
    pre_full = _git("rev-parse", "--verify", PRE_SHA + "^{commit}")
    if not pre_full:
        pytest.skip("pre-change sha not in this clone")
    pre_full = pre_full.strip()
    head = (_git("rev-parse", "HEAD") or "").strip()
    parent = (_git("rev-parse", "--verify", "HEAD~1") or "").strip()
    if pre_full not in (head, parent):
        pytest.skip("HEAD has moved past iter 586's own commit")
    old_src = _git("show", PRE_SHA + ":foundry.py")
    if old_src is None:
        pytest.skip("cannot read pre-change foundry.py")
    new_src = (ROOT / "foundry.py").read_text(encoding="utf-8")
    old_dump = _code_dump(old_src, name)
    assert old_dump is not None
    assert _code_dump(new_src, name) == old_dump
