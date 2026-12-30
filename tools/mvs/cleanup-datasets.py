#!/usr/bin/env python3
"""Guarded removal of stale HERC02.BCPL.* research datasets (Cleanup milestone, K.3).

  plan     Collect a fresh read-only audit, classify, group the leftovers into
           families and print them.  Deletes nothing (the dry run).
  delete   One run: fresh audit, list every family in full, one upper-case Y
           per family, delete, then a second audit that must show every managed
           dataset still present.  Needs a quiet JES.  Never takes --folder.

Guards, enforced in code (and again when each JCL deck is made):
  - names start HERC02.BCPL., are in a known family, are audit class "leftover",
    are cataloged, are not in config/dspal.yaml, are not release-source sets;
  - every name is deleted explicitly, one DELETE per dataset, no wildcards;
  - a leftover that fits no family stops the run with nothing deleted;
  - the first non-zero return code stops the run;
  - host tape files are never touched.
`dspal rm` removes one PDS member and `purgebcpl` only managed datasets, so
whole-dataset removal of unmanaged names needs this tool: an owner-approved
exception to rule K4's wording.  TSO DELETE of a cataloged dataset scratches it
and removes its catalog entry in one command.
"""
from __future__ import annotations

import argparse
import copy
import importlib.util
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "HERC02.BCPL."
OLD_NAMES = {"ASM", "BCPLDEMO", "DEVOBJ", "INTCODE", "JCL", "LANGDEMO", "LIBRARY", "LOAD",
             "OBJ", "REGRESS", "SOURCE", "TEST"}
# Release producer source sets named in tools/distribution/create-release.
# REL.3 (owner decision 29 Dec 2026): the prepared payload sets (R3PREP) and the installed BC0007 candidate (R0007MR/NT/CB)
# are kept; they are reported with the release sets and are never deleted.
RELEASE_SOURCE = re.compile(r"^HERC02\.BCPL\.(TA\d+R\d+S|R3PREP|R0007(MR|NT|CB))\.")
REL3_TRIALS = {"R0006ST", "R0006MR", "R0006NT", "R0006CB", "R0007ST"}      # BC0006 integration run; BC0007 staging
INSTALL_TRIALS = {"R4CB", "R4MR", "R4NT", "T7CB", "T7MR", "T7NT",      # rc4 install and TA.7 acceptance
                  "TA2INS", "TA2R3I",                                      # rc2 and rc3 TA.2 installs
                  "TA3N1", "TA3N2", "TA3N3",                               # rc3 TA.3 recipient profiles
                  "X5CB", "X5MR", "X5NT"}                                  # post-release integration harness
STAGING_COPIES = {"TA2RB", "TA2STG", "X5ST"}      # BTnnnn tape staging and readback copies
TAPE_TESTS = {"TA1A", "TA1B", "TA4R1", "TPTEST", "TPOBJ"}
FAMILIES = [  # (key, description, third-qualifier test, note shown at the prompt)
    ("install-trials", "tape-install trials and acceptance copies (R4xx, T7xx, TA2INS, TA2R3I, TA3N1-3, X5CB/X5MR/X5NT)",
     lambda q: q[2] in INSTALL_TRIALS and len(q) > 3,
     "Recreatable from tapes BC0002 to BC0005, which stay on the host. No tool or test reads them; "
     "the producers that create such sets require them to be absent first."),
    ("tape-staging", "tape staging and readback copies (TA2RB, TA2STG, X5ST: BT0001 to BT0021)",
     lambda q: q[2] in STAGING_COPIES and len(q) == 4 and re.fullmatch(r"BT\d{4}", q[3]) is not None,
     "Intermediate copies made on the way to the tapes; the tapes stay on the host. ta2-stage-jcl "
     "needs the TA2STG namespace to be empty before it stages again."),
    ("tape-test", "tape round-trip tests (TA1A, TA1B, TA4R1, TPTEST, TPOBJ)",
     lambda q: q[2] in TAPE_TESTS,
     "Recreatable from the test tapes on the host. The legacy BCPL_TAPE_OBJECT_PDS override "
     "of prepare-runtime-pds-regression.py names TPOBJ.RESTORE; no suite uses it."),
    ("native-old", "October bootstrap NATIVE.* builds",
     lambda q: q[2] == "NATIVE",
     "Superseded by the managed BOOT.* datasets, which the rebuild recreates from Git."),
    ("rel3-trials", "REL.3 trial namespaces (BC0006 integration run: R0006ST/MR/NT/CB; BC0007 staging: R0007ST)",
     lambda q: q[2] in REL3_TRIALS and len(q) > 3,
     "Recreatable from tape BC0006 or BC0007, which stay on the host. The installed BC0007 candidate (R0007MR/NT/CB) "
     "and the prepared payload (R3PREP) are NOT in this list and are never deleted."),
    ("old-naming", "pre-M3 names that were KEPT ON PURPOSE (config comment: 'previous HERC02.BCPL.* datasets are not deleted')",
     lambda q: len(q) == 3 and q[2] in OLD_NAMES,
     "These were kept on purpose. Registered suites do not read them: BCPL_RUNTIME_PDS defaults to 1, "
     "which uses the managed BOOT_OBJ. Only the legacy BCPL_RUNTIME_PDS=0 reproduction mode and the "
     "tools/checks/prepare-runtime-object-* probes read HERC02.BCPL.OBJ(BLIB), and they could no longer run."),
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
    for key, _desc, test, _note in FAMILIES:
        if test(q):
            return key
    return None


def select(rows_classified, managed: set[str]):
    """Split audit rows into (by family, release-source, uncataloged, no-family)."""
    fams: dict[str, list[str]] = {k: [] for k, *_ in FAMILIES}
    release, uncataloged, nofam = [], [], []
    for r, kind, _why, incat in rows_classified:
        dsn = r["dsn"]
        if kind != "leftover" or not dsn.startswith(PREFIX) or dsn in managed:
            continue
        if RELEASE_SOURCE.match(dsn):
            release.append(dsn)
            continue
        fam = family_of(dsn)
        if fam is None:
            nofam.append(dsn)
        elif incat != "yes":
            uncataloged.append(dsn)
        else:
            fams[fam].append(dsn)
    return fams, release, uncataloged, nofam


def delete_deck(core, config, dsns: list[str], tag: str, managed: set[str]) -> str:
    """JCL for one family.  Re-checks every guard where the deck is made."""
    for d in dsns:
        if not (d.startswith(PREFIX) and re.fullmatch(r"[A-Z0-9@#$]{1,8}(\.[A-Z0-9@#$]{1,8})+", d)):
            raise ValueError(f"refusing name: {d}")
        if d in managed or RELEASE_SOURCE.match(d) or family_of(d) is None:
            raise ValueError(f"refusing protected or unknown name: {d}")
    lines = core.authenticated_job_card(config, "CLEANK3", "CLEANUP " + tag[:12].upper(), False)
    lines += ["//* DELETE THE LISTED STALE DATASETS ONLY (SCRATCH AND UNCATALOG)",
              "//DELETE   EXEC PGM=IKJEFT01", "//SYSTSPRT DD  SYSOUT=*", "//SYSTSIN  DD  *"]
    lines += [f" DELETE '{d}'" for d in dsns]
    lines.append("/*")
    return "\n".join(lines) + "\n"


CHUNK = 40            # datasets per delete job: short jobs, well inside the JES wait
JOB_WAIT_SECONDS = 300
IDLE_ATTEMPTS = 4
IDLE_WAIT_SECONDS = 20


def run_idle_check() -> tuple[str, str]:
    """('clear'|'busy'|'tool-error', text) from tools/reconstruction/jes-idle --live.

    jes-idle exits 2 both for an unclear system and for a usage error, so the
    verdict comes from its output: only the line it prints when two fresh idle
    responses were seen counts as clear; its own 'BLOCKED:' message means the
    system is busy or unclear; anything else is a tool error.
    """
    cp = subprocess.run([sys.executable, str(ROOT / "tools/reconstruction/jes-idle"), "--live", "--diagnose"],
                        cwd=ROOT, text=True, capture_output=True, check=False)
    return classify_idle(cp.returncode, cp.stdout or "", cp.stderr or "")


def classify_idle(rc: int, out: str, err: str) -> tuple[str, str]:
    text = out + err
    if rc == 0 and "Two fresh idle responses observed" in out:
        return "clear", text
    if "BLOCKED:" in text:
        return "busy", text
    return "tool-error", text


def wait_for_idle(attempts: int = IDLE_ATTEMPTS, wait: float = IDLE_WAIT_SECONDS, sleep=None) -> bool:
    """True only on a clear answer.  Unclear answers are shown and retried; a tool error stops at once."""
    for i in range(1, attempts + 1):
        verdict, text = run_idle_check()
        if verdict == "clear":
            print("JES idle check: clear")
            return True
        print(f"JES idle check {i}/{attempts}: {verdict}\n" + "\n".join("  " + l for l in text.splitlines()[:40]))
        if verdict == "tool-error":
            return False
        if i < attempts:
            (sleep or time.sleep)(wait)
    return False


def chunks(names: list[str], first_one: bool):
    """Delete-job batches; with first_one the very first job is a single-dataset canary."""
    rest = list(names)
    if first_one and rest:
        yield rest[:1]
        rest = rest[1:]
    for i in range(0, len(rest), CHUNK):
        yield rest[i:i + CHUNK]


def collect() -> Path | None:
    before = set((ROOT / "workarea").glob("mvs-audit-*"))
    rc = subprocess.run([sys.executable, str(ROOT / "tools/mvs/audit-datasets.py"), "collect"], cwd=ROOT).returncode
    new = sorted(set((ROOT / "workarea").glob("mvs-audit-*")) - before)
    return new[-1] if rc == 0 and new else None


def audit_folder(audit, core, config, folder: Path):
    vtoc_text = (folder / "listvtoc-report.txt").read_text(errors="replace")
    expected = [l.split()[0] for l in (folder / "volumes.txt").read_text().splitlines() if l.split()]
    steps = len(re.findall(r"IEHLIST\s+RC=\s*0000", vtoc_text))
    if steps != len(expected):
        raise RuntimeError(f"VTOC job incomplete ({steps} of {len(expected)} steps RC 0)")
    rows = audit.parse_vtoc(vtoc_text)
    _cat, _pristine, classified = audit.classified_rows(folder, rows, core, config)
    return rows, classified


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["plan", "delete"])
    ap.add_argument("--folder", help="plan only: reuse a collected audit folder")
    args = ap.parse_args()
    if args.mode == "delete" and args.folder:
        print("delete always starts from a fresh audit; --folder is for plan only", file=sys.stderr)
        return 2

    audit = load("tools/mvs/audit-datasets.py", "audit")
    core = audit.load_core()
    config = core.load_config()
    managed = audit.managed_names(core, config)

    folder = ROOT / args.folder if args.folder else collect()
    if folder is None:
        print("collect failed; nothing deleted", file=sys.stderr)
        return 2
    try:
        rows, classified = audit_folder(audit, core, config, folder)
    except RuntimeError as exc:
        print(f"{exc}; nothing deleted", file=sys.stderr)
        return 3
    fams, release, uncataloged, nofam = select(classified, managed)

    print(f"audit folder: {folder.name}\n")
    for key, desc, _t, _n in FAMILIES:
        print(f"{key:14} {len(fams[key]):4}  {desc}")
    print(f"\nrelease source and kept REL.3 sets (never deleted): {', '.join(sorted(release)) or 'none'}")
    print(f"skipped, not cataloged:              {', '.join(uncataloged) or 'none'}")
    if nofam:
        print("\nSTOP: leftovers that fit no known family (nothing will be deleted):", file=sys.stderr)
        for n in sorted(nofam):
            print("  " + n, file=sys.stderr)
        return 4
    plan_file = folder / "k3-plan.txt"
    plan_file.write_text("\n".join(f"{k}\t{n}" for k in fams for n in sorted(fams[k])) + "\n")
    print(f"full list of every name: {plan_file}")
    if args.mode == "plan":
        print("\nplan only; nothing was deleted.")
        return 0

    core.require_reader_ready(config)
    if not wait_for_idle():
        print("JES is not shown clear (or the idle tool failed); nothing deleted. Rerun when quiet.", file=sys.stderr)
        return 6
    _job0, _, inv_before = core.managed_inventory(config)
    existed = {k for k, v in inv_before.items() if v is not None}
    done: list[str] = []
    log = folder / "k3-deleted.txt"
    for key, desc, _t, note in FAMILIES:
        names = sorted(fams[key])
        if not names:
            continue
        listing = folder / f"k3-{key}.txt"
        listing.write_text("\n".join(names) + "\n")
        print(f"\n=== {key}: {len(names)} datasets (saved in {listing}) ===\n{desc}\n{note}\n")
        for n in names:
            print("  " + n)
        if input(f"\nDelete these {len(names)} datasets of family '{key}'? Type Y: ").strip() != "Y":
            print(f"skipped {key}")
            continue
        if not wait_for_idle():
            print("JES is not shown clear; nothing more deleted.", file=sys.stderr)
            return 6
        job_config = copy.deepcopy(config)
        job_config["runtime"]["completion_timeout"] = JOB_WAIT_SECONDS
        for part in chunks(names, first_one=not done):
            try:
                job, _ = core.submit_and_wait(job_config, delete_deck(core, job_config, part, key, managed), max_rc=0)
            except Exception as exc:  # first unexpected return code ends the run
                print(f"STOP: {exc}", file=sys.stderr)
                if done:
                    log.write_text("\n".join(done) + "\n")
                return 7
            print(f"deleted {len(part)} ({key}) in JOB {job}")
            done += part
            log.write_text("\n".join(done) + "\n")

    print("\n--- verification: fresh audit ---")
    time.sleep(3)
    folder2 = collect()
    if folder2 is None:
        print("verification collect failed; check the system by hand", file=sys.stderr)
        return 8
    try:
        rows2, classified2 = audit_folder(audit, core, config, folder2)
    except RuntimeError as exc:
        print(f"verification audit incomplete: {exc}; check the system by hand", file=sys.stderr)
        return 8
    present = {r["dsn"] for r in rows2}
    mine = sorted(managed & present)
    fams2, release2, unc2, nofam2 = select(classified2, managed)
    gone = [n for n in done if n in present]
    _j, _, inv_after = core.managed_inventory(config)
    lost = sorted(k for k in existed if inv_after.get(k) is None)
    print(f"managed datasets in the VTOCs: {len(mine)} of {len(managed)}; "
          f"lost since before the run: {', '.join(lost) or 'none'}")
    print(f"deleted names still present: {', '.join(gone) or 'none'}")
    left = {k: len(v) for k, v in fams2.items() if v}
    print(f"leftovers remaining by family: {left or 'none'}; release sets: {len(release2)}; unfamilied: {len(nofam2)}")
    print(f"evidence: {folder2}  deleted list: {log}")
    return 5 if (lost or gone or len(mine) != len(managed)) else 0


if __name__ == "__main__":
    sys.exit(main())
