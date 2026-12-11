"""Black-box behavior tests for foundry iter 578: the `record-check` step in
roles/final.md (ship flow) and roles/pm.md (duty 3) is guarded by the shell predicate
`grep -rqsF 'roadmap_ledger_gaps(' <repo>/tests`, so only a product whose own suite
calls the lost-record brake runs it; every other product SKIPs it ("is not a failure").

Card text is read from the TRACKED roles/ files. Grep fixtures are built in tmp_path,
never the ambient fleet. HEAD-relative checks skip once HEAD's roadmap carries the
`- iter 578 ` row (after the ship commit HEAD already holds this change).
"""
from __future__ import annotations

import difflib
import pathlib
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

GUARD = "grep -rqsF 'roadmap_ledger_gaps(' <repo>/tests"
CMD = "foundry.py record-check --config PRODUCT_CONFIG --iter N"
NOT_FAILURE = "is not a failure"
SHIP_HEADING = "## If ALL pass -- ship"
# The pm.md record-check line as it stood before iter 578 (must be unchanged).
PM_RECORD_LINE = ("   After writing the two records, and before finishing, run "
                  "`python3 <checkout>/foundry.py record-check --config PRODUCT_CONFIG "
                  "--iter N`:")
PM_VERBS = ("directions", "doctor", "learnings", "lint-spec", "record-check", "resumable")
FINAL_VERBS = ("leak-check", "ledger-key", "preship", "record-check", "staged-check", "undo")
PATTERN = "roadmap_ledger_gaps("

need_grep = pytest.mark.skipif(shutil.which("grep") is None, reason="no grep binary")


def _card(name):
    return (ROOT / "roles" / name).read_text(encoding="utf-8")


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def _pre_ship_head():
    """True when HEAD does not yet hold iter 578 (HEAD-relative checks are meaningful)."""
    if shutil.which("git") is None:
        return False
    res = _git("show", "HEAD:PLATFORM_ROADMAP.md")
    if res.returncode != 0:
        return False
    return not any(ln.startswith("- iter 578 ") for ln in res.stdout.splitlines())


need_pre_ship = pytest.mark.skipif(not _pre_ship_head(),
                                   reason="HEAD already carries iter 578 (or no git)")


def _ship_section(text):
    lines = text.splitlines()
    start = lines.index(SHIP_HEADING)
    out = []
    for ln in lines[start + 1:]:
        if ln.startswith("## "):
            break
        out.append(ln)
    return out


def _grep(repo):
    return subprocess.run(["grep", "-rqsF", PATTERN, str(repo / "tests")],
                          capture_output=True, text=True)


# ---- B1 -------------------------------------------------------------------
def test_b1_final_ship_bullet_one_line_guard_before_command():
    section = _ship_section(_card("final.md"))
    hits = [ln for ln in section if CMD in ln]
    assert len(hits) == 1, hits
    line = hits[0]
    assert line.lstrip().startswith("- "), line
    assert GUARD in line
    assert "SKIP" in line
    assert line.index(GUARD) < line.index(CMD)


def test_b1_final_command_only_in_ship_section():
    lines = _card("final.md").splitlines()
    assert sum(CMD in ln for ln in lines) == 1


# ---- B2 -------------------------------------------------------------------
def test_b2_pm_guard_line_directly_above_record_check_line():
    lines = _card("pm.md").splitlines()
    idx = [i for i, ln in enumerate(lines) if CMD in ln]
    assert len(idx) == 1, idx
    i = idx[0]
    assert i > 0
    above = lines[i - 1]
    assert GUARD in above
    assert "SKIP" in above
    assert CMD not in above
    # the record-check line itself is unchanged (fixed literal, not a HEAD diff)
    assert lines[i] == PM_RECORD_LINE


def test_b2_pm_guard_line_appears_once():
    lines = _card("pm.md").splitlines()
    assert sum(GUARD in ln for ln in lines) == 1


@need_pre_ship
def test_b2_pm_edit_is_insert_only_vs_head():
    head = _git("show", "HEAD:roles/pm.md").stdout.splitlines()
    work = _card("pm.md").splitlines()
    ops = {op for op, *_ in difflib.SequenceMatcher(a=head, b=work,
                                                   autojunk=False).get_opcodes()}
    assert ops <= {"equal", "insert"}, ops
    inserted = [ln for ln in work if ln not in head]
    assert len(inserted) == 1 and GUARD in inserted[0], inserted


# ---- B3 -------------------------------------------------------------------
@pytest.mark.parametrize("card", ["final.md", "pm.md"])
def test_b3_guard_line_says_not_a_failure(card):
    lines = [ln for ln in _card(card).splitlines() if GUARD in ln]
    assert len(lines) == 1, lines
    assert NOT_FAILURE in lines[0]


# ---- B4 -------------------------------------------------------------------
@need_grep
def test_b4_call_site_repo_matches(tmp_path):
    repo = tmp_path / "enforced"
    (repo / "tests").mkdir(parents=True)
    (repo / "tests" / "test_x.py").write_text(
        "def test_a():\n    assert roadmap_ledger_gaps(idx, arc, ()) == []\n")
    assert _grep(repo).returncode == 0


@need_grep
def test_b4_comment_only_repo_does_not_match(tmp_path):
    repo = tmp_path / "comment"
    (repo / "tests").mkdir(parents=True)
    (repo / "tests" / "test_x.py").write_text("# roadmap_ledger_gaps is the brake\n")
    res = _grep(repo)
    assert res.returncode == 1, (res.returncode, res.stderr)


@need_grep
def test_b4_missing_tests_dir_is_nonzero_and_silent(tmp_path):
    repo = tmp_path / "bare"
    repo.mkdir()
    res = _grep(repo)
    assert res.returncode != 0
    assert res.stdout == ""
    assert res.returncode != 0 and res.stderr == ""


@need_grep
def test_b4_guard_literal_in_card_is_the_tested_predicate(tmp_path):
    """Run the guard text exactly as the card states it, via the shell."""
    line = next(ln for ln in _card("final.md").splitlines() if GUARD in ln)
    assert GUARD in line
    good = tmp_path / "good"
    (good / "tests").mkdir(parents=True)
    (good / "tests" / "t.py").write_text("roadmap_ledger_gaps(a, b, ())\n")
    bad = tmp_path / "bad"
    (bad / "tests").mkdir(parents=True)
    (bad / "tests" / "t.py").write_text("# roadmap_ledger_gaps\n")
    rc = {}
    for name, repo in (("good", good), ("bad", bad)):
        cmd = GUARD.replace("<repo>", str(repo))
        rc[name] = subprocess.run(["sh", "-c", cmd], capture_output=True).returncode
    assert rc == {"good": 0, "bad": 1}


# ---- B5 -------------------------------------------------------------------
@need_grep
def test_b5_guard_matches_this_repo_tracked_tests():
    res = _grep(ROOT)
    assert res.returncode == 0
    # the match is in a TRACKED test file, so a fresh clone also matches
    if shutil.which("git") is not None:
        tracked = _git("grep", "-lF", PATTERN, "--", "tests").stdout.split()
        assert tracked, "no tracked tests/ file calls roadmap_ledger_gaps("


# ---- B6 -------------------------------------------------------------------
def test_b6_role_card_verbs_unchanged():
    assert tuple(foundry.role_card_verbs(_card("pm.md"))) == PM_VERBS
    assert tuple(foundry.role_card_verbs(_card("final.md"))) == FINAL_VERBS


def test_b6_record_check_named_only_by_pm_and_final():
    naming = sorted(p.name for p in (ROOT / "roles").glob("*.md")
                    if "record-check" in p.read_text(encoding="utf-8"))
    assert naming == ["final.md", "pm.md"]


# ---- B7 -------------------------------------------------------------------
@need_pre_ship
def test_b7_no_other_roles_card_changed_vs_head():
    # NOTE: the code byte-identity half of B7 is checked by the tester outside the
    # suite -- test_iter54 b8 bans byte-unchanged assertions on the core module.
    changed = set(_git("diff", "--name-only", "HEAD", "--", "roles").stdout.split())
    untracked = set(_git("ls-files", "--others", "--exclude-standard", "--",
                         "roles").stdout.split())
    assert (changed | untracked) <= {"roles/final.md", "roles/pm.md"}, changed | untracked


@pytest.mark.parametrize("mod", ["foundry", "dispatcher"])
def test_b7_modules_import(mod):
    res = subprocess.run([sys.executable, "-c", f"import {mod}"], cwd=ROOT,
                         capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
