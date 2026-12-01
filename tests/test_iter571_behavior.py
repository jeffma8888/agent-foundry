"""Black-box behaviour tests for iter 571 -- `single-brain` stops counting a running
agent stage as a second brain.

`dispatcher_proc_match` now reads the interpreter's SCRIPT token: after a python
interpreter and its option tokens, the FIRST non-option token's `/`-basename must
equal `pattern`. `-X`/`-W` consume a value token; any other `-`-led token is a
value-less option; `-m`, `-c` and a lone `-` mean "no script" and end the scan False.

ISOLATION CONTRACT (honored): written from the iter-571 PM spec's Expected Behaviors
(1-9), the shipped tests/ directory and the product's own observable behaviour ONLY.
The implementation source, the engineer's/reviewer's notes and `git diff` were NOT
read. Every check drives the public interface: the pure classifier, the
`scan_process_rows` seam (monkeypatched -- no real `ps`), `running_dispatchers`,
the `single-brain` CLI via `foundry.main`, and runtime introspection
(`inspect.signature`, `__doc__`).

Public-safety: every fixture is synthetic; interpreter paths are genericized.
No gitignored or ambient state is read; nothing pins a sha, line number or timing.
"""
import inspect
import io
import pathlib
import random
import subprocess
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
import foundry  # noqa: E402

MATCH = foundry.dispatcher_proc_match

INTERP = "/opt/py/Python.framework/Versions/3.13/Resources/Python.app/Contents/MacOS/Python"
BRAIN_ROW = INTERP + " -X utf8 dispatcher.py --config foundry.config.json"
WRAPPER_ROW = "uv run python -X utf8 dispatcher.py --config foundry.config.json"
STAGE_ROW = (INTERP + " -m foundry_engine -- You are the PM; keep foundry.py and "
             "dispatcher.py importable")


def _capture(fn):
    out, err = io.StringIO(), io.StringIO()
    old_out, old_err = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = out, err
    try:
        rc = fn()
    finally:
        sys.stdout, sys.stderr = old_out, old_err
    return rc, out.getvalue(), err.getvalue()


def _set_rows(monkeypatch, rows):
    def fake():
        return tuple(rows)
    monkeypatch.setattr(foundry, "scan_process_rows", fake)


def _pids_in(text):
    import re
    return set(re.findall(r"\b\d+\b", text))


# --------------------------------------------------------------------------
# Independent reference oracle: the spec's rule restated (behaviors 2 + 3)
# --------------------------------------------------------------------------
def _reference(command, pattern="dispatcher.py"):
    import re
    toks = command.split()
    if not toks:
        return False
    if not re.fullmatch(r"python[0-9.]*", toks[0].rsplit("/", 1)[-1], re.IGNORECASE):
        return False
    i = 1
    while i < len(toks):
        t = toks[i]
        if t in ("-m", "-c", "-"):
            return False
        if t in ("-X", "-W"):
            i += 2
            continue
        if t.startswith("-"):
            i += 1
            continue
        return t.rsplit("/", 1)[-1] == pattern
    return False


# ==========================================================================
# Behavior 1 -- signature kept; PURE and TOTAL
# ==========================================================================
def test_b1_signature_is_unchanged():
    sig = inspect.signature(MATCH)
    params = list(sig.parameters.values())
    assert [p.name for p in params] == ["command", "pattern"]
    assert params[0].kind in (inspect.Parameter.POSITIONAL_OR_KEYWORD,
                              inspect.Parameter.POSITIONAL_ONLY)
    assert params[1].kind is inspect.Parameter.KEYWORD_ONLY
    assert params[1].default == "dispatcher.py"


@pytest.mark.parametrize("command", [
    "", " ", "\t\n", "   \t  ", "python \u00e9\u00e8 dispatcher.py", "\u4e2d\u6587",
    "python " + "-u " * 50000 + "dispatcher.py",
    "python " + "x" * 200000,
    "python -X", "python -W", "python -X utf8 -W", "-", "--", "/", "python/",
    "python -m", "python -c", "\x00python dispatcher.py",
])
def test_b1_total_returns_bool_and_never_raises(command):
    result = MATCH(command)
    assert type(result) is bool, (command[:60], result)


def test_b1_pure_deterministic_and_no_io(monkeypatch):
    def boom(*a, **kw):
        raise AssertionError("dispatcher_proc_match must do no I/O")
    monkeypatch.setattr(foundry, "scan_process_rows", boom)
    monkeypatch.setattr(subprocess, "run", boom)
    monkeypatch.setattr(subprocess, "Popen", boom)
    for cmd in (BRAIN_ROW, STAGE_ROW, WRAPPER_ROW, ""):
        first = MATCH(cmd)
        assert all(MATCH(cmd) is first for _ in range(5))


# ==========================================================================
# Behavior 2 -- half (a) unchanged: first token must be a python interpreter
# ==========================================================================
@pytest.mark.parametrize("command", [
    "uv run python -X utf8 dispatcher.py",
    "node dispatcher.py",
    "/usr/bin/env python dispatcher.py",
    "pythonw dispatcher.py",
    "ipython dispatcher.py",
    "python3-config dispatcher.py",
    "/bin/zsh -c dispatcher.py",
])
def test_b2_non_interpreter_first_token_is_false(command):
    assert MATCH(command) is False, command


@pytest.mark.parametrize("first", [
    "python", "python3", "python3.13", "Python", "PYTHON3.13", "/usr/bin/python3",
    "/a/b/Python", "python3.13.0",
])
def test_b2_interpreter_first_tokens_are_accepted(first):
    assert MATCH(first + " dispatcher.py") is True, first


# ==========================================================================
# Behavior 3 -- the script-token grammar
# ==========================================================================
@pytest.mark.parametrize("command, expected", [
    # -X / -W consume their value, even when the value looks like the pattern
    ("python -X dispatcher.py", False),
    ("python -W dispatcher.py", False),
    ("python -X dispatcher.py dispatcher.py", True),
    ("python -W error -X dev dispatcher.py", True),
    ("python -X -m dispatcher.py", True),   # `-m` here is -X's VALUE
    ("python -W -c dispatcher.py", True),   # `-c` here is -W's VALUE
    # value-less options are skipped
    ("python -u dispatcher.py", True),
    ("python -B -E -I -O -s -S -q -v dispatcher.py", True),
    ("python -uB dispatcher.py", True),
    ("python -Xutf8 dispatcher.py", True),  # attached form: value-less option
    ("python --unknown dispatcher.py", True),
    # -m / -c / lone - end the scan False
    ("python -m dispatcher.py", False),
    ("python -m pkg dispatcher.py", False),
    ("python -c dispatcher.py", False),
    ("python -u -c pass dispatcher.py", False),
    ("python - dispatcher.py", False),
    ("python -u - dispatcher.py", False),
    # the FIRST non-option token is the script; no later token is consulted
    ("python worker.py dispatcher.py", False),
    ("python dispatcher.py worker.py", True),
    ("python dispatcher.py -m x", True),
    ("python dispatcher.py -c x", True),
    ("python worker.py -X utf8 dispatcher.py", False),
])
def test_b3_script_token_grammar(command, expected):
    assert MATCH(command) is expected, command


def test_b3_seeded_fuzz_agrees_with_the_spec_rule():
    rng = random.Random(571)
    vocab = ["python", "python3", "PYTHON3.13", "/x/Python", "node", "uv", "run",
             "-X", "-W", "-m", "-c", "-", "-u", "-B", "-uB", "--", "utf8", "ignore",
             "dispatcher.py", "/a/dispatcher.py", "./dispatcher.py", "worker.py",
             "dispatcher.pyc", "predispatcher.py", "foundry_engine", "x"]
    mismatches = []
    for _ in range(3000):
        cmd = " ".join(rng.choice(vocab) for _ in range(rng.randint(0, 7)))
        for pattern in ("dispatcher.py", "worker.py"):
            if MATCH(cmd, pattern=pattern) is not _reference(cmd, pattern):
                mismatches.append((cmd, pattern))
    assert not mismatches, mismatches[:10]


# ==========================================================================
# Behavior 4 / 5 -- the live brain shape matches, the live stage shape does not
# ==========================================================================
def test_b4_live_brain_shape_matches():
    assert MATCH(BRAIN_ROW) is True


def test_b5_live_agent_stage_shape_does_not_match():
    # precondition: the stage row really carries the pattern as a token
    assert "dispatcher.py" in STAGE_ROW.split()
    assert MATCH(STAGE_ROW) is False


def test_b5_stage_shape_variants_do_not_match():
    for cmd in (
        INTERP + " -u -m foundry_engine -- dispatcher.py",
        INTERP + " -X utf8 -m foundry_engine dispatcher.py",
        "python3 -m foundry_engine -- run dispatcher.py --config c.json",
    ):
        assert MATCH(cmd) is False, cmd


# ==========================================================================
# Behavior 6 -- the spec's table, verbatim
# ==========================================================================
TABLE = [
    ("python dispatcher.py", True),
    ("python -X utf8 dispatcher.py --config c.json", True),
    ("python -u -B /a/b/dispatcher.py", True),
    ("python -W ignore ./dispatcher.py", True),
    ("PYTHON3.13 /a/b/dispatcher.py", True),
    ("python worker.py dispatcher.py", False),
    ("python predispatcher.py", False),
    ("python dispatcher.pyc", False),
    ("python -c print('dispatcher.py')", False),
    ("/usr/bin/python3 -c print('keep foundry.py and dispatcher.py importable')", False),
    ("python - dispatcher.py", False),
    ("python -X utf8", False),
    ("python", False),
]


@pytest.mark.parametrize("command, expected", TABLE)
def test_b6_spec_table(command, expected):
    assert MATCH(command) is expected, command


def test_b6_table_agrees_with_the_reference_oracle():
    # guards the reference oracle used by the fuzz test against drifting from the spec
    assert all(_reference(c) is e for c, e in TABLE)


# ==========================================================================
# Behavior 7 -- pattern is honored
# ==========================================================================
def test_b7_pattern_is_honored():
    assert MATCH("python worker.py", pattern="worker.py") is True
    assert MATCH("python worker.py") is False
    assert MATCH("python dispatcher.py", pattern="worker.py") is False
    assert MATCH("python -X utf8 /srv/worker.py", pattern="worker.py") is True
    assert MATCH("python -m worker.py", pattern="worker.py") is False


# ==========================================================================
# Behavior 8 -- running_dispatchers / single-brain end-to-end over the seam
# ==========================================================================
THREE_ROWS = ((1, BRAIN_ROW), (2, WRAPPER_ROW), (3, STAGE_ROW))


def test_b8_running_dispatchers_returns_exactly_the_brain(monkeypatch):
    _set_rows(monkeypatch, THREE_ROWS)
    assert tuple(foundry.running_dispatchers()) == (1,)


def test_b8_running_dispatchers_calls_the_classifier_by_bare_name(monkeypatch):
    _set_rows(monkeypatch, THREE_ROWS)
    seen = []

    def spy(command, *, pattern="dispatcher.py"):
        seen.append(command)
        return command == STAGE_ROW
    monkeypatch.setattr(foundry, "dispatcher_proc_match", spy)
    assert tuple(foundry.running_dispatchers()) == (3,)
    assert STAGE_ROW in seen


def test_b8_single_brain_conflict_names_brain_not_stage(monkeypatch):
    _set_rows(monkeypatch, THREE_ROWS)
    rc, out, err = _capture(lambda: foundry.main(["single-brain"]))
    assert rc == 1, (rc, out, err)
    assert "CONFLICT" in out, out
    pids = _pids_in(out)
    assert "1" in pids, out
    assert "3" not in pids, f"the agent stage pid must not be listed: {out!r}"


def test_b8_single_brain_safe_with_only_wrapper_and_stage(monkeypatch):
    _set_rows(monkeypatch, ((2, WRAPPER_ROW), (3, STAGE_ROW)))
    rc, out, err = _capture(lambda: foundry.main(["single-brain"]))
    assert rc == 0, (rc, out, err)
    assert "SAFE" in out, out
    assert "3" not in _pids_in(out), out


def test_b8_stage_only_is_safe_via_single_brain_cli(monkeypatch):
    _set_rows(monkeypatch, ((3, STAGE_ROW),))
    rc, out, err = _capture(lambda: foundry.single_brain_cli())
    assert rc == 0 and "SAFE" in out, (rc, out)


# ==========================================================================
# Behavior 9 -- docstring states the new residual, not the old limitation
# ==========================================================================
def test_b9_docstring_states_the_new_residual():
    doc = (MATCH.__doc__ or "").lower()
    assert doc.strip(), "dispatcher_proc_match must keep a docstring"
    assert "renamed" in doc, "residual: a renamed interpreter"
    assert "space" in doc, "residual: an interpreter path containing spaces"
    assert "value" in doc, "residual: an unknown option that takes a value"
    assert "fail-open" in doc or "missed" in doc, "residual is a fail-open miss"


def test_b9_docstring_drops_the_old_known_limitation_claim():
    doc = " ".join((MATCH.__doc__ or "").lower().split())
    assert "known limitation" not in doc
    assert "still matches" not in doc
    assert "still match " not in doc


# ==========================================================================
# Acceptance -- both modules stay importable
# ==========================================================================
def test_acceptance_foundry_and_dispatcher_import():
    proc = subprocess.run([sys.executable, "-c", "import foundry, dispatcher"],
                          cwd=str(REPO_ROOT), capture_output=True, text=True,
                          timeout=120)
    assert proc.returncode == 0, proc.stderr
