"""Black-box behaviour tests for iter 580 -- ARCHITECTURE.md's "Tester isolation"
invariant bullet names its prompt-channel half (`TESTER_ISOLATED_STAGES`,
`drop_current_iteration_lessons`), locked to the live code.

Spec: products/_platform/state/iter-580/pm.md, Expected Behaviors 1-8.

ISOLATION CONTRACT (HONORED): every assertion below was derived ONLY from the iter-580
PM spec, from pre-existing modules under `tests/` (conventions), and from the product's
public interface (importing `foundry` and calling its public names). The engineer's /
reviewer's notes, the implementation source and `git diff` output were NOT read.
Only TRACKED files (`ARCHITECTURE.md`, `foundry.py` via import) are read, resolved from
this file's own location, plus tmp_path fixtures. No network, no subprocess.
"""
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARCH_MD = ROOT / "ARCHITECTURE.md"

sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

N = 7


# --------------------------------------------------------------------------- helpers
def _section(text, head="- **Tester isolation"):
    """Spec B1 boundary rule: from the first line starting `head` up to (not incl.)
    the next line starting `- **` or `#`, or EOF."""
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith(head):
            start = i
            break
    if start is None:
        return None
    out = [lines[start]]
    for line in lines[start + 1:]:
        if line.startswith("- **") or line.startswith("#"):
            break
        out.append(line)
    return "\n".join(out)


def _arch_section():
    sec = _section(ARCH_MD.read_text(encoding="utf-8"))
    assert sec is not None, "no line starting '- **Tester isolation' in ARCHITECTURE.md"
    return sec


def _invariant_headings(text):
    """Bullet headings (`- **Name.**`) inside the `## 3. Invariants` section."""
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith("## 3.") and "Invariants" in line:
            start = i
            break
    assert start is not None, "no '## 3. Invariants' heading"
    heads = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("- **"):
            heads.append(line.split("**")[1])
    return heads


LEARN_TEXT = (
    "## Patterns\n\n- a durable pattern bullet\n\n## Recent lessons\n"
    "- [ENG iter7] ENGSECRET\n"
    "- [PM iter7] PMKEEP\n"
    "- [ENG iter6] OLDENG\n"
)


def _cfg(tmp_path):
    root = tmp_path / "p"
    (root / "repo").mkdir(parents=True, exist_ok=True)
    (root / "VISION.md").write_text("product vision text\n", encoding="utf-8")
    roles = root / "roles"
    roles.mkdir(exist_ok=True)
    for name in ("tester.md", "engineer.md"):
        (roles / name).write_text("# ROLE %s\ncard body\n" % name, encoding="utf-8")
    learnings = root / "LEARNINGS.md"
    learnings.write_text(LEARN_TEXT, encoding="utf-8")
    data = {
        "name": "demo",
        "repo": str(root / "repo"),
        "allowed_push_repo": "demo",
        "vision": str(root / "VISION.md"),
        "work_root": str(root / "work"),
        "learnings": str(learnings),
        "roles_dir": str(roles),
    }
    p = root / "config.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return foundry.load_config(str(p))


# --------------------------------------------------------------------------- B1
@pytest.mark.parametrize("token", ["`TESTER_ISOLATED_STAGES`", "`drop_current_iteration_lessons`"])
def test_b1_section_names_prompt_channel_tokens(token):
    assert token in _arch_section()


def test_b1_boundary_rule_stops_at_next_bullet():
    # The helper must not swallow the next bullet: sanity-check the boundary on a fixture.
    fixture = "# T\n- **Tester isolation.** a\n  b\n- **Next.** c\n"
    assert _section(fixture) == "- **Tester isolation.** a\n  b"
    assert _section("- **Tester isolation.** x\n  y") == "- **Tester isolation.** x\n  y"
    assert _section("nothing here\n") is None


# --------------------------------------------------------------------------- B2
@pytest.mark.parametrize("phrase", ["never `src/`", "encode the spec, not the implementation"])
def test_b2_original_file_access_phrases_kept(phrase):
    assert phrase in _arch_section()


# --------------------------------------------------------------------------- B3
@pytest.mark.parametrize("phrase", ["retry", "hand-listed"])
def test_b3_derivation_reason_stated(phrase):
    assert phrase in _arch_section()


# --------------------------------------------------------------------------- B4
@pytest.mark.parametrize("tag", ["PM", "TEST"])
def test_b4_kept_tags_named_and_kept_by_code(tag):
    assert "`%s`" % tag in _arch_section()
    assert foundry.tester_keeps_lesson_tag(tag) is True


def test_b4_dropped_tag_named_and_dropped_by_code():
    sec = _arch_section()
    named = [t for t in ("ENG", "REV") if "`%s`" % t in sec]
    assert named, "section names neither `ENG` nor `REV`"
    for t in ("ENG", "REV"):
        assert foundry.tester_keeps_lesson_tag(t) is False


# --------------------------------------------------------------------------- B5
def test_b5_tester_isolated_stages_tuple_shape():
    stages = foundry.TESTER_ISOLATED_STAGES
    assert isinstance(stages, tuple)
    for s in ("tester", "tester-rerun", "tester-retry2"):
        assert s in stages
    assert stages and all(s.startswith("tester") for s in stages)


def test_b5_tuple_derived_from_retry_table():
    derived = ("tester", "tester-rerun") + tuple(
        label for label, _ in foundry.UNFINISHED_TEST_RETRY_STAGES
    )
    assert foundry.TESTER_ISOLATED_STAGES == derived


# --------------------------------------------------------------------------- B6
def test_b6_tester_digest_drops_current_iteration_eng(tmp_path):
    cfg = _cfg(tmp_path)
    digest = foundry.prompt_learnings_digest(cfg, "tester", N)
    assert "ENGSECRET" not in digest
    assert "PMKEEP" in digest
    assert "OLDENG" in digest


def test_b6_engineer_digest_keeps_current_iteration_eng(tmp_path):
    cfg = _cfg(tmp_path)
    digest = foundry.prompt_learnings_digest(cfg, "engineer", N)
    assert "ENGSECRET" in digest


def test_b6_filter_function_level():
    out = foundry.drop_current_iteration_lessons(LEARN_TEXT, N)
    assert "ENGSECRET" not in out
    assert "PMKEEP" in out
    assert "OLDENG" in out


# --------------------------------------------------------------------------- B7
def test_b7_invariant_headings_unchanged():
    text = ARCH_MD.read_text(encoding="utf-8")
    assert any(l.startswith("- **Tester isolation.**") for l in text.splitlines())
    heads = _invariant_headings(text)
    assert heads.count("Tester isolation.") == 1
    assert len(heads) == 5  # pre-change invariant bullet count (cf. test_iter545)
    # Tester isolation keeps its slot right after the pessimistic gate (pre-change order).
    idx = heads.index("Tester isolation.")
    assert idx >= 1 and heads[idx - 1].startswith("Independent, pessimistic gate")
    assert heads[idx + 1].startswith("Anti-delegation clause")


def test_b7_no_new_heading_lines_inside_section():
    sec = _arch_section().splitlines()
    for line in sec[1:]:
        assert not line.startswith("- **") and not line.startswith("#")
