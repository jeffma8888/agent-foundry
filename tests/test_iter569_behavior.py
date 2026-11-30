"""Black-box behaviour tests for iter 569 -- `foundry company-changelog
--since Nd|YYYY-MM-DD`: thread the per-product `parse_since` window through the
fleet changelog roll-up.

ISOLATION CONTRACT (HONORED): written ONLY from the iter-569 PM spec's Expected
Behaviors (1-12), README.md, existing tests/ conventions, and the product's own
observable behaviour (public signatures, --help, running the CLI with
monkeypatched public seams).  foundry.py internals, the engineer's/reviewer's
notes and `git diff` were NOT read.  Fully offline: `load_config`,
`gather_changelog` and `git` seams are monkeypatched; every fixture lives in
tmp_path (no gitignored state).
"""
import contextlib
import datetime as dt
import importlib.util
import inspect
import io
import json
import pathlib
import subprocess
import sys
import types

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))
import foundry  # noqa: E402

SINCE = "2026-11-23"
SINCE_ITEM = "--since=2026-11-23 00:00:00"


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _E(n, prefix="feat", subject="desc"):
    return foundry.ChangelogEntry(iter_num=n, prefix=prefix, subject=subject)


def _CS(product, entries=()):
    return foundry.ChangelogSummary(product=product, entries=tuple(entries))


def _dispatch(tmp_path, names=("alpha", "beta"), disabled=("gamma",)):
    items = []
    for n in names:
        items.append({"config": str(tmp_path / f"{n}.json"), "enabled": True})
    for n in disabled:
        items.append({"config": str(tmp_path / f"{n}.json"), "enabled": False})
    p = tmp_path / "foundry.config.json"
    p.write_text(json.dumps({"work_items": items}))
    return p


class _Cfg:
    def __init__(self, path):
        self._path = str(path)
        stem = pathlib.Path(path).stem
        self.product = stem
        self.name = stem
        self.repo = "."


def _patch_load(monkeypatch, mod=foundry):
    loaded = []

    def fake_load(path):
        loaded.append(str(path))
        return _Cfg(path)

    monkeypatch.setattr(mod, "load_config", fake_load)
    return loaded


def _capture(fn, *a, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = fn(*a, **kw)
    return rc, out.getvalue(), err.getvalue()


def _recording_gather(entries_by_name, calls):
    def g(cfg, limit=None, since=None):
        calls.append((cfg.product, limit, since))
        return _CS(cfg.product, entries_by_name.get(cfg.product, ()))
    return g


def _git_lines(n_from=10, count=3):
    return "".join(f"feat: thing {i} (foundry iter {i})\n"
                   for i in range(n_from, n_from - count, -1))


def _patch_git(monkeypatch, out_fn):
    calls = []

    def fake_git(cfg, *args, **kw):
        calls.append(tuple(args))
        return out_fn(args)

    monkeypatch.setattr(foundry, "git", fake_git)
    return calls


def _log_calls(calls):
    return [c for c in calls if "log" in c]


# --------------------------------------------------------------------------
# EB1 -- signature
# --------------------------------------------------------------------------
def test_eb1_since_keyword_parameter_added():
    sig = inspect.signature(foundry.company_changelog_cli)
    params = sig.parameters
    assert list(params) == ["dispatch_path", "limit", "as_json", "since"]
    assert params["since"].default is None
    assert params["limit"].default is None
    assert params["as_json"].default is False
    assert params["dispatch_path"].default is inspect.Parameter.empty


# --------------------------------------------------------------------------
# EB2 -- since=None keeps the HEAD seam call shape
# --------------------------------------------------------------------------
def test_eb2_since_none_calls_gather_with_exactly_cfg_and_limit(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = []

    def g(*a, **kw):
        calls.append((a, kw))
        return _CS(a[0].product, (_E(1),))

    monkeypatch.setattr(foundry, "gather_changelog", g)
    rc, out, _ = _capture(foundry.company_changelog_cli, str(d), limit=4)
    assert rc == 0
    assert len(calls) == 2
    for a, kw in calls:
        assert kw == {}
        assert len(a) == 2 and a[1] == 4


def test_eb2_two_arg_lambda_fake_still_works(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    monkeypatch.setattr(foundry, "gather_changelog",
                        lambda cfg, limit=None: _CS(cfg.product, (_E(7),)))
    for as_json in (False, True):
        rc, out, err = _capture(foundry.company_changelog_cli, str(d), as_json=as_json)
        assert rc == 0, out + err
        assert "Traceback" not in out + err
    rc, out, err = _capture(foundry.main, ["company-changelog", "--config", str(d)])
    assert rc == 0, out + err
    assert "alpha" in out and "beta" in out


def test_eb2_default_equals_explicit_since_none(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    monkeypatch.setattr(foundry, "gather_changelog",
                        lambda cfg, limit=None: _CS(cfg.product, (_E(3), _E(2, "fix"))))
    for as_json in (False, True):
        a = _capture(foundry.company_changelog_cli, str(d), as_json=as_json)
        b = _capture(foundry.company_changelog_cli, str(d), as_json=as_json, since=None)
        c = _capture(foundry.main, ["company-changelog", "--config", str(d)]
                     + (["--json"] if as_json else []))
        assert a == b
        assert a[0] == c[0] and a[1] == c[1]


def _head_has_row_569():
    try:
        txt = subprocess.run(["git", "show", "HEAD:PLATFORM_ROADMAP.md"], cwd=_ROOT,
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return True
    return "- iter 569 " in txt


def _load_head_module(tmp_path):
    r = subprocess.run(["git", "show", "HEAD:foundry.py"], cwd=_ROOT,
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0 or not r.stdout:
        pytest.skip("HEAD foundry.py unavailable")
    p = tmp_path / "foundry_head_569.py"
    p.write_text(r.stdout)
    spec = importlib.util.spec_from_file_location("foundry_head_569", p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["foundry_head_569"] = mod
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.modules.pop("foundry_head_569", None)
    return mod


@pytest.mark.skipif(_head_has_row_569(), reason="HEAD already carries iter 569 (shipped)")
def test_eb2_byte_identical_to_pre_change_head(tmp_path, monkeypatch):
    head = _load_head_module(tmp_path)
    d = _dispatch(tmp_path, names=("alpha", "beta", "zed"))
    data = {"alpha": (_E(9), _E(8, "fix", "x")), "beta": (), "zed": (_E(1, "docs"),)}
    for mod in (foundry, head):
        _patch_load(monkeypatch, mod)
        monkeypatch.setattr(mod, "gather_changelog",
                            lambda cfg, limit=None: _CS(cfg.product, data[cfg.product][:limit]))
    for argv in (["company-changelog", "--config", str(d)],
                 ["company-changelog", "--config", str(d), "--json"],
                 ["company-changelog", "--config", str(d), "--limit", "1"],
                 ["company-changelog", "--config", str(d), "--limit", "1", "--json"]):
        new = _capture(foundry.main, list(argv))
        old = _capture(head.main, list(argv))
        assert new[:2] == old[:2], argv


# --------------------------------------------------------------------------
# EB3 -- since forwarded to every enabled team; disabled never loaded
# --------------------------------------------------------------------------
def test_eb3_since_forwarded_once_per_enabled_product(tmp_path, monkeypatch):
    d = _dispatch(tmp_path, names=("alpha", "beta", "delta"), disabled=("gamma",))
    loaded = _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog",
                        _recording_gather({"alpha": (_E(1),)}, calls))
    rc, out, err = _capture(foundry.company_changelog_cli, str(d), limit=5, since=SINCE)
    assert rc == 0, out + err
    assert sorted(calls) == [("alpha", 5, SINCE), ("beta", 5, SINCE), ("delta", 5, SINCE)]
    assert not any("gamma" in p for p in loaded)
    assert len(loaded) == 3


def test_eb3_since_with_no_limit(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog",
                        _recording_gather({"beta": (_E(1),)}, calls))
    _capture(foundry.company_changelog_cli, str(d), since=SINCE)
    assert sorted(calls) == [("alpha", None, SINCE), ("beta", None, SINCE)]


# --------------------------------------------------------------------------
# EB4 -- end to end through the real gather_changelog, git seam patched
# --------------------------------------------------------------------------
def test_eb4_git_log_argv_ends_with_since_item(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = _patch_git(monkeypatch, lambda args: _git_lines())
    rc, out, err = _capture(foundry.company_changelog_cli, str(d), since=SINCE)
    assert rc == 0, out + err
    logs = _log_calls(calls)
    assert len(logs) == 2
    for argv in logs:
        assert argv[-1] == SINCE_ITEM
        assert sum(1 for x in argv if x.startswith("--since")) == 1


def test_eb4_without_since_item_absent(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = _patch_git(monkeypatch, lambda args: _git_lines())
    for argv in (["company-changelog", "--config", str(d)],
                 ["company-changelog", "--config", str(d), "--json", "--limit", "2"]):
        calls.clear()
        rc, out, err = _capture(foundry.main, argv)
        assert rc == 0, out + err
        logs = _log_calls(calls)
        assert len(logs) == 2
        for a in logs:
            assert not any(x.startswith("--since") for x in a)


def test_eb4_cli_since_reaches_git(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = _patch_git(monkeypatch, lambda args: _git_lines())
    rc, out, err = _capture(foundry.main, ["company-changelog", "--config", str(d),
                                           "--since", SINCE])
    assert rc == 0, out + err
    logs = _log_calls(calls)
    assert len(logs) == 2 and all(a[-1] == SINCE_ITEM for a in logs)


# --------------------------------------------------------------------------
# EB5 -- CLI parsing of --since
# --------------------------------------------------------------------------
def _cli_spy(monkeypatch):
    seen = []

    def spy(dispatch_path, limit=None, as_json=False, since=None):
        seen.append({"limit": limit, "as_json": as_json, "since": since})
        return 0

    monkeypatch.setattr(foundry, "company_changelog_cli", spy)
    return seen


def test_eb5_cli_relative_days(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    seen = _cli_spy(monkeypatch)
    rc = foundry.main(["company-changelog", "--config", str(d), "--since", "7d"])
    assert rc == 0
    want = (dt.date.today() - dt.timedelta(days=7)).isoformat()
    assert seen and seen[-1]["since"] in (want, foundry.parse_since("7d"))
    assert seen[-1]["since"] == foundry.parse_since("7d")


def test_eb5_cli_iso_date_and_default(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    seen = _cli_spy(monkeypatch)
    foundry.main(["company-changelog", "--config", str(d), "--since", SINCE,
                  "--limit", "3", "--json"])
    assert seen[-1] == {"limit": 3, "as_json": True, "since": SINCE}
    foundry.main(["company-changelog", "--config", str(d)])
    assert seen[-1]["since"] is None


def test_eb5_cli_since_value_seen_by_gather(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog", _recording_gather({}, calls))
    foundry.main(["company-changelog", "--config", str(d), "--since", "3d"])
    want = (dt.date.today() - dt.timedelta(days=3)).isoformat()
    assert [c[2] for c in calls] == [want, want]


# --------------------------------------------------------------------------
# EB6 -- malformed --since exits 2 before any work
# --------------------------------------------------------------------------
@pytest.mark.parametrize("bad", ["7w", "2026-13-01", "11/23"])
def test_eb6_malformed_since_exits_2_before_work(bad, tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    loaded = _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog", _recording_gather({}, calls))
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        with pytest.raises(SystemExit) as ei:
            foundry.main(["company-changelog", "--config", str(d), "--since", bad])
    assert ei.value.code == 2
    assert loaded == [] and calls == []
    assert "--since" in err.getvalue()


def test_eb6_malformed_since_subprocess_rc2_on_missing_dispatch(tmp_path):
    # the dispatch config does not even exist: argparse must reject first
    missing = tmp_path / "nope" / "foundry.config.json"
    r = subprocess.run([sys.executable, str(_ROOT / "foundry.py"), "company-changelog",
                        "--config", str(missing), "--since", "7w"],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 2
    assert r.stdout == ""
    assert "--since" in r.stderr


# --------------------------------------------------------------------------
# EB7 -- a quiet team keeps its row
# --------------------------------------------------------------------------
def test_eb7_quiet_team_row_in_human_report(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog",
                        _recording_gather({"alpha": (_E(5), _E(4))}, calls))
    rc, out, _ = _capture(foundry.company_changelog_cli, str(d), since=SINCE)
    assert rc == 0
    assert "  - beta: 0 entries" in out.splitlines()
    assert "alpha" in out


def test_eb7_quiet_team_in_json(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog",
                        _recording_gather({"alpha": (_E(5),)}, calls))
    rc, out, _ = _capture(foundry.company_changelog_cli, str(d), as_json=True, since=SINCE)
    assert rc == 0
    doc = json.loads(out)
    by = {p["product"]: p for p in doc["products"]}
    assert set(by) == {"alpha", "beta"}
    assert by["beta"]["total"] == 0
    assert by["alpha"]["total"] == 1


# --------------------------------------------------------------------------
# EB8 -- exit codes keep their meaning
# --------------------------------------------------------------------------
def test_eb8_all_quiet_exit_1_every_team_listed(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog", _recording_gather({}, calls))
    rc, out, _ = _capture(foundry.company_changelog_cli, str(d), since=SINCE)
    assert rc == 1
    assert "  - alpha: 0 entries" in out.splitlines()
    assert "  - beta: 0 entries" in out.splitlines()


def test_eb8_error_team_exit_1(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)

    def g(cfg, limit=None, since=None):
        if cfg.product == "beta":
            raise RuntimeError("boom")
        return _CS(cfg.product, (_E(1),))

    monkeypatch.setattr(foundry, "gather_changelog", g)
    rc, out, err = _capture(foundry.company_changelog_cli, str(d), since=SINCE)
    assert rc == 1
    assert "boom" in out + err
    assert "  - alpha: 1 entries" in out.splitlines()


def test_eb8_no_enabled_exit_2(tmp_path, monkeypatch):
    d = _dispatch(tmp_path, names=(), disabled=("gamma",))
    loaded = _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog", _recording_gather({}, calls))
    rc, _, _ = _capture(foundry.company_changelog_cli, str(d), since=SINCE)
    assert rc == 2
    assert loaded == [] and calls == []


def test_eb8_some_entries_exit_0_via_cli(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog",
                        _recording_gather({"beta": (_E(2),)}, calls))
    rc, _, _ = _capture(foundry.main, ["company-changelog", "--config", str(d),
                                       "--since", SINCE, "--json"])
    assert rc == 0


# --------------------------------------------------------------------------
# EB9 -- --limit and --since compose (window first, then N newest)
# --------------------------------------------------------------------------
def test_eb9_limit_and_since_compose(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)

    def out_fn(args):
        # simulate git: the window keeps iters 10,9,8; without it 10..5
        if any(x.startswith("--since") for x in args):
            return _git_lines(10, 3)
        return _git_lines(10, 6)

    calls = _patch_git(monkeypatch, out_fn)
    rc, out, _ = _capture(foundry.main, ["company-changelog", "--config", str(d),
                                         "--since", SINCE, "--limit", "2", "--json"])
    assert rc == 0
    doc = json.loads(out)
    for p in doc["products"]:
        assert [e["iter"] for e in p["entries"]] == [10, 9]
    assert all(a[-1] == SINCE_ITEM for a in _log_calls(calls))
    rc, out, _ = _capture(foundry.main, ["company-changelog", "--config", str(d),
                                         "--since", SINCE, "--json"])
    doc = json.loads(out)
    for p in doc["products"]:
        assert [e["iter"] for e in p["entries"]] == [10, 9, 8]
    assert doc["total_entries"] == 6


# --------------------------------------------------------------------------
# EB10 -- --json --since emits exactly one JSON document reflecting the window
# --------------------------------------------------------------------------
def test_eb10_json_one_document_window_only(tmp_path, monkeypatch):
    d = _dispatch(tmp_path)
    _patch_load(monkeypatch)
    calls = []
    monkeypatch.setattr(foundry, "gather_changelog",
                        _recording_gather({"alpha": (_E(3), _E(2, "fix"))}, calls))
    rc, out, _ = _capture(foundry.main, ["company-changelog", "--config", str(d),
                                         "--json", "--since", SINCE])
    assert rc == 0
    doc, end = json.JSONDecoder().raw_decode(out.strip())
    assert out.strip()[end:].strip() == ""
    assert doc["total_entries"] == 2
    by = {p["product"]: p for p in doc["products"]}
    assert [e["iter"] for e in by["alpha"]["entries"]] == [3, 2]
    assert by["beta"]["entries"] == []
    assert all(c[2] == SINCE for c in calls)


# --------------------------------------------------------------------------
# EB11 -- docs and help
# --------------------------------------------------------------------------
def test_eb11_readme_documents_since():
    lines = [ln for ln in (_ROOT / "README.md").read_text().splitlines()
             if "foundry.py company-changelog" in ln]
    assert lines, "README has no company-changelog line"
    assert any("--since Nd|YYYY-MM-DD" in ln for ln in lines)


def test_eb11_help_mentions_since_for_json():
    r = subprocess.run([sys.executable, str(_ROOT / "foundry.py"), "company-changelog",
                        "--help"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0
    flat = " ".join(r.stdout.split())
    assert "--since" in flat
    assert "--since SINCE" in flat
    json_help = flat.split("--json ", 1)[1].split("--since SINCE", 1)[0]
    assert "--since" in json_help and "--limit" in json_help


# --------------------------------------------------------------------------
# EB12 -- importable, no pipeline call site
# --------------------------------------------------------------------------
def test_eb12_import_foundry_and_dispatcher():
    r = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"], cwd=_ROOT,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr


def _code_names(fn):
    stack, seen, names = [fn.__code__], set(), set()
    while stack:
        code = stack.pop()
        if id(code) in seen:
            continue
        seen.add(id(code))
        names |= set(code.co_names)
        stack.extend(c for c in code.co_consts if isinstance(c, types.CodeType))
    return names


@pytest.mark.parametrize("fn", ["run_iteration", "run_continuous", "run_stage"])
def test_eb12_pipeline_never_calls_company_changelog(fn):
    names = _code_names(getattr(foundry, fn))
    assert "company_changelog_cli" not in names
    assert "summarize_company_changelog" not in names


def test_eb12_dispatcher_never_references_company_changelog():
    src = (_ROOT / "dispatcher.py").read_text()
    assert "company_changelog_cli" not in src
    assert "company-changelog" not in src
