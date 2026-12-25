#!/usr/bin/env python3
"""BSL section address table generator (host tool for the repository build; BSL.1 rule R8).

Writes the assembler source of the per-application BCPLSTB table the NCC.0 design links with
an application: one A(section) word per library section the application uses.

  bsl_table.py APP            print the table for APP from tests/apps.yaml
  bsl_table.py --sections A,B print the table for the named sections

A tape recipient with only MVS writes the same few lines by hand (see the library manual)."""
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[2]
APPS = ROOT / "bcpl-standard-library/tests/apps.yaml"


def table_source(sections):
    """Assembler text for a section address table over the given section names."""
    names = list(sections)
    if not names or len(set(names)) != len(names):
        raise ValueError("a table needs one or more distinct sections")
    for name in names:
        if not (1 <= len(name) <= 8 and name.isalnum() and name[0].isalpha() and name.isupper()):
            raise ValueError(f"bad section name {name!r}")
    return ("BCPLSTB  CSECT\n         ENTRY BSECBEG,BSECEND\n"
            f"         EXTRN {','.join(names)}\n"
            "BSECBEG  DS    0F\n"
            + "".join(f"         DC    A({n})\n" for n in names)
            + "BSECEND  EQU   *\n         END   BCPLSTB\n")


def load_apps(path=APPS):
    return {a["name"]: a for a in yaml.safe_load(Path(path).read_text("ascii"))["apps"]}


def main(argv):
    if len(argv) == 3 and argv[1] == "--sections":
        sys.stdout.write(table_source(argv[2].split(",")))
    elif len(argv) == 2 and argv[1] in load_apps():
        sys.stdout.write(table_source(load_apps()[argv[1]]["sections"]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
