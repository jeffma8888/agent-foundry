"""Black-box behaviour tests for iter 583 -- a product config whose top level
is not a JSON object (list / str / null / int) is rejected with a one-line
"product config <source> must hold a JSON object, got <type>" ConfigKeyError,
so every `--config` verb prints its one-line `cannot read config` error
(rc 1, empty stdout) instead of a traceback or a misleading "unknown key".

ISOLATION CONTRACT (honored): written solely from the iter-583 PM spec's
Expected Behaviors (1-8), the README/roadmap, the conventions under `tests/`
and the product's OBSERVABLE runtime interface (public names, CLI output).
The implementation source, the engineer's/reviewer's notes and `git diff`
were not read.

Fully offline: every config file lives under tmp_path; the ambient products/
tree is never read.
"""
import contextlib
import io
import json
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import foundry  # noqa: E402

# (json text, expected type name, safe dir label)
NON_OBJECTS = [
    ([], "list", "empty_list"),
    (["model", "bogus"], "list", "key_list"),
    ("x", "str", "string"),
    (None, "NoneType", "null"),
    (42, "int", "int"),
]


def _write_cfg(tmp_path, label, payload, overlay=None):
    d = tmp_path / label
    d.mkdir(parents=True, exist_ok=True)
    p = d / "config.json"
    p.write_text(json.dumps(payload), encoding="utf-8")
    if overlay is not None:
        (d / "config.local.json").write_text(json.dumps(overlay), encoding="utf-8")
    return p


def _run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    escaped = None
    rc = None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = foundry.main(argv)
        except BaseException as exc:  # noqa: BLE001 -- the point is: nothing escapes
            escaped = exc
    return rc, out.getvalue(), err.getvalue(), escaped


# ---------------------------------------------------------------- B1
@pytest.mark.parametrize("raw,tname,label", NON_OBJECTS, ids=[n[2] for n in NON_OBJECTS])
def test_b1_helper_rejects_non_mapping_with_exact_message(raw, tname, label):
    with pytest.raises(foundry.ConfigKeyError) as ei:
        foundry.raise_unknown_config_keys(raw, "SRC")
    assert str(ei.value) == f"product config SRC must hold a JSON object, got {tname}"


def test_b1_config_key_error_still_value_error():
    assert issubclass(foundry.ConfigKeyError, ValueError)
    with pytest.raises(ValueError):
        foundry.raise_unknown_config_keys([], "SRC")


# ---------------------------------------------------------------- B2
@pytest.mark.parametrize("raw", [{}, {"name": "x"}], ids=["empty", "name"])
def test_b2_mapping_without_unknown_keys_raises_nothing(raw):
    before = dict(raw)
    result = foundry.raise_unknown_config_keys(raw, "SRC")  # must not raise
    assert result is None
    assert raw == before


def test_b2_unknown_key_still_reported():
    with pytest.raises(foundry.ConfigKeyError) as ei:
        foundry.raise_unknown_config_keys({"bogus": 1}, "SRC")
    msg = str(ei.value)
    assert msg.startswith("unknown key(s) in product config"), msg
    assert "bogus" in msg
    assert "must hold a JSON object" not in msg


# ---------------------------------------------------------------- B3
def test_b3_read_config_empty_list(tmp_path):
    p = _write_cfg(tmp_path, "empty_list", [])
    with pytest.raises(foundry.ConfigKeyError) as ei:
        foundry.read_config(p)
    msg = str(ei.value)
    assert "must hold a JSON object, got list" in msg
    assert str(p) in msg


def test_b3_read_config_key_list_not_misdiagnosed(tmp_path):
    p = _write_cfg(tmp_path, "key_list", ["model", "bogus"])
    with pytest.raises(foundry.ConfigKeyError) as ei:
        foundry.read_config(p)
    msg = str(ei.value)
    assert "got list" in msg
    assert "unknown key" not in msg


def test_b3_read_config_string(tmp_path):
    p = _write_cfg(tmp_path, "string", "x")
    with pytest.raises(foundry.ConfigKeyError) as ei:
        foundry.read_config(p)
    assert "got str" in str(ei.value)
    assert "unknown key" not in str(ei.value)


# ---------------------------------------------------------------- B4
def test_b4_load_config_empty_list(tmp_path):
    p = _write_cfg(tmp_path, "empty_list", [])
    with pytest.raises(foundry.ConfigKeyError) as ei:
        foundry.load_config(p)
    assert "got list" in str(ei.value)
    assert "must hold a JSON object" in str(ei.value)


# ---------------------------------------------------------------- B5 / B6
CLI_CASES = [
    (verb, raw, tname, label)
    for verb in ("history", "preflight")
    for (raw, tname, label) in NON_OBJECTS
    if label != "key_list"
]


@pytest.mark.parametrize(
    "verb,raw,tname,label", CLI_CASES, ids=[f"{c[0]}-{c[3]}" for c in CLI_CASES]
)
def test_b5_b6_cli_one_line_error(tmp_path, verb, raw, tname, label):
    p = _write_cfg(tmp_path, label, raw)
    rc, out, err, escaped = _run_main([verb, "--config", str(p)])
    assert escaped is None, f"exception escaped main(): {escaped!r}"
    assert rc == 1
    assert out == ""
    lines = [ln for ln in err.splitlines() if ln.strip()]
    assert len(lines) == 1, err
    line = lines[0]
    assert "cannot read config" in line
    assert str(p) in line
    assert f"must hold a JSON object, got {tname}" in line
    assert "not iterable" not in err
    assert "unknown key" not in err
    assert "Traceback" not in err


def test_b5_extra_verb_doctor_inherits_guard(tmp_path):
    # Spec says "every --config verb"; doctor is an unnamed caller.
    p = _write_cfg(tmp_path, "empty_list", [])
    rc, out, err, escaped = _run_main(["doctor", "--config", str(p)])
    assert escaped is None, repr(escaped)
    assert rc == 1
    assert out == ""
    assert "must hold a JSON object, got list" in err


# ---------------------------------------------------------------- B7
def test_b7_list_base_with_object_overlay_still_one_line(tmp_path):
    p = _write_cfg(tmp_path, "with_overlay", [], overlay={})
    rc, out, err, escaped = _run_main(["history", "--config", str(p)])
    assert escaped is None, repr(escaped)
    assert rc == 1
    assert out == ""
    lines = [ln for ln in err.splitlines() if ln.strip()]
    assert len(lines) == 1, err
    assert "cannot read config" in lines[0]


# ---------------------------------------------------------------- B8
def _valid_cfg(tmp_path):
    d = tmp_path / "valid"
    d.mkdir()
    for f in ("VISION.md", "ROADMAP.md"):
        (d / f).write_text("x\n", encoding="utf-8")
    payload = {
        "name": "demo-prod",
        "repo": str(d),
        "allowed_push_repo": "demo-prod",
        "vision": str(d / "VISION.md"),
        "roadmap": str(d / "ROADMAP.md"),
        "work_root": str(d / "work"),
    }
    p = d / "config.json"
    p.write_text(json.dumps(payload), encoding="utf-8")
    return p


def test_b8_valid_config_read_config(tmp_path):
    p = _valid_cfg(tmp_path)
    cfg = foundry.read_config(p)
    assert isinstance(cfg, foundry.ProductConfig)
    assert cfg.name == "demo-prod"


def test_b8_valid_config_load_config(tmp_path):
    p = _valid_cfg(tmp_path)
    cfg = foundry.load_config(p)
    assert cfg.name == "demo-prod"
