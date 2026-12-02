"""iter 572 -- build_prompt and `foundry prompt` share ONE learnings digest.

ISOLATION CONTRACT (honored): written from the PM spec (pm.md, EB1-EB8), the existing tests
under tests/ and the product's own observable output. The implementation source, the
engineer's/reviewer's notes and `git diff` were NOT read. foundry.py's TEXT is used only as
input data to the mechanical absence checks EB7 pins.

Every fixture lives under tmp_path; no ambient LEARNINGS.md, state dir or machine path is read.
The EB3 oracle restates HEAD's inline digest formula here, so it never calls the new helper
to produce the expected text.
"""

import inspect
import json
import pathlib
import subprocess
import sys

import pytest

_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))

import foundry  # noqa: E402

N = 572
ROLE_TAGS = ("PM", "ENG", "REV", "TEST", "FINAL")


# --------------------------------------------------------------------------
# fixtures
# --------------------------------------------------------------------------
def _fixture_text(n=N):
    """(a) a Patterns head, (b) > RECENT lessons with on-role lessons OLDER than the recent
    window, (c) ENG/REV lessons for the rendered iteration n."""
    head = "## Patterns\n\nRead this head first.\n\n" + "".join(
        "- HEAD PATTERN %d %s\n" % (i, "durable rule text " * 6) for i in range(3)
    )
    old_role = "".join(
        "- [%s iter%d] old-on-role-%s-marker %s\n" % (tag, 100 + i, tag, "role detail " * 5)
        for i, tag in enumerate(ROLE_TAGS)
    )
    filler = "".join(
        "- [OTHER iter%d] filler-marker-%d %s\n" % (200 + i, i, "filler text " * 5)
        for i in range(foundry.PROMPT_LEARNINGS_RECENT + 6)
    )
    current = (
        "- [ENG iter%d] current-eng-secret-marker engineer said things\n"
        "- [REV iter%d] current-rev-secret-marker reviewer said things\n" % (n, n)
    )
    return head + "\n## Recent lessons\n" + old_role + filler + current


def _cfg(tmp_path, learnings_text=None, learnings_path=None):
    root = tmp_path / "p"
    (root / "repo").mkdir(parents=True, exist_ok=True)
    (root / "VISION.md").write_text("product vision text\n", encoding="utf-8")
    roles = root / "roles"
    roles.mkdir(exist_ok=True)
    for label in foundry.prompt_stage_options():
        (roles / ("%s.md" % label)).write_text("# ROLE %s\ncard body\n" % label, encoding="utf-8")
    if learnings_path is None:
        learnings_path = root / "LEARNINGS.md"
        learnings_path.write_text(
            _fixture_text() if learnings_text is None else learnings_text, encoding="utf-8"
        )
    data = {
        "name": "demo",
        "repo": str(root / "repo"),
        "allowed_push_repo": "demo",
        "vision": str(root / "VISION.md"),
        "work_root": str(root / "work"),
        "learnings": str(learnings_path),
        "roles_dir": str(roles),
    }
    p = root / "config.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return foundry.load_config(str(p))


def _read(cfg):
    try:
        return pathlib.Path(cfg.learnings).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def _head_formula(cfg, stage, iteration):
    """HEAD's inline build_prompt digest formula, restated (spec EB2/EB3)."""
    text = _read(cfg)
    if stage in foundry.TESTER_ISOLATED_STAGES:
        text = foundry.drop_current_iteration_lessons(text, iteration)
    return foundry.learnings_digest(
        text,
        recent=foundry.PROMPT_LEARNINGS_RECENT,
        max_chars=foundry.PROMPT_LEARNINGS_BUDGET_CHARS,
        lesson_chars=foundry.PROMPT_LEARNINGS_LESSON_CHARS,
        head_bullet_chars=foundry.PROMPT_LEARNINGS_HEAD_BULLET_CHARS,
        head_chars=foundry.PROMPT_LEARNINGS_HEAD_BUDGET_CHARS,
        role_tags=foundry.stage_role_tags(stage),
        role_reserve=foundry.PROMPT_LEARNINGS_ROLE_RESERVE,
    )


def _stageless_formula(cfg):
    return foundry.learnings_digest(
        _read(cfg),
        recent=foundry.PROMPT_LEARNINGS_RECENT,
        max_chars=foundry.PROMPT_LEARNINGS_BUDGET_CHARS,
        lesson_chars=foundry.PROMPT_LEARNINGS_LESSON_CHARS,
        head_bullet_chars=foundry.PROMPT_LEARNINGS_HEAD_BULLET_CHARS,
        head_chars=foundry.PROMPT_LEARNINGS_HEAD_BUDGET_CHARS,
    )


STAGES = tuple(foundry.prompt_stage_options())


def test_fixture_is_nontrivial():
    assert len(STAGES) == 5
    assert "tester" in foundry.TESTER_ISOLATED_STAGES
    for s in STAGES:
        assert foundry.stage_role_tags(s), s


# --------------------------------------------------------------------------
# EB1 -- stage-less call is unchanged
# --------------------------------------------------------------------------
def test_eb1_signature_is_additive():
    sig = inspect.signature(foundry.prompt_learnings_digest)
    names = list(sig.parameters)
    assert names[:3] == ["cfg", "stage", "iteration"]
    assert sig.parameters["stage"].default is None
    assert sig.parameters["iteration"].default is None


def test_eb1_stageless_call_equals_head_formula(tmp_path):
    cfg = _cfg(tmp_path)
    got = foundry.prompt_learnings_digest(cfg)
    assert got == _stageless_formula(cfg)
    # role_tags=() is the spec's reading of "no stage"; it must coincide.
    assert got == foundry.learnings_digest(
        _read(cfg), recent=foundry.PROMPT_LEARNINGS_RECENT,
        max_chars=foundry.PROMPT_LEARNINGS_BUDGET_CHARS,
        lesson_chars=foundry.PROMPT_LEARNINGS_LESSON_CHARS,
        head_bullet_chars=foundry.PROMPT_LEARNINGS_HEAD_BULLET_CHARS,
        head_chars=foundry.PROMPT_LEARNINGS_HEAD_BUDGET_CHARS,
        role_tags=(), role_reserve=foundry.PROMPT_LEARNINGS_ROLE_RESERVE,
    )


def test_eb1_stageless_call_runs_no_isolation_filter(tmp_path):
    cfg = _cfg(tmp_path)
    got = foundry.prompt_learnings_digest(cfg)
    assert "current-eng-secret-marker" in got
    assert foundry.prompt_learnings_digest(cfg, None, N) == got


# --------------------------------------------------------------------------
# EB2 -- staged call equals the formula; unusable paths read as ""
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", STAGES)
def test_eb2_staged_call_equals_formula(tmp_path, stage):
    cfg = _cfg(tmp_path)
    assert foundry.prompt_learnings_digest(cfg, stage, N) == _head_formula(cfg, stage, N)


def test_eb2_tester_drops_current_iteration_lessons_others_keep_them(tmp_path):
    cfg = _cfg(tmp_path)
    tester = foundry.prompt_learnings_digest(cfg, "tester", N)
    assert "current-eng-secret-marker" not in tester
    assert "current-rev-secret-marker" not in tester
    eng = foundry.prompt_learnings_digest(cfg, "engineer", N)
    assert "current-eng-secret-marker" in eng
    # a different iteration number leaves the lessons in place for the tester
    assert "current-eng-secret-marker" in foundry.prompt_learnings_digest(cfg, "tester", N + 1)


@pytest.mark.parametrize("stage", STAGES)
def test_eb2_role_tags_pull_old_on_role_lesson(tmp_path, stage):
    cfg = _cfg(tmp_path)
    tag = foundry.stage_role_tags(stage)[0]
    marker = "old-on-role-%s-marker" % tag
    assert marker in foundry.prompt_learnings_digest(cfg, stage, N)
    assert marker not in foundry.prompt_learnings_digest(cfg)


# NOTE: invalid-UTF-8 bytes raise UnicodeDecodeError on HEAD too (probed in-process), so the
# "unreadable" arm pinned here is the OSError family only: missing file and directory.
@pytest.mark.parametrize("kind", ["missing", "directory"])
@pytest.mark.parametrize("stage", [None, "tester", "pm"])
def test_eb2_unusable_learnings_path_is_digest_of_empty(tmp_path, kind, stage):
    target = tmp_path / "learn-target"
    if kind == "directory":
        target.mkdir()
    cfg = _cfg(tmp_path, learnings_path=target)
    expected = foundry.learnings_digest(
        "", recent=foundry.PROMPT_LEARNINGS_RECENT,
        max_chars=foundry.PROMPT_LEARNINGS_BUDGET_CHARS,
        lesson_chars=foundry.PROMPT_LEARNINGS_LESSON_CHARS,
        head_bullet_chars=foundry.PROMPT_LEARNINGS_HEAD_BULLET_CHARS,
        head_chars=foundry.PROMPT_LEARNINGS_HEAD_BUDGET_CHARS,
        role_tags=foundry.stage_role_tags(stage) if stage else (),
        role_reserve=foundry.PROMPT_LEARNINGS_ROLE_RESERVE,
    )
    assert foundry.prompt_learnings_digest(cfg, stage, N) == expected


# --------------------------------------------------------------------------
# EB3 -- byte identity of the rendered prompt
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", STAGES)
def test_eb3_render_equals_render_with_head_formula_digest(tmp_path, monkeypatch, stage):
    cfg = _cfg(tmp_path)
    actual = foundry.render_stage_prompt(cfg, N, stage)
    expected_digest = _head_formula(cfg, stage, N)
    assert expected_digest and expected_digest in actual
    calls = []

    def fake(c, s=None, i=None):
        calls.append((s, i))
        return expected_digest

    monkeypatch.setattr(foundry, "prompt_learnings_digest", fake)
    assert foundry.render_stage_prompt(cfg, N, stage) == actual
    assert calls and calls[0] == (stage, N)


def _head_module():
    """HEAD's foundry.py loaded in-process; skip once HEAD already carries iter 572."""
    try:
        roadmap = subprocess.run(
            ["git", "-C", str(_ROOT), "show", "HEAD:PLATFORM_ROADMAP.md"],
            capture_output=True, text=True, timeout=30,
        )
        src = subprocess.run(
            ["git", "-C", str(_ROOT), "show", "HEAD:foundry.py"],
            capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        pytest.skip("git unavailable")
    if roadmap.returncode or src.returncode:
        pytest.skip("no HEAD to compare against")
    if "- iter %d " % N in roadmap.stdout:
        pytest.skip("HEAD already ships iter %d" % N)
    import types
    mod = types.ModuleType("foundry_head_572")
    mod.__file__ = str(_ROOT / "foundry.py")
    sys.modules["foundry_head_572"] = mod
    try:
        exec(compile(src.stdout, mod.__file__, "exec"), mod.__dict__)
    finally:
        sys.modules.pop("foundry_head_572", None)
    return mod


def test_eb3_render_is_byte_identical_to_head_module(tmp_path):
    old = _head_module()
    cfg = _cfg(tmp_path)
    ocfg = old.load_config(str(tmp_path / "p" / "config.json"))
    for s in STAGES:
        assert foundry.render_stage_prompt(cfg, N, s) == old.render_stage_prompt(ocfg, N, s), s


# --------------------------------------------------------------------------
# EB4 -- two-sided substring oracle
# --------------------------------------------------------------------------
def test_eb4_new_digest_embedded_stageless_not(tmp_path):
    cfg = _cfg(tmp_path)
    stageless = foundry.prompt_learnings_digest(cfg)
    misses = 0
    for s in STAGES:
        rendered = foundry.render_stage_prompt(cfg, N, s)
        assert foundry.prompt_learnings_digest(cfg, s, N) in rendered, s
        if stageless not in rendered:
            misses += 1
    assert misses >= 1, "fixture does not discriminate the stage-less helper"


# --------------------------------------------------------------------------
# EB5 -- `foundry prompt` reports the real digest
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", STAGES)
def test_eb5_json_digest_embedded_true(tmp_path, capsys, stage):
    cfg = _cfg(tmp_path)
    capsys.readouterr()
    assert foundry.prompt_cli(cfg, stage, N, as_json=True) == 0
    obj = json.loads(capsys.readouterr().out)
    digest = foundry.prompt_learnings_digest(cfg, stage, N)
    assert obj["digest_embedded"] is True
    assert obj["digest_chars"] == len(digest)
    assert obj["digest_truncations"] == digest.count(foundry.LEARNINGS_TRUNCATION_MARKER)


def test_eb5_main_json_and_human_banner(tmp_path, capsys):
    cfg = _cfg(tmp_path)
    cpath = str(tmp_path / "p" / "config.json")
    for s in STAGES:
        capsys.readouterr()
        rc = foundry.main(["prompt", "--config", cpath, "--stage", s, "--iter", str(N), "--json"])
        assert rc in (0, None)
        obj = json.loads(capsys.readouterr().out)
        assert obj["digest_embedded"] is True, s
        assert obj["digest_chars"] == len(foundry.prompt_learnings_digest(cfg, s, N))
        rc = foundry.main(["prompt", "--config", cpath, "--stage", s, "--iter", str(N)])
        assert rc in (0, None)
        banner = capsys.readouterr().out.split("\n\n", 1)[0]
        assert "digest_embedded=True" in banner, banner


def test_eb5_truncation_count_follows_the_staged_digest(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(foundry, "PROMPT_LEARNINGS_LESSON_CHARS", 40)
    cfg = _cfg(tmp_path)
    capsys.readouterr()
    assert foundry.prompt_cli(cfg, "tester", N, as_json=True) == 0
    obj = json.loads(capsys.readouterr().out)
    digest = foundry.prompt_learnings_digest(cfg, "tester", N)
    count = digest.count(foundry.LEARNINGS_TRUNCATION_MARKER)
    assert count >= 1
    assert obj["digest_truncations"] == count
    assert obj["digest_embedded"] is True


# --------------------------------------------------------------------------
# EB6 -- seams bite through build_prompt
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", STAGES)
def test_eb6_spy_by_bare_name(tmp_path, monkeypatch, stage):
    cfg = _cfg(tmp_path)
    seen = []

    def spy(*a, **kw):
        seen.append((a, kw))
        return "SPY-DIGEST-572-MARKER"

    monkeypatch.setattr(foundry, "prompt_learnings_digest", spy)
    out = foundry.render_stage_prompt(cfg, N, stage)
    assert "SPY-DIGEST-572-MARKER" in out
    assert "old-on-role-" not in out
    assert len(seen) == 1
    a, kw = seen[0]
    bound = dict(zip(("cfg", "stage", "iteration"), a))
    bound.update(kw)
    assert bound.get("cfg") is cfg
    assert bound.get("stage") == stage
    assert bound.get("iteration") == N


def test_eb6_learnings_digest_seam_bites(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    monkeypatch.setattr(foundry, "learnings_digest", lambda *a, **kw: "LD-SEAM-MARKER")
    for s in STAGES:
        assert "LD-SEAM-MARKER" in foundry.render_stage_prompt(cfg, N, s)


def test_eb6_stage_role_tags_seam_bites(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    assert "old-on-role-PM-marker" in foundry.render_stage_prompt(cfg, N, "pm")
    monkeypatch.setattr(foundry, "stage_role_tags", lambda stage: ())
    assert "old-on-role-PM-marker" not in foundry.render_stage_prompt(cfg, N, "pm")


def test_eb6_drop_current_iteration_lessons_seam_bites(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    assert "current-eng-secret-marker" not in foundry.render_stage_prompt(cfg, N, "tester")
    monkeypatch.setattr(foundry, "drop_current_iteration_lessons", lambda text, it: text)
    assert "current-eng-secret-marker" in foundry.render_stage_prompt(cfg, N, "tester")


@pytest.mark.parametrize("name,value", [
    ("PROMPT_LEARNINGS_RECENT", 2),
    ("PROMPT_LEARNINGS_BUDGET_CHARS", 200),
    ("PROMPT_LEARNINGS_LESSON_CHARS", 30),
    ("PROMPT_LEARNINGS_HEAD_BULLET_CHARS", 20),
    ("PROMPT_LEARNINGS_HEAD_BUDGET_CHARS", 40),
    ("PROMPT_LEARNINGS_ROLE_RESERVE", 0),
])
def test_eb6_budget_globals_bite(tmp_path, monkeypatch, name, value):
    cfg = _cfg(tmp_path)
    if name == "PROMPT_LEARNINGS_HEAD_BULLET_CHARS":
        # the per-bullet clamp only shows once the head overflows its own budget
        monkeypatch.setattr(foundry, "PROMPT_LEARNINGS_HEAD_BUDGET_CHARS", 200)
    before = foundry.render_stage_prompt(cfg, N, "pm")
    monkeypatch.setattr(foundry, name, value)
    after = foundry.render_stage_prompt(cfg, N, "pm")
    assert after != before, name
    assert _head_formula(cfg, "pm", N) in after


# --------------------------------------------------------------------------
# EB7 -- the inline duplicate and its comments are gone
# --------------------------------------------------------------------------
def test_eb7_build_prompt_has_no_inline_learnings_digest_call():
    src = inspect.getsource(foundry.build_prompt)
    assert "prompt_learnings_digest(" in src
    assert src.replace("prompt_learnings_digest(", "").count("learnings_digest(") == 0


def test_eb7_duplication_comments_are_gone():
    text = (_ROOT / "foundry.py").read_text(encoding="utf-8")
    assert "DELIBERATE DUPLICATION" not in text
    doc = foundry.PromptMetrics.__doc__ or ""
    assert "duplication" not in doc.lower()
    assert "separately-computed" not in doc.lower()


# --------------------------------------------------------------------------
# EB8 -- import safety
# --------------------------------------------------------------------------
def test_eb8_import_foundry_and_dispatcher():
    r = subprocess.run(
        [sys.executable, "-c", "import foundry, dispatcher"],
        cwd=str(_ROOT), capture_output=True, text=True, timeout=120,
    )
    assert r.returncode == 0, r.stderr
