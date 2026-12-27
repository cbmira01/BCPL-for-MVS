#!/usr/bin/env python3
"""Read-only audit of the MVS dataset population (Cleanup milestone, C5).

Subcommands
  collect   Run on the bench.  Gathers evidence into a new workarea/ folder:
            DASD image files and hashes (host side, read-only), the online DASD
            volumes (operator display), one IDCAMS LISTCAT job and one IEHLIST
            LISTVTOC job.  No dataset is created, changed or deleted.
  classify  Offline.  Reads a collected folder and sorts every dataset into
            tk5, managed, project-leftover or unknown, with the evidence.

The audit never deletes anything.  Deletions are a later, separate proposal.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DSN_RE = re.compile(r"\b[A-Z@#$][A-Z0-9@#$]{0,7}(?:\.[A-Z@#$][A-Z0-9@#$]{0,7})+\b")
VOLSER_RE = re.compile(r"^[A-Z0-9@#$]{1,6}$")
# Name prefixes that belong to the TK5 distribution by convention; used only as
# a weak hint when no pristine-volume comparison is available.
TK5_PREFIXES = ("SYS1.", "SYS2.", "SYSGEN.", "CBT.", "ISP.", "IMON.", "TSOUSR.")


def load_core():
    path = ROOT / "tools" / "datasets" / "dspal-core.py"
    spec = importlib.util.spec_from_file_location("dspal_core", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def online_dasd_volumes(console_text: str) -> list[tuple[str, str]]:
    """Volume serials from a `D U,DASD,ONLINE` style display.

    A row has a unit address, a device type, a status and then the volser, for
    example `150 3350 O PUB000 PRIV/RSDNT`.  Rows that do not look like that
    are ignored.
    """
    found: list[tuple[str, str]] = []
    for line in console_text.splitlines():
        parts = line.split()
        for i in range(len(parts) - 3):
            unit, devtype, status, volser = parts[i : i + 4]
            if (re.fullmatch(r"[0-9A-F]{3,4}", unit)
                    and re.fullmatch(r"3[0-9]{3}|2[0-9]{3}", devtype)
                    and status in ("O", "A", "ONLINE")
                    and VOLSER_RE.fullmatch(volser)
                    and not volser.isdigit()):
                if volser not in [v for v, _ in found]:
                    found.append((volser, devtype))
                break
    return found


def catalog_deck(core, config) -> str:
    lines = core.authenticated_job_card(config, "AUDCAT", "MVS AUDIT CATALOG", False)
    lines += [
        "//* READ-ONLY: LIST THE CATALOG, CHANGES NOTHING",
        "//LISTCAT  EXEC PGM=IDCAMS",
        "//SYSPRINT DD  SYSOUT=*",
        "//SYSIN    DD  *",
        "  LISTCAT ALL",
        "/*",
    ]
    return "\n".join(lines) + "\n"


def vtoc_deck(core, config, volumes: list[tuple[str, str]]) -> str:
    lines = core.authenticated_job_card(config, "AUDVTOC", "MVS AUDIT VTOC", False)
    lines.append("//* READ-ONLY: LIST EACH ONLINE VOLUME'S VTOC, CHANGES NOTHING")
    for n, (vol, devtype) in enumerate(volumes, 1):
        lines += [
            f"//V{n:03d}     EXEC PGM=IEHLIST",
            "//SYSPRINT DD  SYSOUT=*",
            f"//DD1      DD  UNIT=SYSDA,VOL=SER={vol},DISP=OLD",
            "//SYSIN    DD  *",
            f"  LISTVTOC VOL={devtype}={vol}",
            "/*",
        ]
    return "\n".join(lines) + "\n"


def run(cmd: list[str]) -> str:
    cp = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
    return f"$ {' '.join(cmd)}\n[rc {cp.returncode}]\n{cp.stdout}{cp.stderr}"


def cmd_collect(args) -> int:
    core = load_core()
    config = core.load_config()
    core.require_reader_ready(config)
    out = ROOT / "workarea" / ("mvs-audit-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    out.mkdir(parents=True)
    container = config["runtime"]["docker_container"]

    host = [run(["docker", "exec", container, "ls", "-l", "--time-style=full-iso", "/tk5/dasd", "/tk5/dasd.usr"]),
            run(["docker", "exec", container, "ls", "-l", "--time-style=full-iso", "/tk5/tape"])]
    if not args.no_hash:
        host.append(run(["docker", "exec", container, "sh", "-c",
                         "sha256sum /tk5/dasd/* /tk5/dasd.usr/* 2>/dev/null"]))
        host.append("# pristine image copy (a throwaway container; the running one is untouched)\n"
                    + run(["docker", "run", "--rm", "--entrypoint", "sh", "mvs38j-tk5:local", "-c",
                           "sha256sum /tk5/dasd/* 2>/dev/null"]))
    (out / "host-dasd-files.txt").write_text("\n".join(host))
    print(f"host listing written to {out / 'host-dasd-files.txt'}")

    console = run([str(ROOT / "tools/mvs/mvs-console"), "mvs", "D U,DASD,ONLINE"])
    (out / "console-dasd-online.txt").write_text(console)
    volumes = ([tuple(v.split(":")) for v in args.volumes.split(",")] if args.volumes
               else online_dasd_volumes(console))
    if not volumes:
        print("no online DASD volumes parsed; see console-dasd-online.txt, or pass --volumes A,B", file=sys.stderr)
        return 2
    (out / "volumes.txt").write_text("\n".join(f"{v} {t}" for v, t in volumes) + "\n")
    print("volumes:", " ".join(v for v, _ in volumes))

    job, summary = core.submit_and_wait(config, catalog_deck(core, config), max_rc=4)
    (out / "listcat-report.txt").write_text(core.job_report(job))
    print(f"catalog job {job} done")
    job, summary = core.submit_and_wait(config, vtoc_deck(core, config, volumes), max_rc=8)
    (out / "listvtoc-report.txt").write_text(core.job_report(job))
    print(f"vtoc job {job} done")
    print(f"evidence folder: {out}")
    print(f"next: python3 tools/mvs/audit-datasets.py classify {out.relative_to(ROOT)}")
    return 0


def repo_evidence() -> dict[str, str]:
    """Dataset-like names in the current tree and in all of history, with one source each."""
    seen: dict[str, str] = {}
    cp = subprocess.run(["git", "grep", "-I", "-h", "-o", "-E",
                         r"[A-Z@#$][A-Z0-9@#$]{0,7}(\.[A-Z@#$][A-Z0-9@#$]{0,7})+", "--", ".", ":!workarea"],
                        cwd=ROOT, text=True, capture_output=True, check=False)
    for tok in cp.stdout.split():
        seen.setdefault(tok, "current tree")
    cp = subprocess.run(["git", "log", "--all", "--format=", "-p", "-G", r"HERC0[0-9]\.|BCPL\."],
                        cwd=ROOT, text=True, capture_output=True, check=False, errors="replace")
    for tok in DSN_RE.findall(cp.stdout):
        seen.setdefault(tok, "git history")
    return seen


def managed_names(core, config) -> set[str]:
    return {core.full_dsn(config, spec).upper() for spec in config["datasets"].values()}


def classify_one(dsn: str, managed: set[str], evidence: dict[str, str],
                 pristine_volumes: set[str], volume: str | None) -> tuple[str, str]:
    if dsn in managed:
        return "managed", "listed in config/dspal.yaml"
    if volume and volume in pristine_volumes:
        return "tk5", f"volume {volume} is byte-identical to the image copy"
    if dsn.startswith(TK5_PREFIXES):
        return "tk5", "TK5 name prefix (weak hint; verify)"
    if dsn in evidence:
        return "leftover", f"named in the repo ({evidence[dsn]}) but not managed"
    return "unknown", "no evidence either way; never proposed for deletion"


def pristine_from_hashes(text: str) -> set[str]:
    """Volumes whose running file hash equals the image copy (needs both lists)."""
    parts = text.split("# pristine image copy", 1)
    if len(parts) != 2:
        return set()
    def table(chunk: str) -> dict[str, str]:
        rows = {}
        for m in re.finditer(r"^([0-9a-f]{64})\s+\S*/([^/\s]+)$", chunk, re.M):
            rows[m.group(2)] = m.group(1)
        return rows
    running, image = table(parts[0]), table(parts[1])
    return {name.split(".")[0].upper() for name, h in running.items() if image.get(name) == h}


def parse_datasets(listcat: str, listvtoc: str) -> tuple[dict[str, set[str]], set[str]]:
    """(dsn -> volumes from the VTOCs, dsn set from the catalog)."""
    vtoc: dict[str, set[str]] = {}
    volume = None
    for line in listvtoc.splitlines():
        m = re.search(r"VOLUME SERIAL NUMBER IS\s+(\S+)|VOL(?:UME)?\s*=?\s*SER\s*=?\s*(\S+)", line, re.I)
        if m:
            volume = (m.group(1) or m.group(2)).upper().strip(".,")
        for dsn in DSN_RE.findall(line):
            if volume:
                vtoc.setdefault(dsn, set()).add(volume)
    cat = set()
    for line in listcat.splitlines():
        m = re.match(r"\s*(?:NONVSAM|CLUSTER|DATA|INDEX|GDG|ALIAS|USERCATALOG)\s*-+\s*(\S+)", line)
        if m and DSN_RE.fullmatch(m.group(1)):
            cat.add(m.group(1))
    return vtoc, cat


def cmd_classify(args) -> int:
    folder = Path(args.folder)
    if not folder.is_absolute():
        folder = ROOT / folder
    core = load_core()
    config = core.load_config()
    listcat = (folder / "listcat-report.txt").read_text(errors="replace")
    listvtoc = (folder / "listvtoc-report.txt").read_text(errors="replace")
    hosttxt = (folder / "host-dasd-files.txt").read_text(errors="replace") if (folder / "host-dasd-files.txt").exists() else ""
    pristine = pristine_from_hashes(hosttxt)
    vtoc, cat = parse_datasets(listcat, listvtoc)
    managed = managed_names(core, config)
    evidence = repo_evidence()
    rows = []
    for dsn in sorted(set(vtoc) | cat):
        vols = sorted(vtoc.get(dsn, ()))
        vol = vols[0] if len(vols) == 1 else None
        kind, why = classify_one(dsn, managed, evidence, pristine, vol)
        where = "vtoc+catalog" if dsn in vtoc and dsn in cat else ("vtoc only (UNCATALOGED)" if dsn in vtoc else "catalog only (NO DATASET)")
        rows.append((kind, dsn, ",".join(vols) or "-", where, why))
    order = {"leftover": 0, "unknown": 1, "managed": 2, "tk5": 3}
    rows.sort(key=lambda r: (order[r[0]], r[1]))
    lines = ["# MVS dataset audit (read-only)", "",
             f"Collected folder: `{folder.name}`. Pristine volumes found: {', '.join(sorted(pristine)) or 'none (no hash comparison)'}.", "",
             "| class | dataset | volume | in | evidence |", "| --- | --- | --- | --- | --- |"]
    lines += [f"| {k} | {d} | {v} | {w} | {y} |" for k, d, v, w, y in rows]
    counts = {k: sum(1 for r in rows if r[0] == k) for k in order}
    lines += ["", "Counts: " + ", ".join(f"{k} {n}" for k, n in counts.items()),
              "", "Nothing here is a deletion proposal. Leftovers need the owner's review; unknown is never proposed."]
    (folder / "audit.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[-3:-1]))
    print(f"report: {folder / 'audit.md'}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect", help="gather evidence on the bench (read-only)")
    c.add_argument("--no-hash", action="store_true", help="skip DASD file hashing")
    c.add_argument("--volumes", help="override: VOLSER:TYPE,... e.g. PUB000:3350")
    c.set_defaults(fn=cmd_collect)
    k = sub.add_parser("classify", help="classify a collected folder (offline)")
    k.add_argument("folder")
    k.set_defaults(fn=cmd_classify)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
