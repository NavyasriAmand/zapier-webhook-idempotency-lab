"""Check repository hygiene: no em dashes, no secret tokens, no forbidden filenames."""

from __future__ import annotations

import re
import sys
from pathlib import Path

BINARY_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip"}
FORBIDDEN_WORDS = ("defense", "cheatsheet", "cheat_sheet", "interview_guide", "study_guide")
SECRET_PATTERNS = (
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
)


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    scanned = 0
    errors: list[str] = []
    for path in sorted(repo_root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(repo_root)
        if ".git" in rel.parts or "__pycache__" in rel.parts:
            continue
        scanned += 1
        lower_name = str(rel).lower()
        for word in FORBIDDEN_WORDS:
            if word in lower_name:
                errors.append(f"Forbidden filename pattern '{word}' in {rel}")
        if path.suffix.lower() in BINARY_EXTS:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "\u2014" in text:
            errors.append(f"Em dash found in {rel}")
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"Potential secret pattern found in {rel}")
    if errors:
        for err in errors:
            print(err)
        return 1
    print(f"Repository hygiene passed ({scanned} files scanned).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
