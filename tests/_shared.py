"""Helpers shared by this repo's own suite (not a test module: no `test_` prefix, so
pytest never collects it; sibling test modules import it by bare name the way
`tests/test_iter155_behavior.py` imports `test_iter61_behavior`).

WHY THIS FILE EXISTS: `ast.get_source_segment(source, node)` re-splits the WHOLE
source string into lines on every call. Several guard tests walk every node of
foundry.py (1.5 MB, 800+ top-level statements) and ask for each node's text, so
the split is paid once per node -- quadratic in the size of the file, and the
three slowest in-process tests of the suite (iter 417 measurement: 8.1 s + 5.4 s
+ 3.1 s serially, paid on every tester, gate and preship run). Splitting ONCE
and slicing per node makes the same walk take milliseconds.

The slicer is a byte-for-byte mirror of the stdlib's own arithmetic, so a caller
that swaps `ast.get_source_segment(src, node)` for
`source_segment(split_source_lines(src), node)` sees IDENTICAL output for every
node, including the corner cases the stdlib handles: CRLF and lone-CR line
ends, form feeds (which the parser does NOT treat as line breaks), multi-byte
characters (`col_offset` / `end_col_offset` are UTF-8 BYTE offsets, so the slice
happens on the encoded line), and nodes with no position (-> None).
"""
from __future__ import annotations

import ast
import pathlib
import re
import sys
from typing import Callable, Sequence

# The repo's foundry.py, resolved from THIS file's location (tests/ -> repo root),
# never from the cwd, so a caller spawning from a tmp_path cwd still hits the real CLI.
_FOUNDRY_SCRIPT = str(pathlib.Path(__file__).resolve().parent.parent / "foundry.py")

# Child code for `_foundry_argv`: make the child look exactly like a script run
# (`sys.argv[0]` = the script path, so argparse's `prog` stays `foundry.py`;
# `sys.path[0]` = the repo root, so a decoy `foundry.py` in the cwd cannot shadow
# the real module), then import the module and hand the remaining argv to `main`.
_FOUNDRY_CHILD = (
    "import sys, os; sys.argv[0] = sys.argv.pop(1); "
    "sys.path[0] = os.path.dirname(sys.argv[0]); "
    "import foundry; sys.exit(foundry.main(sys.argv[1:]))"
)

# Copied verbatim from `ast._line_pattern` rather than imported: a private stdlib
# name may move between minor versions, and the whole point of this module is to
# match the parser's line-splitting EXACTLY, so the pattern is pinned here.
_LINE_PATTERN = re.compile(r"(.*?(?:\r\n|\n|\r|$))")


def split_source_lines(source: str) -> list[str]:
    """Split `source` into lines the way the parser counts them, ends kept.

    `\\r\\n`, `\\n` and a lone `\\r` each end a line; a form feed does not. The
    result always ends with one trailing empty string (the stdlib's does too),
    which is harmless because node line numbers never point at it. Call this
    ONCE per source and hand the list to `source_segment` for every node.
    """
    return [match[0] for match in _LINE_PATTERN.finditer(source)]


def source_segment(lines: Sequence[str], node: ast.AST) -> str | None:
    """`ast.get_source_segment(source, node)` over pre-split `lines`, O(1) per node.

    Returns None exactly when the stdlib does: the node lacks `lineno` /
    `col_offset` attributes, or its `end_lineno` / `end_col_offset` is None.
    Column offsets are UTF-8 byte offsets, so the first and last lines are
    sliced in encoded form and decoded back, as the stdlib does.
    """
    try:
        if node.end_lineno is None or node.end_col_offset is None:  # type: ignore[attr-defined]
            return None
        lineno: int = node.lineno - 1  # type: ignore[attr-defined]
        end_lineno: int = node.end_lineno - 1  # type: ignore[attr-defined]
        col_offset: int = node.col_offset  # type: ignore[attr-defined]
        end_col_offset: int = node.end_col_offset  # type: ignore[attr-defined]
    except AttributeError:
        return None
    if end_lineno == lineno:
        return lines[lineno].encode()[col_offset:end_col_offset].decode()
    first = lines[lineno].encode()[col_offset:].decode()
    last = lines[end_lineno].encode()[:end_col_offset].decode()
    return "".join([first, *lines[lineno + 1:end_lineno], last])


def _co_names_deep(fn: object) -> set[str]:
    """Every name referenced by *fn*'s bytecode, recursing into nested code objects."""
    seen: set[str] = set()
    stack = [fn.__code__]  # type: ignore[union-attr]
    while stack:
        code = stack.pop()
        seen |= set(code.co_names)
        stack += [c for c in code.co_consts if hasattr(c, "co_names")]
    return seen


def _snapshot_tree(root: str | pathlib.Path) -> dict[str, bytes]:
    """Map {relative-path: bytes} for every file under root (no-write proof)."""
    root = pathlib.Path(root)
    if not root.exists():
        return {}
    return {
        str(p.relative_to(root)): p.read_bytes()
        for p in root.rglob("*") if p.is_file()
    }


def _foundry_argv(*args: str) -> list[str]:
    """argv that runs the foundry CLI with *args* through `import foundry`.

    WHY: a script run as `__main__` gets no `__pycache__`, so every
    `python foundry.py VERB` spawn recompiles the whole 33k-line module (iter 573
    measurement: 0.19-0.30 s per spawn as a script vs 0.12-0.14 s through the
    pyc-cached import; ~180 such spawns per suite run, ~6 suite runs per
    iteration). Importing instead reuses the cached bytecode while the child's
    `sys.argv[0]` and `sys.path[0]` mirror the script form, so returncode, stdout
    and stderr (argparse usage text included) are byte-identical to
    `[sys.executable, <repo>/foundry.py, *args]`.
    """
    return [sys.executable, "-c", _FOUNDRY_CHILD, _FOUNDRY_SCRIPT, *args]


def _first_token(out: object) -> str | None:
    """First whitespace-separated token of a git stdout, or None for anything else."""
    if not isinstance(out, str):
        return None
    parts = out.split()
    return parts[0] if parts else None


def _carries_row(blob: object, row: str) -> bool:
    """True iff *blob* is text with a line that STARTS with *row* (a ledger row, not prose)."""
    return isinstance(blob, str) and any(ln.startswith(row) for ln in blob.splitlines())


def _ledger_row_commits(
    git: Callable[..., object], row: str, path: str = "PLATFORM_ROADMAP.md"
) -> tuple[str, str] | None:
    """(introduced_sha, baseline_sha) for ledger *row* in *path*, or None to say "walk".

    WHY: test_iter365/447 asked "which commit introduced row N, and which file-commit
    precedes it" by running `git show` on EVERY commit touching the index, newest-first,
    back to the row -- 101-137 spawns per call, one more every iteration, repeated in
    every xdist worker and every fresh-clone verify (iter 574 scout: 2,418 git spawns
    over test_iter365/447/570). One `git log -S` pickaxe names the candidate in a single
    call, and five more (at most 6 in all) prove it is the walk's answer: the NEWEST hit
    carries the row at line start, its file-parent does not, and the newest commit
    touching *path* still does. Together these mean the hit opens the leading run of
    row-carrying commits from HEAD -- exactly what the walk returns. Any failed check
    (a mid-line mention, an archived-then-re-added row, a scripted history, no git)
    returns None and the caller runs its unchanged walk, so the fast path can only be
    skipped, never wrong. Pure over *git* (same contract as the modules' `_git(*args)
    -> str | None`); it never raises, whatever *git* returns or raises.
    """
    try:
        hit = _first_token(git("log", "--format=%H", "-S" + row, "--", path))
        if hit is None or not _carries_row(git("show", "%s:%s" % (hit, path)), row):
            return None
        parent = _first_token(git("log", "-1", "--format=%H", hit + "^", "--", path))
        if parent is None or parent == hit:
            return None
        base_blob = git("show", "%s:%s" % (parent, path))
        if not isinstance(base_blob, str) or _carries_row(base_blob, row):
            return None
        newest = _first_token(git("log", "-1", "--format=%H", "--", path))
        if newest is None:
            return None
        if newest != hit and not _carries_row(git("show", "%s:%s" % (newest, path)), row):
            return None
        return hit, parent
    except Exception:  # noqa: BLE001 -- contract: a broken seam means "walk", never a crash
        return None


# Public name for the history helper. Bound as an alias rather than a public `def`
# because test_iter417 b1 / test_iter573 EB1 pin this module's public `def`s to exactly
# `split_source_lines` and `source_segment`.
ledger_row_commits = _ledger_row_commits
