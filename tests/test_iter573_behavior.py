"""Iteration 573 -- `tests/_shared._foundry_argv`: spawn the foundry CLI through
`import foundry` (pyc-cached) instead of running `foundry.py` as a script, and
switch 8 single-site spawners to it.

ISOLATION CONTRACT (HONORED): written ONLY from the iter-573 PM spec's Expected
Behaviors (1-8), the `tests/` conventions, and the product's OWN OBSERVABLE
behaviour by RUNNING it (`foundry lint-config` / `foundry overlay`). The
implementation source of foundry.py / dispatcher.py, the engineer's and
reviewer's notes, and `git diff` were NOT read. Every fixture is built in
`tmp_path`; nothing reads gitignored ambient state. No wall-clock assertions.
"""
import ast
import json
import os
import pathlib
import subprocess
import sys

import pytest

import _shared
from _shared import _foundry_argv

_ROOT = pathlib.Path(__file__).resolve().parents[1]
_TESTS = _ROOT / "tests"
_SCRIPT = _ROOT / "foundry.py"

_CONVERTED = [
    "test_iter431_behavior.py",
    "test_iter432_behavior.py",
    "test_iter490_behavior.py",
    "test_iter498_behavior.py",
    "test_iter499_behavior.py",
    "test_iter504_behavior.py",
    "test_iter505_behavior.py",
    "test_iter506_behavior.py",
]


# ---------------------------------------------------------------- fixtures --
def _fixture_config(tmp_path):
    base = tmp_path / "fx"
    pdir = base / "products" / "x"
    pdir.mkdir(parents=True)
    work_root = base / "work"
    work_root.mkdir()
    repo = base / "repo"
    repo.mkdir()
    (repo / ".git").mkdir()
    (base / "VISION.md").write_text("vision\n")
    (base / "ROADMAP.md").write_text("roadmap\n")
    data = {
        "name": "x",
        "repo": str(repo),
        "allowed_push_repo": "repo",
        "branch": "main",
        "vision": str(base / "VISION.md"),
        "roadmap": str(base / "ROADMAP.md"),
        "quality_ref": str(repo),
        "test_cmd": "true",
        "roles_dir": str(_ROOT / "roles"),
        "work_root": str(work_root),
        "quality_bar": "throwaway fixture",
        "push_enabled": False,
    }
    cfg = pdir / "config.json"
    cfg.write_text(json.dumps(data, indent=2) + "\n")
    return cfg


def _run(argv, cwd):
    p = subprocess.run(argv, capture_output=True, text=True, cwd=str(cwd),
                       timeout=120)
    return p.returncode, p.stdout, p.stderr


def _script(*args):
    return [sys.executable, str(_SCRIPT), *args]


# --------------------------------------------------------------------- EB1 --
def test_eb1_helper_is_module_level_private_function():
    fn = getattr(_shared, "_foundry_argv", None)
    assert callable(fn)
    assert fn.__name__ == "_foundry_argv"
    assert fn.__name__.startswith("_")
    tree = ast.parse((_TESTS / "_shared.py").read_text())
    top = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    assert "_foundry_argv" in top
    public = sorted(n for n in top if not n.startswith("_"))
    assert public == ["source_segment", "split_source_lines"]


def test_eb1_helper_has_docstring_citing_measurement():
    doc = _foundry_argv.__doc__ or ""
    assert "pyc" in doc.lower() or "pycache" in doc.lower()
    assert any(ch.isdigit() for ch in doc)


# --------------------------------------------------------------------- EB2 --
@pytest.mark.parametrize("args", [
    (),
    ("lint-config",),
    ("lint-config", "--config", "/no/such", "--json"),
    ("a b", "", "--x=y", "ünï"),
])
def test_eb2_argv_shape(args):
    argv = _foundry_argv(*args)
    assert isinstance(argv, list)
    assert all(isinstance(x, str) for x in argv)
    assert argv[0] == sys.executable
    assert argv[1] == "-c"
    assert os.path.isabs(argv[3])
    assert pathlib.Path(argv[3]).name == "foundry.py"
    assert pathlib.Path(argv[3]).is_file()
    assert pathlib.Path(argv[3]).resolve() == _SCRIPT.resolve()
    assert argv[4:] == list(args)
    assert len(argv) == 4 + len(args)


def test_eb2_path_independent_of_cwd(tmp_path, monkeypatch):
    here = _foundry_argv("x")
    monkeypatch.chdir(tmp_path)
    there = _foundry_argv("x")
    assert here == there
    assert pathlib.Path(there[3]).resolve() == _SCRIPT.resolve()


def test_eb2_returns_fresh_list():
    a = _foundry_argv("x")
    a.append("mutated")
    assert _foundry_argv("x")[4:] == ["x"]


# --------------------------------------------------------------------- EB3 --
@pytest.mark.parametrize("args", [(), ("lint-config",), ("foundry.py",)])
def test_eb3_never_runs_script(args):
    argv = _foundry_argv(*args)
    assert not argv[1].endswith("foundry.py")
    assert argv[1] == "-c"


# --------------------------------------------------------------------- EB4 --
def _cases(tmp_path):
    cfg = _fixture_config(tmp_path)
    missing = tmp_path / "nope" / "config.json"
    return {
        "a": ["lint-config"],
        "b": ["lint-config", "--config", str(missing)],
        "c": ["lint-config", "--config", str(cfg), "--json"],
        "d": ["overlay", "--config", str(cfg)],
    }


@pytest.mark.parametrize("case", ["a", "b", "c", "d"])
@pytest.mark.parametrize("where", ["repo", "tmp"])
def test_eb4_output_matches_script_form(tmp_path, case, where):
    args = _cases(tmp_path)[case]
    cwd = _ROOT if where == "repo" else tmp_path
    got = _run(_foundry_argv(*args), cwd)
    want = _run(_script(*args), cwd)
    assert got == want
    if case == "a":
        assert got[0] != 0
        assert got[2].startswith("usage: foundry.py lint-config")


def test_eb4_valid_config_case_is_real_output(tmp_path):
    # guard against a vacuous match (both forms crashing identically)
    args = _cases(tmp_path)["c"]
    rc, out, err = _run(_foundry_argv(*args), tmp_path)
    assert "Traceback" not in err
    json.loads(out)


# --------------------------------------------------------------------- EB5 --
_PROBE = (
    "import sys, foundry\n"
    "print(repr(sys.argv[0]))\n"
    "print(repr(sys.path[0]))\n"
    "print(repr(foundry.__file__))\n"
)


def test_eb5_child_argv0_and_path0(tmp_path):
    # Run the helper's child code with `foundry` resolvable only via sys.path[0];
    # observe argv[0] / path[0] from inside the child by giving it a sitecustomize
    # that registers an atexit hook (the child's own sys.exit runs it).
    hook = tmp_path / "hook"
    hook.mkdir()
    log = tmp_path / "seen.json"
    (hook / "sitecustomize.py").write_text(
        "import atexit, json, sys\n"
        "def _dump():\n"
        "    m = sys.modules.get('foundry')\n"
        f"    open({str(log)!r}, 'w').write(json.dumps({{\n"
        "        'argv0': sys.argv[0], 'path0': sys.path[0],\n"
        "        'file': getattr(m, '__file__', None)}))\n"
        "atexit.register(_dump)\n"
    )
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    env = dict(os.environ, PYTHONPATH=str(hook))
    p = subprocess.run(_foundry_argv("lint-config"), capture_output=True,
                       text=True, cwd=str(cwd), env=env, timeout=120)
    assert p.returncode != 0
    assert p.stderr.startswith("usage: foundry.py lint-config")
    seen = json.loads(log.read_text())
    assert pathlib.Path(seen["argv0"]).resolve() == _SCRIPT.resolve()
    assert seen["path0"] not in ("", str(cwd))
    assert pathlib.Path(seen["path0"]).resolve() == _ROOT.resolve()
    assert pathlib.Path(seen["file"]).resolve() == _SCRIPT.resolve()


def test_eb5_decoy_foundry_in_cwd_does_not_shadow(tmp_path):
    cwd = tmp_path / "decoy"
    cwd.mkdir()
    (cwd / "foundry.py").write_text("raise RuntimeError('DECOY imported')\n")
    args = ["lint-config", "--config", str(tmp_path / "nope.json")]
    got = _run(_foundry_argv(*args), cwd)
    want = _run(_script(*args), cwd)
    assert "DECOY" not in got[2]
    assert got == want


def test_eb5_decoy_does_shadow_naive_import(tmp_path):
    # sanity: the decoy really would be picked up by a cwd-first import, so the
    # test above is not vacuous
    cwd = tmp_path / "decoy"
    cwd.mkdir()
    (cwd / "foundry.py").write_text("raise RuntimeError('DECOY imported')\n")
    p = subprocess.run([sys.executable, "-c", "import foundry"],
                       capture_output=True, text=True, cwd=str(cwd), timeout=60)
    assert "DECOY" in p.stderr


# --------------------------------------------------------------------- EB6 --
def _subprocess_run_calls(tree):
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
        if name in ("run", "Popen", "check_output", "check_call", "call"):
            yield node


def _foundry_py_literal_in(node):
    for sub in ast.walk(node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            if sub.value.endswith("foundry.py"):
                return True
    return False


@pytest.mark.parametrize("mod", _CONVERTED)
def test_eb6_module_imports_helper_from_shared(mod):
    tree = ast.parse((_TESTS / mod).read_text())
    imports = [n for n in ast.walk(tree)
               if isinstance(n, ast.ImportFrom) and n.module == "_shared"
               and any(a.name == "_foundry_argv" for a in n.names)]
    assert imports, f"{mod} lacks `from _shared import _foundry_argv`"


@pytest.mark.parametrize("mod", _CONVERTED)
def test_eb6_spawn_site_uses_helper(mod):
    tree = ast.parse((_TESTS / mod).read_text())
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
            and getattr(n.func, "id", None) == "_foundry_argv"]
    assert len(uses) == 1, f"{mod}: expected one _foundry_argv spawn site, got {len(uses)}"


@pytest.mark.parametrize("mod", _CONVERTED)
def test_eb6_no_foundry_py_in_subprocess_argv(mod):
    tree = ast.parse((_TESTS / mod).read_text())
    for call in _subprocess_run_calls(tree):
        if not call.args:
            continue
        argv = call.args[0]
        if isinstance(argv, (ast.List, ast.Tuple)):
            assert not _foundry_py_literal_in(argv), (
                f"{mod}:{call.lineno} still spawns foundry.py as a script")


def test_eb6_detector_catches_a_script_spawn():
    src = ("import subprocess, sys\n"
           "subprocess.run([sys.executable, 'foundry.py', 'x'])\n")
    tree = ast.parse(src)
    hits = [c for c in _subprocess_run_calls(tree)
            if isinstance(c.args[0], ast.List) and _foundry_py_literal_in(c.args[0])]
    assert len(hits) == 1


@pytest.mark.parametrize("mod", _CONVERTED)
def test_eb6_no_named_script_path_spawned(mod):
    # A spawn may also name the script through a module constant
    # (e.g. `_FOUNDRY = _ROOT / "foundry.py"`); such a Name must not appear as
    # argv element 1 of any subprocess list.
    tree = ast.parse((_TESTS / mod).read_text())
    script_names = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and _foundry_py_literal_in(node.value):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    script_names.add(t.id)
    for call in _subprocess_run_calls(tree):
        if call.args and isinstance(call.args[0], (ast.List, ast.Tuple)):
            elts = call.args[0].elts
            for e in elts[1:2]:
                inner = e.args[0] if (isinstance(e, ast.Call) and e.args) else e
                assert not (isinstance(inner, ast.Name) and inner.id in script_names), (
                    f"{mod}:{call.lineno} spawns {inner.id} as a script")


# --------------------------------------------------------------------- EB7 --
def test_eb7_census_helper_spawn_is_not_a_script_run(tmp_path):
    # Spawn census on the helper itself: log sys.orig_argv of every process via a
    # sitecustomize on PYTHONPATH, run one helper spawn, assert no logged process
    # has orig_argv[1] ending in foundry.py. Tmp files live under tmp_path.
    hook = tmp_path / "hook"
    hook.mkdir()
    log = tmp_path / "census.log"
    (hook / "sitecustomize.py").write_text(
        "import atexit, json, sys\n"
        "def _log():\n"
        f"    with open({str(log)!r}, 'a') as fh:\n"
        "        fh.write(json.dumps(list(getattr(sys, 'orig_argv', sys.argv))) + '\\n')\n"
        "atexit.register(_log)\n"
    )
    env = dict(os.environ, PYTHONPATH=str(hook))
    subprocess.run(_foundry_argv("lint-config"), capture_output=True, text=True,
                   cwd=str(tmp_path), env=env, timeout=120)
    subprocess.run(_script("lint-config"), capture_output=True, text=True,
                   cwd=str(tmp_path), env=env, timeout=120)
    rows = [json.loads(x) for x in log.read_text().splitlines() if x.strip()]
    assert len(rows) == 2
    helper, script = rows
    assert helper[1] == "-c"
    assert not helper[1].endswith("foundry.py")
    assert script[1].endswith("foundry.py")  # the census really sees scripts


# --------------------------------------------------------------------- EB8 --
def test_eb8_foundry_and_dispatcher_importable():
    p = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"],
                       capture_output=True, text=True, cwd=str(_ROOT), timeout=120)
    assert p.returncode == 0, p.stderr
