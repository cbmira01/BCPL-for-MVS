#!/usr/bin/env python3
"""Guarded removal of stale HERC02.BCPL.* research datasets (Cleanup milestone, K.3).

  plan     Collect a fresh read-only audit, classify, group the leftovers into
           families and print counts.  Deletes nothing.  This is the dry run.
  delete   Same plan, then for each family asks for an upper-case Y and deletes
           that family's datasets with one TSO DELETE job.

Guards, all enforced in code:
  - only names starting HERC02.BCPL., and only audit class "leftover";
  - never a name in config/dspal.yaml, never the protected names below;
  - a leftover that fits no known family stops the run (nothing is deleted);
  - names the catalog does not know are skipped and reported, never guessed at;
  - afterwards every managed dataset that existed before must still exist;
  - host tape files are never touched.
`dspal rm` removes one PDS member and `purgebcpl` only managed datasets, so
whole-dataset removal of unmanaged names needs this tool: an owner-approved
exception to rule K4's wording (the Y per family and the listing remain).
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "HERC02.BCPL."
# Named by suite 005 fixtures 069/070 (prepare-linkage.py); kept until the owner
# has shown those tests do not read them.
PROTECTED = {"HERC02.BCPL.OBJ", "HERC02.BCPL.ASM"}
OLD_NAMES = {"ASM", "BCPLDEMO", "DEVOBJ", "INTCODE", "JCL", "LANGDEMO", "LIBRARY", "LOAD",
             "OBJ", "REGRESS", "SOURCE", "TEST"}
FAMILIES = [  # (key, description, third-qualifier test, minimum qualifiers)
    ("trial-install", "trial installs from the rc4 and tooltest1 tapes (R4xx, T7xx)",
     lambda q: re.fullmatch(r"[RT]\d[A-Z]{2}", q[2]) is not None and len(q) > 3),
    ("tape-test", "tape round-trip tests (TA*, TP*, TO*)",
     lambda q: re.fullmatch(r"TA\w*|TP\w+|TO\w+", q[2]) is not None),
    ("native-old", "October bootstrap NATIVE.* builds",
     lambda q: q[2] == "NATIVE"),
    ("old-naming", "pre-M3 names kept on purpose (config comment, M3 migration)",
     lambda q: len(q) == 3 and q[2] in OLD_NAMES),
]


def load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def family_of(dsn: str) -> str | None:
    q = dsn.split(".")
    if len(q) < 3:
        return None
    for key, _, test in FAMILIES:
        if test(q):
            return key
    return None


def select(rows_classified, managed: set[str]):
    """Split audit rows into (by family, protected, uncataloged, no-family)."""
    fams: dict[str, list[str]] = {k: [] for k, _, _ in FAMILIES}
    protected, uncataloged, nofam = [], [], []
    for r, kind, _why, incat in rows_classified:
        dsn = r["dsn"]
        if kind != "leftover" or not dsn.startswith(PREFIX) or dsn in managed:
            continue
        if dsn in PROTECTED:
            protected.append(dsn)
            continue
        fam = family_of(dsn)
        if fam is None:
            nofam.append(dsn)
        elif incat != "yes":
            uncataloged.append(dsn)
        else:
            fams[fam].append(dsn)
    return fams, protected, uncataloged, nofam


def delete_deck(core, config, dsns: list[str], tag: str) -> str:
    for d in dsns:
        assert d.startswith(PREFIX) and re.fullmatch(r"[A-Z0-9@#$.]+", d), d
    lines = core.authenticated_job_card(config, "CLEANK3", "CLEANUP " + tag[:12].upper(), False)
    lines += ["//* DELETE THE LISTED STALE DATASETS ONLY", "//DELETE   EXEC PGM=IKJEFT01",
              "//SYSTSPRT DD  SYSOUT=*", "//SYSTSIN  DD  *"]
    lines += [f" DELETE '{d}'" for d in dsns]
    lines.append("/*")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["plan", "delete"])
    ap.add_argument("--folder", help="reuse an existing collected audit folder instead of collecting")
    args = ap.parse_args()

    audit = load("tools/mvs/audit-datasets.py", "audit")
    core = audit.load_core()
    config = core.load_config()

    if args.folder:
        folder = ROOT / args.folder
    else:
        before = set((ROOT / "workarea").glob("mvs-audit-*"))
        rc = subprocess.run([sys.executable, str(ROOT / "tools/mvs/audit-datasets.py"), "collect"], cwd=ROOT).returncode
        new = sorted(set((ROOT / "workarea").glob("mvs-audit-*")) - before)
        if rc != 0 or not new:
            print("collect failed; nothing deleted", file=sys.stderr)
            return 2
        folder = new[-1]
    vtoc_text = (folder / "listvtoc-report.txt").read_text(errors="replace")
    expected = [l.split()[0] for l in (folder / "volumes.txt").read_text().splitlines() if l.split()]
    rows = audit.parse_vtoc(vtoc_text)
    unlisted = [v for v in expected if v not in {r["volume"] for r in rows}]
    steps = len(re.findall(r"IEHLIST\s+RC=\s*0000", vtoc_text))
    if steps != len(expected):
        print(f"VTOC job incomplete ({steps} of {len(expected)} steps RC 0); nothing deleted", file=sys.stderr)
        return 3
    if unlisted:
        print("note: no dataset rows on " + " ".join(unlisted) + " (empty or system-only; accepted by the owner's audit review)")
    _cat, _pristine, classified = audit.classified_rows(folder, rows, core, config)
    managed = audit.managed_names(core, config)
    fams, protected, uncataloged, nofam = select(classified, managed)

    print(f"audit folder: {folder.name}\n")
    for key, desc, _ in FAMILIES:
        names = sorted(fams[key])
        print(f"{key:14} {len(names):4}  {desc}")
        for n in names[:4]:
            print(f"                      {n}")
        if len(names) > 4:
            print(f"                      ... and {len(names) - 4} more")
    print(f"\nprotected (never deleted): {', '.join(sorted(protected)) or 'none present'}")
    print(f"skipped, not cataloged:    {', '.join(uncataloged) or 'none'}")
    if nofam:
        print("\nSTOP: leftovers that fit no known family (nothing will be deleted):", file=sys.stderr)
        for n in sorted(nofam):
            print("  " + n, file=sys.stderr)
        return 4
    (folder / "k3-plan.txt").write_text("\n".join(f"{k}\t{n}" for k in fams for n in sorted(fams[k])) + "\n")
    print(f"full list: {folder / 'k3-plan.txt'}")
    if args.mode == "plan":
        print("\nplan only; nothing was deleted.")
        return 0

    core.require_reader_ready(config)
    job0, _, inv_before = core.managed_inventory(config)
    existed = {k for k, v in inv_before.items() if v is not None}
    done: list[str] = []
    for key, desc, _ in FAMILIES:
        names = sorted(fams[key])
        if not names:
            continue
        if input(f"\nDelete {len(names)} datasets of family '{key}' ({desc})? Type Y: ").strip() != "Y":
            print(f"skipped {key}")
            continue
        job, _ = core.submit_and_wait(config, delete_deck(core, config, names, key), max_rc=0)
        print(f"deleted {len(names)} ({key}) in JOB {job}")
        done += names
        (folder / "k3-deleted.txt").write_text("\n".join(done) + "\n")
    job1, _, inv_after = core.managed_inventory(config)
    lost = sorted(k for k in existed if inv_after.get(k) is None)
    print(f"\nmanaged datasets present before {len(existed)}, lost {len(lost)}: {', '.join(lost) or 'none'}")
    return 5 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
