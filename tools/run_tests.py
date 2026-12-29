"""Zero-dependency unittest runner with stdlib trace function-body line coverage."""

from __future__ import annotations

import ast
import json
import sys
import trace
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


def executable_lines(py_path: Path) -> set[int]:
    tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
    lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for child in ast.walk(node):
                if isinstance(child, ast.stmt) and not isinstance(
                    child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
                ):
                    if (
                        isinstance(child, ast.Expr)
                        and isinstance(child.value, ast.Constant)
                        and isinstance(child.value.value, str)
                    ):
                        continue
                    if hasattr(child, "lineno"):
                        lines.add(child.lineno)
    return lines


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    src_pkg = repo_root / "src" / "zapier_webhook_idempotency_lab"
    loader = unittest.TestLoader()
    suite = loader.discover(str(repo_root / "tests"), pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=1)

    tracer = trace.Trace(count=True, trace=False)
    result = tracer.runfunc(runner.run, suite)
    counts = tracer.results().counts

    executed_by_file: dict[Path, set[int]] = {}
    for (filename, lineno), hit_count in counts.items():
        if hit_count > 0:
            executed_by_file.setdefault(Path(filename).resolve(), set()).add(lineno)

    total_stmts = 0
    total_covered = 0
    file_cov: dict[str, dict[str, float | int]] = {}
    for py_file in sorted(src_pkg.glob("*.py")):
        resolved = py_file.resolve()
        exec_lines = executable_lines(resolved)
        hit_lines = executed_by_file.get(resolved, set()) & exec_lines
        total_stmts += len(exec_lines)
        total_covered += len(hit_lines)
        pct = round((len(hit_lines) / len(exec_lines)) * 100.0, 2) if exec_lines else 100.0
        file_cov[str(py_file.relative_to(repo_root))] = {
            "covered_lines": len(hit_lines),
            "num_statements": len(exec_lines),
            "percent_covered": pct,
        }

    overall_pct = round((total_covered / total_stmts) * 100.0, 2) if total_stmts else 100.0
    cov_payload = {
        "totals": {
            "covered_lines": total_covered,
            "num_statements": total_stmts,
            "percent_covered": overall_pct,
        },
        "files": file_cov,
    }
    (repo_root / "coverage.json").write_text(
        json.dumps(cov_payload, indent=2) + "\n", encoding="utf-8"
    )
    ts = ET.Element(
        "testsuite",
        name="zapier-webhook-idempotency-lab",
        tests=str(result.testsRun),
        failures=str(len(result.failures)),
        errors=str(len(result.errors)),
    )
    ET.ElementTree(ts).write(repo_root / "junit.xml", encoding="utf-8", xml_declaration=True)
    print(
        f"Ran {result.testsRun} tests | failures={len(result.failures)} "
        f"errors={len(result.errors)} | line coverage={overall_pct:.2f}% "
        f"({total_covered}/{total_stmts} statements)"
    )
    return 0 if result.wasSuccessful() and overall_pct >= 90.0 else 1


if __name__ == "__main__":
    sys.exit(main())
