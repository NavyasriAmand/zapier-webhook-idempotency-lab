"""Zero-dependency AST syntax and 100-char line-length linter."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

MAX_LINE = 100


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    py_files = sorted(
        p
        for folder in ("src", "tests", "experiments", "tools")
        for p in (repo_root / folder).rglob("*.py")
        if "__pycache__" not in p.parts
    )
    errors: list[str] = []
    for path in py_files:
        text = path.read_text(encoding="utf-8")
        try:
            ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            errors.append(f"{path}: syntax error: {exc}")
        for idx, line in enumerate(text.splitlines(), start=1):
            if len(line) > MAX_LINE:
                errors.append(
                    f"{path.relative_to(repo_root)}:{idx}: line length {len(line)} > {MAX_LINE}"
                )
    if errors:
        for err in errors:
            print(err)
        return 1
    print(f"Lint passed: {len(py_files)} Python files checked (max line length {MAX_LINE}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
