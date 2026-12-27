#!/usr/bin/env python3
"""BSL library consistency check (BSL.4 rules I4 and I5). Offline, read-only.

Reads bcpl-standard-library/modules.yaml and checks that
  - every module's source starts with its SECTION and defines every exported routine,
  - the Global Number Registry has a row for every export, with the same number,
  - every export has a reference row in the library manual (docs/product/Reference-for-the-BCPL-Standard-Library.md),
  - every example source is shown in the manual, character for character, after
    '<!-- example: PATH -->' in a fenced block, and its '.expected' file the same way after
    '<!-- output: PATH -->',
  - every application and example names only sections that exist, and every example has its
    .expected file,
  - nothing in the library, its examples or the manual names the bench (HERC02).

  check_bsl_consistency.py            print problems; exit status 1 when there are any
"""
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[2]


def fenced(text, marker):
    """The fenced code blocks that follow each '<!-- marker: PATH -->' comment: {path: text}."""
    return {path: body for path, body in
            re.findall(rf"<!-- {marker}: (\S+) -->\n```\w*\n(.*?)```", text, re.S)}


def problems(root=ROOT):
    lib, bad = root / "bcpl-standard-library", []
    mods = yaml.safe_load((lib / "modules.yaml").read_text("ascii"))["modules"]
    names = {m["name"] for m in mods}
    registry = (root / "packaging/architecture/global-number-registry.md").read_text("utf-8")
    manual_path = root / "docs/product/Reference-for-the-BCPL-Standard-Library.md"
    manual = manual_path.read_text("utf-8") if manual_path.is_file() else ""
    if not manual:
        bad.append("the library manual docs/product/Reference-for-the-BCPL-Standard-Library.md is missing")
    for m in mods:
        src = (root / m["source"]).read_text("ascii")
        if not src.lstrip().startswith(f'SECTION "{m["name"]}"'):
            bad.append(f"{m['name']}: source does not start with SECTION \"{m['name']}\"")
        for e in m["exports"]:
            if not re.search(rf"(?m)^(LET|AND) {e['name']}\(", src):
                bad.append(f"{e['name']}: not defined in {m['source']}")
            if not re.search(rf"\| {e['name']} \| {e['global']} \|", registry):
                bad.append(f"{e['name']}: no registry row with G!{e['global']}")
            if manual and not re.search(rf"(?m)^\| [^|]*`{e['name']}\(", manual):
                bad.append(f"{e['name']}: no reference row in the manual")
    shown, outputs = fenced(manual, "example"), fenced(manual, "output")
    apps = yaml.safe_load((lib / "tests/apps.yaml").read_text("ascii"))["apps"]
    for a in apps:
        unknown = set(a["sections"]) - names
        if unknown:
            bad.append(f"{a['name']}: unknown sections {sorted(unknown)}")
        if a.get("kind") == "example":
            src, exp = a["source"], a["expected"]
            if not (root / exp).is_file():
                bad.append(f"{a['name']}: missing {exp}")
                continue
            if shown.get(src) != (root / src).read_text("ascii"):
                bad.append(f"{src}: the manual's copy differs from the file or is missing")
            if outputs.get(exp) != (root / exp).read_text("ascii"):
                bad.append(f"{exp}: the manual's output block differs from the file or is missing")
    files = [p for p in lib.rglob("*") if p.is_file() and p.name != "README.md"]
    for path in files + ([manual_path] if manual else []):
        if "HERC02" in path.read_text("utf-8", "replace"):
            bad.append(f"{path.relative_to(root)}: names the bench (HERC02)")
    return bad


def main():
    found = problems()
    for line in found:
        print("FAIL " + line)
    print(f"{'FAIL' if found else 'PASS'} BSL consistency ({len(found)} problems)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
