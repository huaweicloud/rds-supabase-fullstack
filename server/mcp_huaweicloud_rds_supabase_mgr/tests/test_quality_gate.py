# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Complexity gates: max cyclomatic complexity 20, max block depth 6."""

import ast
from pathlib import Path

import pytest
from radon.visitors import Function

MAX_COMPLEXITY = 20
MAX_DEPTH = 6
SRC = Path(__file__).resolve().parent.parent / "src"

FUNCTIONS = sorted(SRC.rglob("*.py"))


def _functions():
    """(file, name, complexity, depth) for every function and method."""
    from radon.complexity import cc_visit

    rows = []
    for path in FUNCTIONS:
        blocks = cc_visit(path.read_text())
        by_line = {}
        for block in blocks:
            if isinstance(block, Function):
                by_line[block.lineno] = (block.name, block.complexity)
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name, complexity = by_line.get(node.lineno, (node.name, 0))
                rows.append((str(path.relative_to(SRC)), name, complexity, _depth(node)))
    return rows


def _depth(func):
    """Max block-nesting depth inside one function (elif stays at level)."""
    best = 0

    def walk_stmts(stmts, d):
        nonlocal best
        best = max(best, d)
        for s in stmts:
            if isinstance(s, ast.If):
                walk_if(s, d)
                continue
            opens = isinstance(
                s,
                (ast.For, ast.While, ast.Try, ast.With, ast.AsyncFor, ast.AsyncWith, ast.Match),
            )
            for field in ("body", "orelse", "finalbody"):
                sub = getattr(s, field, None)
                if isinstance(sub, list) and sub:
                    walk_stmts(sub, d + 1 if opens else d)
            for h in getattr(s, "handlers", []):
                walk_stmts(h.body, d + 1)
            for c in getattr(s, "cases", []):
                walk_stmts(c.body, d + 1)

    def walk_if(stmt, d):
        nonlocal best
        best = max(best, d + 1)
        walk_stmts(stmt.body, d + 1)
        orelse = stmt.orelse
        if len(orelse) == 1 and isinstance(orelse[0], ast.If):
            walk_if(orelse[0], d)
        elif orelse:
            walk_stmts(orelse, d + 1)

    walk_stmts(func.body, 0)
    return best


@pytest.mark.parametrize(
    "file,name,complexity,depth",
    _functions(),
    ids=[f"{r[0]}:{r[1]}" for r in _functions()],
)
def test_complexity_and_depth_limits(file, name, complexity, depth):
    assert complexity <= MAX_COMPLEXITY, (
        f"{file}:{name} cyclomatic complexity {complexity} exceeds {MAX_COMPLEXITY}"
    )
    assert depth <= MAX_DEPTH, f"{file}:{name} nesting depth {depth} exceeds {MAX_DEPTH}"


def _src_files():
    return sorted(SRC.rglob("*.py"))


def test_no_assert_statements_in_production_code():
    for path in _src_files():
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Assert):
                pytest.fail(
                    f"{path.relative_to(SRC)}:{node.lineno} assert is forbidden in "
                    "production code; raise an explicit error instead"
                )


def test_os_open_specifies_file_mode():
    for path in _src_files():
        _require_open_mode(path)


def _require_open_mode(path):
    for node in ast.walk(ast.parse(path.read_text())):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "open"
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "os"
        ):
            has_mode = len(node.args) >= 3 or any(kw.arg == "mode" for kw in node.keywords)
            if not has_mode:
                pytest.fail(
                    f"{path.relative_to(SRC)}:{node.lineno} os.open without an "
                    "explicit file mode; pass the least privilege mode (e.g. 0o600)"
                )


def test_no_local_import_shadows_module_import():
    for path in _src_files():
        _require_no_import_shadow(path)


def _require_no_import_shadow(path):
    tree = ast.parse(path.read_text())
    module_names = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            module_names.update(a.asname or a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            module_names.update(a.asname or a.name for a in node.names)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for stmt in ast.walk(node):
            names = []
            if isinstance(stmt, ast.Import):
                names = [a.asname or a.name.split(".")[0] for a in stmt.names]
            elif isinstance(stmt, ast.ImportFrom):
                names = [a.asname or a.name for a in stmt.names]
            for name in names:
                if name in module_names:
                    pytest.fail(
                        f"{path.relative_to(SRC)}:{stmt.lineno} local import "
                        f"{name} shadows the module-level import"
                    )


def _all_files():
    return (
        sorted(SRC.parent.rglob("*.py"))
        if False
        else sorted(
            list((SRC.parent / "src").rglob("*.py")) + list((SRC.parent / "tests").rglob("*.py"))
        )
    )


def test_max_indentation_depth():
    for path in _all_files():
        deepest, current = 0, None
        for line in path.read_text().split("\n"):
            stripped = line.lstrip(" ")
            if stripped.startswith(("def ", "async def ", "class ")):
                current = True
            if current and stripped and not stripped.startswith("#"):
                deepest = max(deepest, (len(line) - len(stripped)) // 4)
        if deepest > MAX_DEPTH:
            pytest.fail(
                f"{path.relative_to(SRC.parent)}: indentation reaches {deepest} levels "
                f"(limit {MAX_DEPTH}); hoist nested literals or split the function"
            )
