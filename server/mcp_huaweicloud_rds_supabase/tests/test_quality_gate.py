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
