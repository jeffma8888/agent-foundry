"""Black-box behaviour tests for iter 567 -- one private ship-sentinel reader,
`foundry._ship_action_remainder(text)`, owns the "last non-empty line starts
with `ACTION:`" rule for `parse_ship_action`, `parse_ship_sha` and
`gather_reverts`' revert-reason extraction, so `foundry reverts` reads the
reason under the same spacing rule that decides the action.

ISOLATION CONTRACT (HONORED): written ONLY from the iter-567 PM spec's Expected
Behaviors (1-10), the conventions under `tests/` (esp. tests/test_iter546 and
tests/test_iter547 for the gather_reverts tmp fixtures) and the product's
OBSERVABLE behaviour (public functions, the `reverts --json` CLI). The
engineer's / reviewer's notes and `git diff` were NOT read. Function source is
opened only via `inspect.getsource` / `ast`, because Behaviors 5 and 10 are
structural claims the spec directs be measured that way.

Fixtures live in tmp_path only; no ambient fleet state, no git, no network.
"""
import ast
import inspect
import json
import pathlib
import random
import subprocess
import sys
import textwrap

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))
import foundry  # noqa: E402

AP = dict(reviewer="VERDICT: APPROVE", tester="RESULT: PASS")


def _rem(text):
    return foundry._ship_action_remainder(text)


# --------------------------------------------------------------------------
# fixture helpers (tmp_path only)
# --------------------------------------------------------------------------
def _cfg(tmp_path, name="fx"):
    wr = tmp_path / "wr"
    state = wr / "state"
    state.mkdir(parents=True, exist_ok=True)
    cfg_path = tmp_path / "config.json"
    cfg_path.write_text(json.dumps({
        "name": name, "repo": "example-repo",
        "allowed_push_repo": "example-repo", "branch": "main",
        "work_root": str(wr),
    }))
    cfg = foundry.load_config(str(cfg_path))
    assert pathlib.Path(cfg.state) == state
    return cfg, str(cfg_path), state


def _iter_dir(state, n, final, body="some detail", reviewer=None,
              tester=None):
    d = state / ("iter-%02d" % n)
    d.mkdir()
    if final is not None:
        (d / "final.md").write_text("# final\n" + body + "\n" + final + "\n")
    if reviewer is not None:
        (d / "reviewer.md").write_text("# Review\nnotes\n" + reviewer + "\n")
    if tester is not None:
        (d / "tester.md").write_text("# Tester\nhonored.\n" + tester + "\n")
    return d


def _only(rs):
    assert rs.total == 1, rs
    assert len(rs.records) == 1
    return rs.records[0]


def _cli_reverts_json(cfg_path):
    r = subprocess.run(
        [sys.executable, str(_ROOT / "foundry.py"), "reverts",
         "--config", cfg_path, "--json"],
        capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


# ==========================================================================
# EB1 -- the helper returns the stripped remainder after ACTION:
# ==========================================================================
class TestEB1Remainder:
    def test_exists_module_level_callable(self):
        assert callable(getattr(foundry, "_ship_action_remainder", None))
        assert foundry._ship_action_remainder.__module__ == foundry.__name__

    @pytest.mark.parametrize("text, want", [
        ("x\nACTION: PUSHED abc123\n\n", "PUSHED abc123"),
        ("  ACTION:  REVERTED  why  \n", "REVERTED  why"),
        ("ACTION:REVERTED", "REVERTED"),
        ("ACTION:", ""),
        ("ACTION: PUSHED abc", "PUSHED abc"),
        ("prose\n\n  \nACTION: REVERTED suite   red \n  \n", "REVERTED suite   red"),
        ("ACTION: PUSHED a\nACTION: REVERTED b", "REVERTED b"),
    ])
    def test_spec_examples(self, text, want):
        assert _rem(text) == want

    def test_defined_above_parse_ship_action(self):
        tree = ast.parse((_ROOT / "foundry.py").read_text())
        names = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
        assert names.count("_ship_action_remainder") == 1
        assert names.index("_ship_action_remainder") < \
            names.index("parse_ship_action")


# ==========================================================================
# EB2 -- None, never raises
# ==========================================================================
class TestEB2NoneCases:
    @pytest.mark.parametrize("text", [
        None, "", "   ", "\n\n \t\n", "just prose\nno sentinel here",
        "ACTION: PUSHED abc\nmore prose",
        "ACTION: REVERTED why\n\nfooter",
        "note ACTION: PUSHED abc",
        "action: PUSHED abc",
        "ACTION PUSHED abc",
    ])
    def test_returns_none(self, text):
        assert _rem(text) is None

    def test_never_raises_on_hostile_input(self):
        rng = random.Random(567)
        alphabet = ["ACTION:", "ACTION", " ", "\t", "\n", "\r\n", "PUSHED",
                    "REVERTED", "abc", "x", ":", "\xa0", "\u2028"]
        for _ in range(3000):
            s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))
            out = _rem(s)
            assert out is None or isinstance(out, str), (s, out)
            if out is not None:
                assert out == out.strip()


# ==========================================================================
# EB3 -- parse_ship_action unchanged
# ==========================================================================
class TestEB3ParseShipAction:
    @pytest.mark.parametrize("text, want", [
        ("ACTION: PUSHED abc", "PUSHED"),
        ("  ACTION:  REVERTED  ", "REVERTED"),
        ("ACTION:REVERTED", "REVERTED"),
        ("ACTION: REVERTED gate failed", "REVERTED"),
        ("x\nACTION: PUSHED abc\n\n", "PUSHED"),
        ("ACTION: MAYBE", None),
        ("ACTION:", None),
        ("", None),
        (None, None),
        ("ACTION: PUSHED abc\nprose", None),
        ("ACTION: pushed abc", None),
        ("note ACTION: PUSHED abc", None),
        ("ACTION: PUSHEDabc", None),
    ])
    def test_spec_examples(self, text, want):
        assert foundry.parse_ship_action(text) == want


# ==========================================================================
# EB4 -- parse_ship_sha unchanged
# ==========================================================================
class TestEB4ParseShipSha:
    @pytest.mark.parametrize("text, want", [
        ("ACTION: PUSHED abc123", "abc123"),
        ("ACTION:   PUSHED   abc123  extra", "abc123"),
        ("ACTION:PUSHED abc123", "abc123"),
        ("x\nACTION: PUSHED abc123\n\n", "abc123"),
        ("ACTION: PUSHED", None),
        ("ACTION: REVERTED abc", None),
        ("", None),
        (None, None),
        ("ACTION: PUSHED abc\nprose", None),
        ("note ACTION: PUSHED abc", None),
    ])
    def test_spec_examples(self, text, want):
        assert foundry.parse_ship_sha(text) == want

    def test_consistent_with_remainder_model(self):
        # Model the documented rule from the spec: the action is the first
        # token of the remainder, the sha its second token on PUSHED.
        rng = random.Random(5670)
        alphabet = ["ACTION:", " ", "  ", "\t", "\n", "PUSHED", "REVERTED",
                    "abc123", "why", "x"]
        for _ in range(3000):
            s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 7)))
            rem = _rem(s)
            toks = rem.split() if rem is not None else []
            act = toks[0] if toks and toks[0] in ("PUSHED", "REVERTED") \
                else None
            sha = toks[1] if act == "PUSHED" and len(toks) > 1 else None
            assert foundry.parse_ship_action(s) == act, repr(s)
            assert foundry.parse_ship_sha(s) == sha, repr(s)


# ==========================================================================
# EB5 -- structural: all three callers route through the helper
# ==========================================================================
def _body_without_docstring(fn):
    src = textwrap.dedent(inspect.getsource(fn))
    node = ast.parse(src).body[0]
    body = node.body
    if body and isinstance(body[0], ast.Expr) and \
            isinstance(getattr(body[0], "value", None), ast.Constant) and \
            isinstance(body[0].value.value, str):
        body = body[1:]
    return src, body


def _calls(body):
    names = set()
    attrs = set()
    for stmt in body:
        for n in ast.walk(stmt):
            if isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name):
                    names.add(n.func.id)
                elif isinstance(n.func, ast.Attribute):
                    attrs.add(n.func.attr)
    return names, attrs


def _str_consts(body):
    out = []
    for stmt in body:
        for n in ast.walk(stmt):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                out.append(n.value)
    return out


class TestEB5Structure:
    @pytest.mark.parametrize("name", ["parse_ship_action", "parse_ship_sha"])
    def test_parsers_call_helper_no_handrolled_scan(self, name):
        src, body = _body_without_docstring(getattr(foundry, name))
        names, attrs = _calls(body)
        assert "_ship_action_remainder" in names
        assert "startswith(prefix)" not in src
        assert "splitlines" not in attrs

    def test_gather_reverts_calls_helper(self):
        _, body = _body_without_docstring(foundry.gather_reverts)
        names, _ = _calls(body)
        assert "_ship_action_remainder" in names
        assert not [c for c in _str_consts(body) if "ACTION: REVERTED" in c]


# ==========================================================================
# EB6 -- non-canonical spacing now yields the reason (lib + CLI)
# ==========================================================================
class TestEB6SpacingReason:
    @pytest.mark.parametrize("final, want", [
        ("ACTION:  REVERTED gate failed", "gate failed"),
        ("ACTION:REVERTED tests red", "tests red"),
        ("ACTION:\tREVERTED\u00a0tab nbsp".replace("\u00a0", " "), "tab nbsp"),
    ])
    def test_gather_reverts_reason(self, tmp_path, final, want):
        cfg, _, state = _cfg(tmp_path)
        _iter_dir(state, 1, final=final, **AP)
        rec = _only(foundry.gather_reverts(cfg))
        assert rec.iteration == 1
        assert rec.reason == want

    def test_cli_json_reports_both(self, tmp_path):
        _, cfg_path, state = _cfg(tmp_path)
        _iter_dir(state, 1, final="ACTION:  REVERTED gate failed", **AP)
        _iter_dir(state, 2, final="ACTION:REVERTED tests red", **AP)
        doc = _cli_reverts_json(cfg_path)
        got = {r["iteration"]: r["reason"] for r in doc["records"]}
        assert got == {1: "gate failed", 2: "tests red"}
        assert doc["total"] == 2


# ==========================================================================
# EB7 -- canonical form byte-identical; bare sentinel keeps the fallback
# ==========================================================================
class TestEB7Canonical:
    def test_internal_whitespace_preserved(self, tmp_path):
        cfg, _, state = _cfg(tmp_path)
        _iter_dir(state, 1, final="ACTION: REVERTED  suite   red ", **AP)
        assert _only(foundry.gather_reverts(cfg)).reason == "suite   red"

    def test_canonical_single_space(self, tmp_path):
        cfg, _, state = _cfg(tmp_path)
        _iter_dir(state, 1, final="ACTION: REVERTED connection stall", **AP)
        rec = _only(foundry.gather_reverts(cfg))
        assert rec.reason == "connection stall"
        assert rec.retry_class == "environmental"

    def test_bare_sentinel_uses_verdict_fallback(self, tmp_path):
        cfg, _, state = _cfg(tmp_path)
        _iter_dir(state, 1, final="ACTION: REVERTED",
                  reviewer="VERDICT: CHANGES_REQUIRED")
        rec = _only(foundry.gather_reverts(cfg))
        assert rec.reason == "reviewer=CHANGES_REQUIRED tester=absent"
        assert rec.retry_class == "review"

    def test_bare_noncanonical_sentinel_also_falls_back(self, tmp_path):
        cfg, _, state = _cfg(tmp_path)
        _iter_dir(state, 1, final="ACTION:REVERTED", **AP)
        rec = _only(foundry.gather_reverts(cfg))
        assert rec.reason == "reviewer=APPROVE tester=PASS"


# ==========================================================================
# EB8 -- skip set and retry_class unchanged
# ==========================================================================
class TestEB8Skips:
    def test_skips_non_reverted(self, tmp_path):
        cfg, _, state = _cfg(tmp_path)
        _iter_dir(state, 1, final="ACTION: PUSHED abc123", **AP)
        _iter_dir(state, 2, final=None, **AP)                       # missing
        _iter_dir(state, 3, final="ACTION: REVERTED x\nprose after", **AP)
        # "unreadable": final.md is a directory (an OSError on read). NOTE:
        # undecodable UTF-8 bytes raise UnicodeDecodeError on HEAD too, so
        # that pre-existing behaviour is deliberately not pinned here.
        (_iter_dir(state, 4, final=None) / "final.md").mkdir()
        _iter_dir(state, 5, final="note ACTION: REVERTED nope", **AP)
        _iter_dir(state, 6, final="ACTION:  REVERTED gate failed", **AP)
        rs = foundry.gather_reverts(cfg)
        assert [r.iteration for r in rs.records] == [6]
        assert rs.total == 1

    def test_retry_class_from_reason(self, tmp_path):
        cfg, _, state = _cfg(tmp_path)
        _iter_dir(state, 1, final="ACTION:  REVERTED gate failed", **AP)
        rec = _only(foundry.gather_reverts(cfg))
        assert rec.retry_class == "test"
        assert rec.retry_class == foundry._classify_revert("gate failed")


# ==========================================================================
# EB10 -- run_iteration's live substring ship decision is untouched
# ==========================================================================
class TestEB10RunIteration:
    def test_live_decision_literals_present(self):
        src = inspect.getsource(foundry.run_iteration)
        assert 'contains(final, "ACTION: PUSHED")' in src
        assert 'contains(final, "ACTION: REVERTED")' in src
        assert "_ship_action_remainder" not in src
