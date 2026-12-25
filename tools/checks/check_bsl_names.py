#!/usr/bin/env python3
"""BSL export name check (BSL.2 rule M1). Offline, read-only.

Rejects a library export whose name
  - is a reserved word of the Cambridge language (read from the native compiler's lexer table),
  - is a LIBHDR global or manifest name,
  - is exported twice, by one module or two,
  - is not 1 to 11 characters of upper case letters and digits starting with a letter,
and checks that no global number is used twice, that every module and member name is at most 8
characters, and that a header declares exactly the numbers the manifest lists.

  check_bsl_names.py            check bcpl-standard-library/modules.yaml
"""
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[2]
LEX = ROOT / "native-cambridge-compiler/members/lex"
LIBHDR = ROOT / "core-runtime/headers/libhdr"
MODULES = ROOT / "bcpl-standard-library/modules.yaml"
NAME = re.compile(r"[A-Z][A-Z0-9]{0,10}")


def reserved_words(lex_text):
    """Words the lexer enters in its keyword table: the D("...") strings in the member."""
    words = set()
    for block in re.findall(r'D\("(.*?)"\)', lex_text, re.S):
        words.update(w for w in re.split(r"[/*\s]+", block) if re.fullmatch(r"[A-Z]+", w))
    return words


def libhdr_names(text):
    names = set(re.findall(r"\b([A-Z][A-Z0-9]*)\s*:\s*\d+", text))
    names.update(re.findall(r"\b([A-Z][A-Z0-9]*)\s*=", text))
    return names


def header_globals(path):
    out = {}
    for block in re.findall(r"GLOBAL\s*\$\((.*?)\$\)", Path(path).read_text("ascii"), re.S):
        out.update({n: int(v) for n, v in re.findall(r"(\w+)\s*:\s*(\d+)", block)})
    return out


def check(modules, reserved, libhdr, root=ROOT):
    """Return a list of problems (empty when the manifest is clean)."""
    problems, seen_names, seen_numbers = [], {}, {}
    for m in modules:
        if not 1 <= len(m["name"]) <= 8:
            problems.append(f"{m['name']}: section name longer than 8 characters")
        for h in m["headers"]:
            if not 1 <= len(h["member"]) <= 8:
                problems.append(f"{h['member']}: member name longer than 8 characters")
        declared = {}
        for h in m["headers"]:
            declared.update(header_globals(root / h["source"]))
        wanted = {e["name"]: e["global"] for e in m["exports"]}
        if declared != wanted:
            problems.append(f"{m['name']}: headers declare {sorted(declared.items())}, manifest lists {sorted(wanted.items())}")
        for e in m["exports"]:
            name, number = e["name"], e["global"]
            if not NAME.fullmatch(name):
                problems.append(f"{name}: not 1 to 11 upper case letters and digits")
            if name in reserved:
                problems.append(f"{name}: reserved word of the language")
            if name in libhdr:
                problems.append(f"{name}: already a LIBHDR name")
            if name in seen_names:
                problems.append(f"{name}: exported twice ({seen_names[name]} and {m['name']})")
            if number in seen_numbers:
                problems.append(f"G!{number}: used by {seen_numbers[number]} and {name}")
            seen_names[name], seen_numbers[number] = m["name"], name
    return problems


def main():
    modules = yaml.safe_load(MODULES.read_text("ascii"))["modules"]
    reserved = reserved_words(LEX.read_text("ascii", "replace"))
    if not {"ABS", "REM", "LSHIFT", "VALOF"} <= reserved:
        raise SystemExit("FAIL BSL names: the reserved-word table was not read from the lexer")
    problems = check(modules, reserved, libhdr_names(LIBHDR.read_text("ascii", "replace")))
    if problems:
        raise SystemExit("FAIL BSL names:\n  " + "\n  ".join(problems))
    count = sum(len(m["exports"]) for m in modules)
    print(f"PASS BSL names: {count} exports in {len(modules)} modules, {len(reserved)} reserved words checked")


if __name__ == "__main__":
    main()
