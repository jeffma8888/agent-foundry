"""iter 561 -- TESTER_ISOLATED_STAGES is derived from UNFINISHED_TEST_RETRY_STAGES.

OPERATOR 2026-11-28c pin: the third checkpoint tester round (`tester-retry2`) must get the
same current-iteration lesson filter as `tester` / `tester-rerun` / `tester-retry`.

Black-box tests written from pm.md only. Every fixture lives under tmp_path; no ambient
LEARNINGS.md, state dir or machine path is read.
"""

import json
import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import foundry  # noqa: E402

N = 561
EXPECTED = ("tester", "tester-rerun", "tester-retry", "tester-retry2")
ROLE_FILE_FOR = {
    "tester": "tester.md", "tester-rerun": "tester.md", "tester-retry": "tester.md",
    "tester-retry2": "tester.md", "final": "final.md", "reviewer": "reviewer.md",
    "engineer": "engineer.md",
}
CUR_MARKER = "MARKER_X_cur_rev_561"
PREV_MARKER = "MARKER_PREV_rev_560"


def _cfg(tmp_path):
    root = tmp_path / "p"
    (root / "repo").mkdir(parents=True, exist_ok=True)
    (root / "VISION.md").write_text("product vision text\n", encoding="utf-8")
    roles = root / "roles"
    roles.mkdir(exist_ok=True)
    for name in set(ROLE_FILE_FOR.values()):
        (roles / name).write_text("# ROLE %s\ncard body\n" % name, encoding="utf-8")
    learnings = root / "LEARNINGS.md"
    learnings.write_text(
        "## Patterns\n\n- a durable pattern bullet\n\n## Recent lessons\n"
        "- [REV iter%d] %s\n"
        "- [PM iter%d] pm-line-kept\n"
        "- [REV iter%d] %s\n" % (N - 1, PREV_MARKER, N, N, CUR_MARKER),
        encoding="utf-8",
    )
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


def _render(cfg, stage, iteration=N):
    it_dir = pathlib.Path(cfg.state) / ("iter-%02d" % iteration)
    out_file = it_dir / ("%s.md" % stage)
    return foundry.build_prompt(cfg, iteration, stage, ROLE_FILE_FOR[stage], out_file, it_dir, "")


# EB1 ----------------------------------------------------------------------
def test_eb1_tuple_value_and_type():
    assert foundry.TESTER_ISOLATED_STAGES == EXPECTED
    assert type(foundry.TESTER_ISOLATED_STAGES) is tuple


# EB2 ----------------------------------------------------------------------
def test_eb2_every_retry_label_is_isolated_and_no_duplicates():
    labels = [row[0] for row in foundry.UNFINISHED_TEST_RETRY_STAGES]
    assert "tester-retry2" in labels  # the leak the pin names really is a retry label
    for label in labels:
        assert label in foundry.TESTER_ISOLATED_STAGES, label
    iso = foundry.TESTER_ISOLATED_STAGES
    assert len(set(iso)) == len(iso)
    assert iso[:2] == ("tester", "tester-rerun")
    assert iso[2:] == tuple(labels)


# EB3 / EB5 ------------------------------------------------------------------
def test_eb3_eb5_tester_retry2_drops_current_iter_rev_keeps_previous(tmp_path):
    out = _render(_cfg(tmp_path), "tester-retry2")
    assert CUR_MARKER not in out
    assert PREV_MARKER in out


# EB4 ----------------------------------------------------------------------
@pytest.mark.parametrize("stage", ["final", "reviewer", "engineer"])
def test_eb4_control_non_tester_stage_keeps_current_iter_rev(tmp_path, stage):
    out = _render(_cfg(tmp_path), stage)
    assert CUR_MARKER in out
    assert PREV_MARKER in out


def test_eb4_fixture_sanity_marker_reaches_prompt_at_other_iteration(tmp_path):
    # At iteration N+1 the iter-N REV line is history, so even tester-retry2 shows it:
    # proves the fixture's marker does reach the digest when not filtered.
    out = _render(_cfg(tmp_path), "tester-retry2", iteration=N + 1)
    assert CUR_MARKER in out


# EB6 ----------------------------------------------------------------------
@pytest.mark.parametrize("stage", ["tester", "tester-rerun", "tester-retry"])
def test_eb6_older_tester_labels_unchanged(tmp_path, stage):
    out = _render(_cfg(tmp_path), stage)
    assert CUR_MARKER not in out
    assert PREV_MARKER in out


# EB7 ----------------------------------------------------------------------
@pytest.mark.parametrize("mod", ["foundry", "dispatcher"])
def test_eb7_modules_import(mod):
    r = subprocess.run([sys.executable, "-c", "import %s" % mod], cwd=str(REPO),
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
