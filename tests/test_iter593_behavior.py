"""Black-box behavior tests for foundry iter 593 (re-lands auth-aborted 592):
roles/final.md's "Revertable single-commit contract" says the NEWEST ship backs out
with `git revert <sha>`, and that an OLDER ship's back-out is planned with
`foundry.py undo --config PRODUCT_CONFIG --iter NN`, which keeps the ledger rows.

Card text is read from the TRACKED roles/final.md. Every git diff carries a
`-- <paths>` pathspec. HEAD-relative (pre-ship-only) checks skip once HEAD's
roadmap carries the `- iter 593 ` row or there is no git history.
"""
from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

UNDO_CMD = "foundry.py undo --config PRODUCT_CONFIG --iter NN"
BULLET_HEAD = "- **Revertable single-commit contract.**"
FINAL_VERBS = ("leak-check", "ledger-key", "preship", "record-check", "staged-check", "undo")


def _final():
    return (ROOT / "roles" / "final.md").read_text(encoding="utf-8")


def _bullet(text):
    lines = text.splitlines()
    starts = [i for i, ln in enumerate(lines) if ln.lstrip().startswith(BULLET_HEAD)]
    assert len(starts) == 1, starts
    out = [lines[starts[0]]]
    for ln in lines[starts[0] + 1:]:
        if ln.lstrip().startswith("- **"):
            break
        out.append(ln)
    return "\n".join(out)


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def _pre_ship_head():
    """True when HEAD does not yet hold iter 593 (HEAD-relative checks are meaningful)."""
    if shutil.which("git") is None:
        return False
    res = _git("show", "HEAD:PLATFORM_ROADMAP.md")
    if res.returncode != 0:
        return False
    return not any(ln.startswith("- iter 593 ") for ln in res.stdout.splitlines())


need_pre_ship = pytest.mark.skipif(not _pre_ship_head(),
                                   reason="HEAD already carries iter 593 (or no git)")


# ---- EB1 ------------------------------------------------------------------
def test_eb1_undo_command_on_one_line():
    hits = [ln for ln in _final().splitlines() if UNDO_CMD in ln]
    assert len(hits) == 1, hits


# ---- EB2 ------------------------------------------------------------------
def test_eb2_false_claim_removed():
    assert "undoes exactly one iteration" not in _final()


# ---- EB3 ------------------------------------------------------------------
@pytest.mark.parametrize("needle", ["git revert <sha>", "NEWEST", "OLDER", "undo",
                                    "keeps the ledger rows", UNDO_CMD])
def test_eb3_bullet_names_newest_older_and_undo(needle):
    assert needle in _bullet(_final())


def test_eb3_newest_precedes_older_and_undo():
    b = _bullet(_final())
    assert b.index("NEWEST") < b.index("OLDER") < b.index(UNDO_CMD)
    assert b.index("NEWEST") < b.index("git revert <sha>") < b.index("OLDER")


# ---- EB4 ------------------------------------------------------------------
@pytest.mark.parametrize("needle", ["(foundry iter NN)", "Do NOT bundle",
                                    "do NOT switch the tag format"])
def test_eb4_tag_contract_preserved(needle):
    assert needle in _bullet(_final())


# ---- EB5 ------------------------------------------------------------------
def test_eb5_role_card_verbs_exact():
    assert tuple(foundry.role_card_verbs(_final())) == FINAL_VERBS


# ---- EB6 ------------------------------------------------------------------
def _cli_verbs():
    src = (ROOT / "foundry.py").read_text(encoding="utf-8")
    return foundry.foundry_cli_verbs(src)


def test_eb6_no_verb_gaps():
    verbs = _cli_verbs()
    assert "undo" in set(verbs)
    assert tuple(foundry.role_card_verb_gaps(_final(), verbs)) == ()


def test_eb6_gap_appears_without_undo():
    reduced = [v for v in _cli_verbs() if v != "undo"]
    assert tuple(foundry.role_card_verb_gaps(_final(), reduced)) == ("undo",)


# ---- EB7 ------------------------------------------------------------------
def test_eb7_undo_help():
    res = subprocess.run([sys.executable, str(ROOT / "foundry.py"), "undo", "--help"],
                         cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert res.returncode == 0, res.stderr
    assert "--iter" in res.stdout + res.stderr


# ---- EB8 ------------------------------------------------------------------
def _last_nonblank(text):
    return [ln for ln in text.splitlines() if ln.strip()][-1]


@need_pre_ship
def test_eb8_sentinel_line_unchanged():
    head = _git("show", "HEAD:roles/final.md")
    assert head.returncode == 0, head.stderr
    assert _last_nonblank(_final()).encode() == _last_nonblank(head.stdout).encode()


@need_pre_ship
def test_eb8_only_final_card_changed():
    res = _git("diff", "--name-only", "HEAD", "--", "roles")
    assert res.returncode == 0, res.stderr
    assert res.stdout.split() == ["roles/final.md"]


# ---- EB9 ------------------------------------------------------------------
@need_pre_ship
def test_eb9_core_modules_untouched():
    res = _git("diff", "--name-only", "HEAD", "--", "foundry.py", "dispatcher.py")
    assert res.returncode == 0, res.stderr
    assert res.stdout.strip() == ""


def test_eb9_core_modules_import():
    res = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"],
                         cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert res.returncode == 0, res.stderr
