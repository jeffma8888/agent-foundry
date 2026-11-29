"""iter 560 -- tester-stage prompts drop lesson lines tagged for the CURRENT iteration.

OPERATOR 2026-11-28 pin: for the tester stages (`tester`, `tester-rerun`, `tester-retry`) at
iteration N, `build_prompt` drops every `- [TAG iterN]` lesson line whose tag is not PM, TEST or
a scout tag, BEFORE the digest is computed. Every other stage and every other iteration's line
stays byte-identical.

Black-box tests written from pm.md only. Every fixture lives under tmp_path; no ambient
LEARNINGS.md, state dir or machine path is read.
"""

import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import foundry  # noqa: E402

N = 560
TESTER_STAGES = ("tester", "tester-rerun", "tester-retry")
NON_TESTER_STAGES = ("pm", "pm_scout_a", "pm_scout_b", "engineer", "reviewer", "fix", "final")
ROLE_FILE_FOR = {
    "tester": "tester.md", "tester-rerun": "tester.md", "tester-retry": "tester.md",
    "pm": "pm.md", "pm_scout_a": "pm_scout.md", "pm_scout_b": "pm_scout.md",
    "engineer": "engineer.md", "reviewer": "reviewer.md", "fix": "engineer.md",
    "final": "final.md",
}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _cfg(tmp_path, learnings_text=None, write_learnings=True):
    root = tmp_path / "p"
    (root / "repo").mkdir(parents=True, exist_ok=True)
    (root / "VISION.md").write_text("product vision text\n", encoding="utf-8")
    roles = root / "roles"
    roles.mkdir(exist_ok=True)
    for name in set(ROLE_FILE_FOR.values()):
        (roles / name).write_text("# ROLE %s\ncard body\n" % name, encoding="utf-8")
    learnings = root / "LEARNINGS.md"
    if write_learnings:
        learnings.write_text(learnings_text if learnings_text is not None else "", encoding="utf-8")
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


def _render(cfg, iteration, stage):
    it_dir = pathlib.Path(cfg.state) / ("iter-%02d" % iteration)
    out_file = it_dir / ("%s.md" % stage)
    return foundry.build_prompt(cfg, iteration, stage, ROLE_FILE_FOR[stage], out_file, it_dir, "")


def _fixture_text(n=N):
    return (
        "## Patterns\n\n- a durable pattern bullet\n\n## Recent lessons\n"
        "- [ENG iter%d] older-eng-marker\n"
        "- [PM iter%d] pm-marker-N\n"
        "- [PM_SCOUT_A iter%d] scout-marker-N\n"
        "- [TEST iter%d] test-marker-N\n"
        "- [REV iter%d] rev-marker-N\n" % (n - 1, n, n, n, n)
    )


def _drop(text, it=N):
    return foundry.drop_current_iteration_lessons(text, it)


# --------------------------------------------------------------------------
# pinned names
# --------------------------------------------------------------------------
def test_pinned_globals_match_design():
    assert foundry.TESTER_ISOLATED_STAGES == ("tester", "tester-rerun", "tester-retry",
                                              "tester-retry2")
    assert foundry.LESSON_ITER_RE.pattern == r"^\s*- \[([A-Za-z0-9_]+) +iter([0-9]+)"
    assert callable(foundry.tester_keeps_lesson_tag)
    assert callable(foundry.drop_current_iteration_lessons)


# --------------------------------------------------------------------------
# EB1 -- drops ENG/REV/FIX/FINAL lines for iteration N (leading whitespace too)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("tag", ["ENG", "REV", "FIX", "FINAL"])
@pytest.mark.parametrize("indent", ["", "  ", "\t"])
def test_eb1_drops_non_kept_tags_for_current_iteration(tag, indent):
    line = "%s- [%s iter%d] secret account\n" % (indent, tag, N)
    text = "## Recent lessons\n" + line + "- [ENG iter%d] keep\n" % (N - 1)
    out = _drop(text)
    assert out == "## Recent lessons\n- [ENG iter%d] keep\n" % (N - 1)
    assert "secret account" not in out


# --------------------------------------------------------------------------
# EB2 -- keeps PM / TEST / scout tags (any case, suffixed)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("tag", [
    "PM", "TEST", "PM_SCOUT_A", "PM_SCOUT_B", "PM_SCOUT", "SCOUT", "SCOUT_B",
    "pm", "test", "pm_scout_a", "scout_b",
])
def test_eb2_keeps_kept_tags_for_current_iteration(tag):
    text = "- [%s iter%d] keep me\n" % (tag, N)
    assert _drop(text) == text


def test_eb2_keeps_suffixed_test_tag():
    text = "- [TEST iter%d retry] keep me\n- [ENG iter%d retry] drop me\n" % (N, N)
    assert _drop(text) == "- [TEST iter%d retry] keep me\n" % N


# --------------------------------------------------------------------------
# EB3 -- other iterations and non-lesson lines are kept
# --------------------------------------------------------------------------
@pytest.mark.parametrize("line", [
    "- [ENG iter%d] prev\n" % (N - 1),
    "- [REV iter%d] next\n" % (N + 1),
    "- [ENG iter%d0] longer number\n" % N,       # iter5600 when N=560
    "- [ENG iter%s] prefix\n" % str(N)[:2],       # iter56
    "- [FIX iter%s] prefix\n" % str(N)[:1],       # iter5
    "## Patterns\n",
    "- plain bullet\n",
    "- **OPERATOR 2026-11-28 -- something about iter%d.**\n" % N,
    "\n",
    "- [no iter token]\n",
])
def test_eb3_keeps_other_iterations_and_non_lesson_lines(line):
    assert _drop(line) == line


# --------------------------------------------------------------------------
# EB4 -- exact removal, byte-identical kept lines, totality
# --------------------------------------------------------------------------
def test_eb4_output_is_input_minus_dropped_lines_byte_identical():
    kept = [
        "# Title\r\n",
        "- [ENG iter%d] other\n" % (N - 1),
        "\n",
        "- [PM iter%d] pm\r\n" % N,
        "- plain\n",
    ]
    dropped = ["- [REV iter%d] rev\n" % N, "  - [FIX iter%d] fix\r\n" % N]
    text = kept[0] + dropped[0] + kept[1] + kept[2] + dropped[1] + kept[3] + kept[4] + "last line no newline"
    out = _drop(text)
    assert out == "".join(kept) + "last line no newline"


def test_eb4_dropped_final_line_without_newline():
    text = "- [PM iter%d] keep\n- [ENG iter%d] drop" % (N, N)
    assert _drop(text) == "- [PM iter%d] keep\n" % N


def test_eb4_no_droppable_line_returns_equal_text():
    text = "## Patterns\n- x\n- [ENG iter%d] a\n- [TEST iter%d] b" % (N - 1, N)
    assert _drop(text) == text


def test_eb4_empty_string_gives_empty():
    assert _drop("") == ""


@pytest.mark.parametrize("bad", [None, 5, b"- [ENG iter560] x\n", ["- [ENG iter560] x"], object()])
def test_eb4_non_str_gives_empty_and_never_raises(bad):
    assert foundry.drop_current_iteration_lessons(bad, N) == ""


# --------------------------------------------------------------------------
# EB5 -- tester_keeps_lesson_tag
# --------------------------------------------------------------------------
@pytest.mark.parametrize("tag", ["PM", "pm", "TEST", "SCOUT", "SCOUT_B", "PM_SCOUT", "PM_SCOUT_A", "PM_SCOUT_B"])
def test_eb5_kept_tags(tag):
    assert foundry.tester_keeps_lesson_tag(tag) is True


@pytest.mark.parametrize("tag", ["ENG", "REV", "FIX", "FINAL", "OPERATOR", "ROLE", "PMX"])
def test_eb5_dropped_tags(tag):
    assert foundry.tester_keeps_lesson_tag(tag) is False


# --------------------------------------------------------------------------
# EB6 -- two-sided through build_prompt
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", TESTER_STAGES)
def test_eb6_rev_marker_absent_from_tester_stages_at_iteration_n(tmp_path, stage):
    cfg = _cfg(tmp_path, _fixture_text())
    built = _render(cfg, N, stage)
    assert "rev-marker-N" not in built
    assert "older-eng-marker" in built  # the digest itself is still there


def test_eb6_rev_marker_present_in_final_at_n_and_tester_at_n_plus_1(tmp_path):
    cfg = _cfg(tmp_path, _fixture_text())
    assert "rev-marker-N" in _render(cfg, N, "final")
    assert "rev-marker-N" in _render(cfg, N + 1, "tester")
    assert "rev-marker-N" not in _render(cfg, N, "tester")


# --------------------------------------------------------------------------
# EB7 -- PM / scout / TEST lines of iteration N reach the tester
# --------------------------------------------------------------------------
def test_eb7_kept_markers_present_in_tester_prompt(tmp_path):
    cfg = _cfg(tmp_path, _fixture_text())
    built = _render(cfg, N, "tester")
    for marker in ("pm-marker-N", "scout-marker-N", "test-marker-N"):
        assert marker in built, marker


# --------------------------------------------------------------------------
# EB8 -- non-tester stages never call the filter; tester stages call it once
# --------------------------------------------------------------------------
class _Recorder:
    def __init__(self, real):
        self.real = real
        self.calls = []

    def __call__(self, *a, **k):
        self.calls.append((a, k))
        return self.real(*a, **k)


@pytest.mark.parametrize("stage", NON_TESTER_STAGES)
def test_eb8_non_tester_stages_make_zero_filter_calls(tmp_path, monkeypatch, stage):
    cfg = _cfg(tmp_path, _fixture_text())
    rec = _Recorder(foundry.drop_current_iteration_lessons)
    monkeypatch.setattr(foundry, "drop_current_iteration_lessons", rec)
    built = _render(cfg, N, stage)
    assert rec.calls == []
    assert "rev-marker-N" in built


@pytest.mark.parametrize("stage", TESTER_STAGES)
def test_eb8_tester_stages_call_filter_exactly_once_with_text_and_n(tmp_path, monkeypatch, stage):
    text = _fixture_text()
    cfg = _cfg(tmp_path, text)
    rec = _Recorder(foundry.drop_current_iteration_lessons)
    monkeypatch.setattr(foundry, "drop_current_iteration_lessons", rec)
    _render(cfg, N, stage)
    assert len(rec.calls) == 1
    args, kwargs = rec.calls[0]
    got = list(args) + [kwargs[k] for k in ("text", "iteration") if k in kwargs]
    assert got == [text, N]


def test_eb8_bare_name_seam_controls_tester_prompt(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path, _fixture_text())
    monkeypatch.setattr(foundry, "drop_current_iteration_lessons", lambda text, it: text)
    assert "rev-marker-N" in _render(cfg, N, "tester")


def test_eb8_stage_tuple_read_at_call_time(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path, _fixture_text())
    monkeypatch.setattr(foundry, "TESTER_ISOLATED_STAGES", ("final",))
    assert "rev-marker-N" in _render(cfg, N, "tester")
    assert "rev-marker-N" not in _render(cfg, N, "final")


# --------------------------------------------------------------------------
# EB9 -- count preserved: the window refills with the next-older lesson
# --------------------------------------------------------------------------
def test_eb9_window_refills_and_header_counts_filtered_log(tmp_path, monkeypatch):
    R = 6
    monkeypatch.setattr(foundry, "PROMPT_LEARNINGS_RECENT", R)
    monkeypatch.setattr(foundry, "PROMPT_LEARNINGS_BUDGET_CHARS", 100000)
    monkeypatch.setattr(foundry, "PROMPT_LEARNINGS_LESSON_CHARS", 20000)
    monkeypatch.setattr(foundry, "PROMPT_LEARNINGS_HEAD_BULLET_CHARS", 20000)
    monkeypatch.setattr(foundry, "PROMPT_LEARNINGS_HEAD_BUDGET_CHARS", 100000)
    older = ["- [X iter%d] older-marker-%02d\n" % (i, i) for i in range(1, 15)]
    newest = "- [ENG iter%d] newest-eng-marker\n" % N
    lessons = older + [newest]
    T = len(lessons)
    assert T > R
    text = "## Patterns\n\n- pattern\n\n## Recent lessons\n" + "".join(lessons)
    cfg = _cfg(tmp_path, text)

    # unfiltered reference: the final stage shows the ENG line and the last R lessons
    final = _render(cfg, N, "final")
    assert "newest-eng-marker" in final
    assert "(last %d of %d)" % (R, T) in final
    just_outside = "older-marker-%02d" % (len(older) - R + 1)
    assert just_outside not in final

    tester = _render(cfg, N, "tester")
    assert "newest-eng-marker" not in tester
    assert "(last %d of %d)" % (R, T - 1) in tester
    assert just_outside in tester
    for i in range(len(older) - R + 1, len(older) + 1):
        assert "older-marker-%02d" % i in tester


# --------------------------------------------------------------------------
# EB10 -- missing learnings file renders the placeholder digest
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", TESTER_STAGES)
def test_eb10_missing_learnings_file_renders_placeholder(tmp_path, stage):
    cfg = _cfg(tmp_path, write_learnings=False)
    assert not pathlib.Path(cfg.learnings).exists()
    built = _render(cfg, N, stage)
    placeholder = foundry.learnings_digest("", recent=foundry.PROMPT_LEARNINGS_RECENT)
    assert placeholder.strip()
    assert placeholder.strip() in built
