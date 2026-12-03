"""Black-box behavior tests for foundry iter 577: `foundry record-check --config P
[--iter N] [--json]` runs the two lost-record brakes (`roadmap_ledger_gaps`,
`roadmap_archive_gaps`) over the WORKTREE roadmap index + its `<stem>_ARCHIVE.md`
sibling plus git ship-truth, and reports RECORDED / GAP / UNKNOWN (exit 0/1/2).

Offline by default: the git seam `foundry.git_ship_subjects` is scripted by
monkeypatch; every config, roadmap and archive is built in tmp_path. One test builds
a real tmp git repo and runs the verb as a subprocess (real seam). The live-tree test
reads only TRACKED files and never mutates them.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import foundry  # noqa: E402

TWO_INDEX = "# Roadmap\n\n## Done\n- iter 1 -- first\n- iter 2 -- second\n"
TWO_ARCHIVE = "# Archive\n\n- **iter 1 -- first bullet**\n- **iter 2 -- second bullet**\n"
TWO_SUBJECTS = ("feat: a (foundry iter 1)", "fix: b (foundry iter 2)", "chore: untagged")
JSON_KEYS = {"product", "iter", "shipped_count", "ledger_gaps", "archive_gaps",
             "iter_row", "iter_bullet", "archive_present", "verdict", "detail",
             "exit_code"}


def _setup(tmp_path, index=TWO_INDEX, archive=TWO_ARCHIVE, roadmap_key=True,
           roadmap_value=None):
    """Write a tmp config + roadmap files. archive=None -> no archive file."""
    road = tmp_path / "ROADMAP.md"
    if index is not None:
        road.write_text(index, encoding="utf-8")
    if archive is not None:
        (tmp_path / "ROADMAP_ARCHIVE.md").write_text(archive, encoding="utf-8")
    data = {
        "name": "demo",
        "repo": str(tmp_path / "repo"),
        "allowed_push_repo": "demo",
        "vision": str(tmp_path / "VISION.md"),
        "work_root": str(tmp_path / "work"),
    }
    if roadmap_key:
        data["roadmap"] = str(road) if roadmap_value is None else roadmap_value
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps(data))
    return cfg


def _git(monkeypatch, subjects=TWO_SUBJECTS):
    calls = []

    def fake(*a, **k):
        calls.append((a, k))
        return tuple(subjects)

    monkeypatch.setattr(foundry, "git_ship_subjects", fake)
    return calls


def _run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = foundry.main(argv)
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def _last(text):
    lines = [ln for ln in text.splitlines() if ln.strip()]
    return lines[-1] if lines else ""


def _check(cfg, *extra):
    return _run(["record-check", "--config", str(cfg), *extra])


def _tree(p):
    return sorted(str(x.relative_to(p)) + ("/" if x.is_dir() else "") + ":" +
                  (x.read_bytes().hex() if x.is_file() else "")
                  for x in p.rglob("*"))


# ---------------------------------------------------------------- behavior 1
def test_b1_verb_listed_in_help_and_accepts_iter_and_json():
    r = subprocess.run([sys.executable, str(ROOT / "foundry.py"), "--help"],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0
    assert "record-check" in r.stdout
    r = subprocess.run([sys.executable, str(ROOT / "foundry.py"), "record-check", "--help"],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0
    assert "--iter" in r.stdout and "--json" in r.stdout and "--config" in r.stdout


def test_b1_iter_must_be_int(tmp_path, monkeypatch):
    cfg = _setup(tmp_path)
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "nine")
    assert code == 2
    assert "verdict: RECORDED" not in out


@pytest.mark.parametrize("extra", [(), ("--iter", "2"), ("--iter", "9"), ("--json",),
                                   ("--iter", "9", "--json")])
def test_b1_read_only_writes_nothing_and_no_state_dir(tmp_path, monkeypatch, extra):
    cfg = _setup(tmp_path)
    _git(monkeypatch)
    before = _tree(tmp_path)
    code, out, _ = _check(cfg, *extra)
    assert code in (0, 1)
    assert out.strip()
    assert not (tmp_path / "work").exists(), "record-check created the state dir"
    assert _tree(tmp_path) == before, "record-check wrote or changed a file"


# ---------------------------------------------------------------- behavior 2
def test_b2_git_seam_called_by_bare_name_with_cfg_repo(tmp_path, monkeypatch):
    cfg = _setup(tmp_path)
    calls = _git(monkeypatch)
    code, out, _ = _check(cfg)
    assert code == 0, out
    assert calls, "git_ship_subjects seam not called (or captured at def time)"
    flat = [str(x) for a, k in calls for x in list(a) + list(k.values())]
    assert str(tmp_path / "repo") in flat


def test_b2_untagged_subjects_do_not_count_as_shipped(tmp_path, monkeypatch):
    # iter 3 has no record, but its commit is untagged -> not shipped -> no gap.
    cfg = _setup(tmp_path)
    _git(monkeypatch, TWO_SUBJECTS + ("feat: iter 3 work, not tagged",))
    code, out, _ = _check(cfg)
    assert code == 0, out
    assert "shipped: 2 iteration(s) tagged in git" in out


def test_b2_reads_worktree_not_git(tmp_path, monkeypatch):
    # rows only in the worktree files (no git repo at all) still count.
    cfg = _setup(tmp_path, index=TWO_INDEX + "- iter 9 -- new\n",
                 archive=TWO_ARCHIVE + "- **iter 9 -- new**\n")
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "9")
    assert (code, _last(out)) == (0, "verdict: RECORDED"), out


# ---------------------------------------------------------------- behavior 3
def test_b3_recorded_without_iter(tmp_path, monkeypatch):
    cfg = _setup(tmp_path)
    _git(monkeypatch)
    code, out, _ = _check(cfg)
    assert (code, _last(out)) == (0, "verdict: RECORDED"), out


def test_b3_zero_padded_records_count(tmp_path, monkeypatch):
    cfg = _setup(tmp_path, index=TWO_INDEX + "- iter 0577 -- padded\n",
                 archive=TWO_ARCHIVE + "- **iter 0577 -- padded**\n")
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "577")
    assert (code, _last(out)) == (0, "verdict: RECORDED"), out


def test_b3_already_shipped_iter_recorded(tmp_path, monkeypatch):
    cfg = _setup(tmp_path)
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "2")
    assert (code, _last(out)) == (0, "verdict: RECORDED"), out


# ---------------------------------------------------------------- behavior 4
def test_b4_spec_example_sequence(tmp_path, monkeypatch):
    _git(monkeypatch)
    cfg = _setup(tmp_path)
    code, out, _ = _check(cfg, "--iter", "9")
    assert (code, _last(out)) == (1, "verdict: GAP -- no record in either file for iter(s) 9"), out

    (tmp_path / "ROADMAP_ARCHIVE.md").write_text(TWO_ARCHIVE + "- **iter 9 -- b**\n")
    code, out, _ = _check(cfg, "--iter", "9")
    assert (code, _last(out)) == (1, "verdict: GAP -- iter 9 lacks its ledger row"), out

    (tmp_path / "ROADMAP.md").write_text(TWO_INDEX + "- iter 9 -- r\n")
    code, out, _ = _check(cfg, "--iter", "9")
    assert (code, _last(out)) == (0, "verdict: RECORDED"), out


def test_b4_row_without_bullet_names_both_clauses_in_order(tmp_path, monkeypatch):
    index = TWO_INDEX + "- iter 9 -- r\n"
    cfg = _setup(tmp_path, index=index)
    _git(monkeypatch)
    arch = foundry.roadmap_archive_gaps(index, TWO_ARCHIVE)
    assert 9 in list(arch)  # oracle sanity: the brake itself sees the gap
    code, out, _ = _check(cfg, "--iter", "9")
    want = ("verdict: GAP -- ledger row without archive bullet for iter(s) "
            + ", ".join(str(n) for n in sorted(arch)) + "; iter 9 lacks its archive bullet")
    assert (code, _last(out)) == (1, want), out


def test_b4_multiple_ledger_gaps_ascending_without_iter(tmp_path, monkeypatch):
    cfg = _setup(tmp_path)
    _git(monkeypatch, ("x (foundry iter 7)",) + TWO_SUBJECTS + ("y (foundry iter 4)",))
    code, out, _ = _check(cfg)
    assert (code, _last(out)) == (1, "verdict: GAP -- no record in either file for iter(s) 4, 7"), out


def test_b4_all_clauses_joined_in_order(tmp_path, monkeypatch):
    # ledger gap for 5 and 9 (9 in-flight); archive gap from a row-only iter 2.
    index = TWO_INDEX
    archive = "# Archive\n\n- **iter 1 -- first bullet**\n"
    cfg = _setup(tmp_path, index=index, archive=archive)
    _git(monkeypatch, TWO_SUBJECTS + ("z (foundry iter 5)",))
    arch = sorted(foundry.roadmap_archive_gaps(index, archive))
    assert 2 in arch
    code, out, _ = _check(cfg, "--iter", "9")
    want = ("verdict: GAP -- no record in either file for iter(s) 5, 9; "
            "ledger row without archive bullet for iter(s) " + ", ".join(map(str, arch)))
    assert (code, _last(out)) == (1, want), out
    assert "iter 9 lacks" not in out


def test_b4_iter_without_either_record_is_not_double_named(tmp_path, monkeypatch):
    cfg = _setup(tmp_path)
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "9")
    assert code == 1
    assert "lacks its" not in _last(out)


# ---------------------------------------------------------------- behavior 5
def test_b5_human_report_lines(tmp_path, monkeypatch):
    cfg = _setup(tmp_path, archive=TWO_ARCHIVE + "- **iter 9 -- b**\n")
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "9")
    lines = [ln for ln in out.splitlines() if ln.strip()]
    assert "shipped: 2 iteration(s) tagged in git + in-flight iter 9" in lines
    assert "iter 9: ledger row absent, archive bullet present" in lines
    assert lines[-1].startswith("verdict: GAP -- ")
    assert not any(ln.startswith("archive: absent") for ln in lines)


def test_b5_no_iter_line_without_iter(tmp_path, monkeypatch):
    cfg = _setup(tmp_path)
    _git(monkeypatch)
    code, out, _ = _check(cfg)
    lines = [ln for ln in out.splitlines() if ln.strip()]
    assert "shipped: 2 iteration(s) tagged in git" in lines
    assert not any("in-flight" in ln for ln in lines)
    assert not any(ln.startswith("iter ") and ": ledger row" in ln for ln in lines)
    assert lines[-1] == "verdict: RECORDED"


def test_b5_present_present_line(tmp_path, monkeypatch):
    cfg = _setup(tmp_path)
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "1")
    assert "iter 1: ledger row present, archive bullet present" in out.splitlines()
    assert "shipped: 2 iteration(s) tagged in git + in-flight iter 1" in out.splitlines()


# ---------------------------------------------------------------- behavior 6
def test_b6_index_only_product(tmp_path, monkeypatch):
    # row-only index (would be an archive gap if the archive brake applied)
    cfg = _setup(tmp_path, index=TWO_INDEX + "- iter 9 -- r\n", archive=None)
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "9")
    lines = [ln for ln in out.splitlines() if ln.strip()]
    assert (code, lines[-1]) == (0, "verdict: RECORDED"), out
    assert "archive: absent -- index-only" in lines
    assert "iter 9: ledger row present, archive bullet n/a" in lines


def test_b6_index_only_missing_row_is_gap(tmp_path, monkeypatch):
    cfg = _setup(tmp_path, archive=None)
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "9")
    assert (code, _last(out)) == (1, "verdict: GAP -- no record in either file for iter(s) 9"), out
    code, out, _ = _check(cfg, "--iter", "9", "--json")
    doc = json.loads(out)
    assert doc["archive_present"] is False and doc["iter_bullet"] is None


# ---------------------------------------------------------------- behavior 7
def _unknown_cases(tmp_path, monkeypatch):
    cases = []
    a = tmp_path / "a"; a.mkdir()
    cases.append(("empty-roadmap", _setup(a, roadmap_value=""), TWO_SUBJECTS, ()))
    b = tmp_path / "b"; b.mkdir()
    cases.append(("missing-index", _setup(b, index=None), TWO_SUBJECTS, ()))
    c = tmp_path / "c"; c.mkdir()
    cc = _setup(c, index=None); (c / "ROADMAP.md").mkdir()
    cases.append(("index-dir", cc, TWO_SUBJECTS, ()))
    d = tmp_path / "d"; d.mkdir()
    dc = _setup(d, archive=None); (d / "ROADMAP_ARCHIVE.md").mkdir()
    cases.append(("archive-dir", dc, TWO_SUBJECTS, ()))
    e = tmp_path / "e"; e.mkdir()
    ec = _setup(e, archive=None); (e / "ROADMAP_ARCHIVE.md").write_bytes(b"- **iter 1 \xff\xfe\n")
    cases.append(("archive-bad-utf8", ec, TWO_SUBJECTS, ()))
    f = tmp_path / "f"; f.mkdir()
    cases.append(("git-unreadable", _setup(f), (), ()))
    g = tmp_path / "g"; g.mkdir()
    cases.append(("iter-zero", _setup(g), TWO_SUBJECTS, ("--iter", "0")))
    h = tmp_path / "h"; h.mkdir()
    cases.append(("iter-negative", _setup(h), TWO_SUBJECTS, ("--iter=-3",)))
    return cases


def test_b7_unknown_fail_closed_human(tmp_path, monkeypatch):
    for name, cfg, subjects, extra in _unknown_cases(tmp_path, monkeypatch):
        _git(monkeypatch, subjects)
        code, out, err = _check(cfg, *extra)
        assert code == 2, (name, out, err)
        last = _last(out)
        assert last.startswith("verdict: UNKNOWN -- ") and len(last) > len("verdict: UNKNOWN -- "), (name, out)
        assert "RECORDED" not in out, name
        assert "Traceback" not in out + err, name


def test_b7_unknown_fail_closed_json(tmp_path, monkeypatch):
    for name, cfg, subjects, extra in _unknown_cases(tmp_path, monkeypatch):
        _git(monkeypatch, subjects)
        code, out, err = _check(cfg, *extra, "--json")
        assert code == 2, (name, out, err)
        doc = json.loads(out)
        assert doc["verdict"] == "UNKNOWN" and doc["exit_code"] == 2, (name, doc)
        assert doc["detail"], name
        assert "Traceback" not in err, name


def test_b7_unknown_never_creates_state_dir(tmp_path, monkeypatch):
    for name, cfg, subjects, extra in _unknown_cases(tmp_path, monkeypatch):
        _git(monkeypatch, subjects)
        _check(cfg, *extra)
        assert not (cfg.parent / "work").exists(), name


# ---------------------------------------------------------------- behavior 8
def test_b8_json_recorded(tmp_path, monkeypatch):
    cfg = _setup(tmp_path, index=TWO_INDEX + "- iter 9 -- r\n",
                 archive=TWO_ARCHIVE + "- **iter 9 -- b**\n")
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--iter", "9", "--json")
    doc = json.loads(out)  # exactly one JSON object, nothing else on stdout
    assert isinstance(doc, dict) and set(doc) == JSON_KEYS
    assert code == 0 == doc["exit_code"]
    assert doc["product"] == "demo"
    assert doc["iter"] == 9 and doc["shipped_count"] == 2
    assert doc["ledger_gaps"] == [] and doc["archive_gaps"] == []
    assert doc["iter_row"] is True and doc["iter_bullet"] is True
    assert doc["archive_present"] is True
    assert doc["verdict"] == "RECORDED" and doc["detail"] == ""


def test_b8_json_gap_matches_human(tmp_path, monkeypatch):
    cfg = _setup(tmp_path, archive=TWO_ARCHIVE + "- **iter 9 -- b**\n")
    _git(monkeypatch, TWO_SUBJECTS + ("q (foundry iter 4)",))
    hcode, hout, _ = _check(cfg, "--iter", "9")
    code, out, _ = _check(cfg, "--iter", "9", "--json")
    doc = json.loads(out)
    assert code == hcode == 1 == doc["exit_code"]
    assert doc["verdict"] == "GAP"
    assert _last(hout) == "verdict: GAP -- " + doc["detail"]
    assert doc["ledger_gaps"] == [4]
    assert doc["iter_row"] is False and doc["iter_bullet"] is True
    assert doc["shipped_count"] == 3


def test_b8_json_no_iter_nulls(tmp_path, monkeypatch):
    cfg = _setup(tmp_path)
    _git(monkeypatch)
    code, out, _ = _check(cfg, "--json")
    doc = json.loads(out)
    assert code == 0
    assert doc["iter"] is None and doc["iter_row"] is None and doc["iter_bullet"] is None


# ---------------------------------------------------------------- real git seam
def test_real_tmp_git_repo_subprocess(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e")

    def g(*args):
        subprocess.run(["git", *args], cwd=repo, env=env, check=True,
                       capture_output=True, timeout=60)

    g("init", "-q")
    for subj in ("feat: a (foundry iter 1)", "fix: b (foundry iter 2)"):
        g("commit", "-q", "--allow-empty", "-m", subj)
    cfg = _setup(tmp_path)
    r = subprocess.run([sys.executable, str(ROOT / "foundry.py"), "record-check",
                        "--config", str(cfg), "--iter", "3"],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 1, r.stdout + r.stderr
    assert _last(r.stdout) == "verdict: GAP -- no record in either file for iter(s) 3"
    assert "shipped: 2 iteration(s) tagged in git + in-flight iter 3" in r.stdout
    assert not (tmp_path / "work").exists()


# ---------------------------------------------------------------- behavior 9
def _live_guard():
    road = ROOT / "PLATFORM_ROADMAP.md"
    if "- iter 577 " not in road.read_text(encoding="utf-8"):
        pytest.skip("INFRA: tracked roadmap lacks the iter 577 row")
    r = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=ROOT,
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0 or r.stdout.strip() != "false":
        pytest.skip("INFRA: not a full git checkout")


def test_b9_live_tree_recorded():
    _live_guard()
    r = subprocess.run([sys.executable, str(ROOT / "foundry.py"), "record-check",
                        "--config", str(ROOT / "products/_platform/config.json"),
                        "--iter", "577"], capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stdout + r.stderr
    assert _last(r.stdout) == "verdict: RECORDED"


def test_b9_live_copy_without_row_reports_missing_row(tmp_path, monkeypatch):
    index = (ROOT / "PLATFORM_ROADMAP.md").read_text(encoding="utf-8")
    archive = (ROOT / "PLATFORM_ROADMAP_ARCHIVE.md").read_text(encoding="utf-8")
    kept = [ln for ln in index.splitlines(True) if not ln.lstrip().startswith("- iter 577 ")]
    if len(kept) == len(index.splitlines(True)):
        pytest.skip("INFRA: tracked roadmap lacks the iter 577 row")
    cfg = _setup(tmp_path, index="".join(kept), archive=archive)
    _git(monkeypatch, ("x (foundry iter 576)",))
    code, out, _ = _check(cfg, "--iter", "577")
    assert code == 1, out
    assert "iter 577 lacks its ledger row" in _last(out)
    assert "iter 577: ledger row absent, archive bullet present" in out.splitlines()


# ---------------------------------------------------------------- behavior 10
def test_b10_readme_section_71():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    sec = [ln for ln in text.splitlines() if ln.startswith("# 71.")]
    assert len(sec) == 1 and "record-check" in sec[0]
    assert "uv run python foundry.py record-check --config products/<name>/config.json" in text


def test_b10_cards():
    cmd = "foundry.py record-check --config PRODUCT_CONFIG --iter N"
    assert cmd in (ROOT / "roles/pm.md").read_text(encoding="utf-8")
    assert cmd in (ROOT / "roles/final.md").read_text(encoding="utf-8")
    for card in sorted((ROOT / "roles").glob("*.md")):
        if card.name in ("pm.md", "final.md"):
            continue
        assert "record-check" not in card.read_text(encoding="utf-8"), card.name


# ---------------------------------------------------------------- behavior 11
@pytest.mark.parametrize("mod", ["foundry", "dispatcher"])
def test_b11_imports(mod):
    r = subprocess.run([sys.executable, "-c", "import " + mod], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
