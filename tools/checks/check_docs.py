#!/usr/bin/env python3
"""Offline documentation checks (Cleanup K.1). Read-only.

Rules checked:
  D1  no zero-byte Markdown file under docs/
  D2  every relative Markdown link in the checked files resolves to a file
  D3  files in docs/product and docs/project use a Diataxis prefix:
      Tutorial-on-, How-to-, Explanation-of-, Reference-for-
  D4  every docs/product and docs/project manual is linked from docs/README.md

Checked files: docs/**/*.md, README.md, packaging/applications/*.md,
tools/**/README.md. Historical records under packaging/archive and
packaging/milestones are not link-checked (they are evidence, not live text).

Exit 0 when clean, 1 when a rule fails. `--report` prints findings only.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PREFIXES = ("Tutorial-on-", "How-to-", "Explanation-of-", "Reference-for-")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def checked_files(root):
    seen = set()
    patterns = ["docs/**/*.md", "README.md", "packaging/applications/*.md", "tools/**/README.md"]
    for pat in patterns:
        for p in root.glob(pat):
            if p.is_file():
                seen.add(p)
    return sorted(seen)


def strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def check(root=ROOT):
    problems = []
    for p in sorted((root / "docs").rglob("*.md")):
        if p.stat().st_size == 0:
            problems.append(("D1", str(p.relative_to(root)), "zero-byte file"))
    for p in checked_files(root):
        if p.stat().st_size == 0:
            continue
        text = strip_code(p.read_text("utf-8", errors="replace"))
        for target in LINK.findall(text):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            path = target.split("#", 1)[0]
            if not path:
                continue
            dest = (p.parent / path).resolve()
            if not dest.exists():
                problems.append(("D2", str(p.relative_to(root)), "broken link: " + target))
    readme = root / "docs/README.md"
    readme_text = readme.read_text("utf-8") if readme.exists() else ""
    for sub in ("product", "project"):
        for p in sorted((root / "docs" / sub).glob("*.md")):
            if not p.name.startswith(PREFIXES):
                problems.append(("D3", str(p.relative_to(root)), "name lacks a Diataxis prefix"))
            if (sub + "/" + p.name) not in readme_text:
                problems.append(("D4", str(p.relative_to(root)), "not linked from docs/README.md"))
    return problems


def main(argv):
    problems = check()
    for rule, path, msg in problems:
        print("%s %s: %s" % (rule, path, msg))
    print("%d finding(s)" % len(problems))
    return 0 if not problems or "--report" in argv else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
