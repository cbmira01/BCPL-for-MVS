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


UNIT_RE = re.compile(r"\b([0-9A-F]{3,4})\s+(3[0-9]{3})\s+([A-Z])\s+([A-Z0-9@#$]{1,6})\s+[A-Z]+/[A-Z]+")


def online_dasd_volumes(console_text: str) -> list[tuple[str, str]]:
    """(volser, device type) for every unit row of a `D U,DASD,ONLINE` display.

    The console prints two units per line, for example
    `190  3390 O       TSO001 STRG/RSDNT 191  3390 O       TSO002 STRG/RSDNT`,
    and echoes lines more than once; each volume is returned once.
    """
    found: list[tuple[str, str]] = []
    for line in console_text.splitlines():
        for m in UNIT_RE.finditer(line):
            volser, devtype = m.group(4), m.group(2)
            if volser not in [v for v, _ in found]:
                found.append((volser, devtype))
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


def alias_names(listcat_text: str) -> list[str]:
    names: list[str] = []
    for line in listcat_text.splitlines():
        m = re.match(r"\s*ALIAS\s*-{3,}\s*([A-Z@#$][A-Z0-9@#$]{0,7})\s*$", line)
        if m and m.group(1) not in names:
            names.append(m.group(1))
    return names


def alias_catalog_deck(core, config, aliases: list[str]) -> str:
    """Names under each alias, found through the normal catalog search, so
    datasets cataloged in user catalogs are listed too."""
    lines = core.authenticated_job_card(config, "AUDUCAT", "MVS AUDIT USER CAT", False)
    lines += ["//* READ-ONLY: LIST NAMES UNDER EACH ALIAS, CHANGES NOTHING",
              "//LISTCAT  EXEC PGM=IDCAMS", "//SYSPRINT DD  SYSOUT=*", "//SYSIN    DD  *"]
    lines += [f"  LISTCAT LEVEL({a})" for a in aliases]
    lines.append("/*")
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
    # The original volumes' contents, listed offline with the image's own tool.
    (out / "image-dasdls.txt").write_text(run(["docker", "run", "--rm", "--entrypoint", "sh", "mvs38j-tk5:local", "-c",
        'for f in /tk5/dasd/*.[0-9]*; do echo "## $f"; dasdls "$f" 2>&1; done']))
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
    aliases = alias_names((out / "listcat-report.txt").read_text(errors="replace"))
    if aliases:
        job, summary = core.submit_and_wait(config, alias_catalog_deck(core, config, aliases), max_rc=8)
        (out / "listalias-report.txt").write_text(core.job_report(job))
        print(f"alias catalog job {job} done ({len(aliases)} aliases)")
    job, summary = core.submit_and_wait(config, vtoc_deck(core, config, volumes), max_rc=8)
    (out / "listvtoc-report.txt").write_text(core.job_report(job))
    print(f"vtoc job {job} done")
    print(f"evidence folder: {out}")
    print(f"next: python3 tools/mvs/audit-datasets.py classify {out.relative_to(ROOT)}")
    return 0


def repo_evidence() -> dict[str, str]:
    """Dataset-like names in the current tree (first file) and in history."""
    seen: dict[str, str] = {}
    cp = subprocess.run(["git", "grep", "-I", "-o", "-E",
                         r"[A-Z@#$][A-Z0-9@#$]{0,7}(\.[A-Z@#$][A-Z0-9@#$]{0,7})+", "--", ".", ":!workarea",
                         ":!packaging/milestones/cleanup"],
                        cwd=ROOT, text=True, capture_output=True, check=False)
    for line in cp.stdout.splitlines():
        path, _, tok = line.rpartition(":")
        seen.setdefault(tok, f"tree: {path}")
    cp = subprocess.run(["git", "log", "--all", "--format=", "-p", "-G", r"HERC0[0-9]\.|BCPL\."],
                        cwd=ROOT, text=True, capture_output=True, check=False, errors="replace")
    for tok in DSN_RE.findall(cp.stdout):
        seen.setdefault(tok, "git history")
    return seen


def managed_names(core, config) -> set[str]:
    return {core.full_dsn(config, spec).upper() for spec in config["datasets"].values()}


VTOC_ROW = re.compile(r"^(\S+)\s+(\d{5})\s+(\d{5})\s+([A-Z][A-Z -]*?)\s+(\d{5})\s+(\S{1,6})\s+(\d{5})\s+(\S+)\s*$")
JOBTEMP = re.compile(r"^SYS\d{5}\.")
PROJECT_ERA = dt.date(2026, 1, 1)  # the image dates from 2023; this project began in 2026


def created(dddyy: str) -> dt.date | None:
    """IEHLIST prints the creation date as dddyy, for example 27926 = day 279 of 2026."""
    try:
        ddd, yy = int(dddyy[:3]), int(dddyy[3:])
        return dt.date(2000 + yy, 1, 1) + dt.timedelta(days=ddd - 1)
    except ValueError:
        return None


def parse_vtoc(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        m = VTOC_ROW.match(line.strip())
        if m:
            rows.append({"dsn": m.group(1), "created": created(m.group(2)), "dsorg": m.group(4),
                         "extents": int(m.group(5)), "volume": m.group(6)})
    return rows


def parse_catalog(text: str) -> set[str]:
    cat = set()
    for line in text.splitlines():
        m = re.match(r"\s*([A-Z]+)\s*-{3,}\s*(\S+)\s*$", line)
        if m and m.group(1) not in ("ALIAS", "ASSOCIATIONS") and DSN_RE.fullmatch(m.group(2)):
            cat.add(m.group(2))
    return cat


def parse_image_names(text: str) -> dict[str, set[str]]:
    """Dataset names per original-image volume file from the `dasdls` listing."""
    out: dict[str, set[str]] = {}
    cur = None
    for line in text.splitlines():
        m = re.match(r"## .*/([^/.]+)\.\d+$", line)
        if m:
            cur = m.group(1).upper()
            continue
        if cur:
            for d in DSN_RE.findall(line):
                out.setdefault(cur, set()).add(d)
    return out


def pristine_from_hashes(text: str) -> set[str]:
    parts = text.split("# pristine image copy", 1)
    if len(parts) != 2:
        return set()

    def table(chunk: str) -> dict[str, str]:
        return {m.group(2): m.group(1) for m in re.finditer(r"^([0-9a-f]{64})\s+\S*/([^/\s]+)$", chunk, re.M)}
    running, image = table(parts[0]), table(parts[1])
    return {n.split(".")[0].upper() for n, h in running.items() if image.get(n) == h and "." in n}


def classify_one(row: dict, managed: set[str], evidence: dict[str, str], pristine: set[str],
                 image_names: set[str], today: dt.date) -> tuple[str, str]:
    dsn, vol, when = row["dsn"], row["volume"], row["created"]
    stamp = when.isoformat() if when else "no date"
    if dsn in managed:
        return "managed", "listed in config/dspal.yaml"
    if JOBTEMP.match(dsn):
        return "jobtemp", f"job temporary name, created {stamp}" + (" (TODAY, may be in use)" if when == today else "")
    if vol in pristine:
        return "tk5", f"volume {vol} is byte-identical to the image"
    if dsn in image_names:
        return "tk5", "listed in the original image's volume"
    if dsn in evidence and dsn.startswith("HERC02.BCPL."):
        return "leftover", f"created {stamp}; {evidence[dsn]}"
    if when and when >= PROJECT_ERA and dsn.startswith("HERC02.BCPL."):
        return "leftover", f"created {stamp}, after the 2023 image; not in repo evidence"
    if dsn.startswith(TK5_PREFIXES):
        return "tk5", "TK5 name prefix (weak hint)"
    return "unknown", f"created {stamp}; no evidence; never proposed for deletion"


def prefix(dsn: str) -> str:
    return ".".join(dsn.split(".")[:2]) if dsn.count(".") >= 2 else dsn.split(".")[0]


def tape_lines(hosttxt: str) -> list[str]:
    out, on = [], False
    for line in hosttxt.splitlines():
        if line.startswith("$ docker exec") and "/tk5/tape" in line:
            on = True
        elif line.startswith("$ "):
            on = False
        elif on and ".aws" in line:
            parts = line.split()
            out.append(f"{parts[-1]} ({parts[4]} bytes, {parts[5]})")
    return out


def classified_rows(folder: Path, rows: list[dict], core, config):
    """(catalog names, pristine volumes, [(row, class, evidence, 'yes'/'NO')])."""
    def rd(name: str) -> str:
        f = folder / name
        return f.read_text(errors="replace") if f.exists() else ""
    cat = parse_catalog(rd("listcat-report.txt")) | parse_catalog(rd("listalias-report.txt"))
    pristine = pristine_from_hashes(rd("host-dasd-files.txt"))
    image = parse_image_names(rd("image-dasdls.txt"))
    all_image = set().union(*image.values()) if image else set()
    managed, evidence = managed_names(core, config), repo_evidence()
    today = dt.datetime.now(dt.timezone.utc).date()
    out = []
    for r in rows:
        kind, why = classify_one(r, managed, evidence, pristine, all_image, today)
        out.append((r, kind, why, "yes" if r["dsn"] in cat else "NO"))
    return cat, pristine, out


def cmd_classify(args) -> int:
    folder = Path(args.folder)
    if not folder.is_absolute():
        folder = ROOT / folder
    core = load_core()
    config = core.load_config()

    def rd(name: str) -> str:
        f = folder / name
        return f.read_text(errors="replace") if f.exists() else ""
    vtoc_text = rd("listvtoc-report.txt")
    rows = parse_vtoc(vtoc_text)
    expected = [l.split()[0] for l in rd("volumes.txt").splitlines() if l.split()]
    seen_vols = {r["volume"] for r in rows}
    steps = len(re.findall(r"IEHLIST\s+RC=\s*0000", vtoc_text))
    problems, notes = [], []
    if expected and steps != len(expected):
        problems.append(f"{steps} IEHLIST steps ended RC 0 for {len(expected)} volumes")
    lines = vtoc_text.splitlines()
    rowlike = [l for l in lines if re.match(r"^\S+\s+\d{5}\s+\d{5}\s", l.strip()) and not VTOC_ROW.match(l.strip())]
    for v in [v for v in expected if v not in seen_vols]:
        idx = [i for i, l in enumerate(lines) if re.search(rf"\b{re.escape(v)}\b", l)
               and not re.search(r"//DD1|LISTVTOC|EXEC", l)]
        if not idx:
            problems.append(f"volume {v}: no part of the report mentions it (section missing)")
            continue
        excerpt = []
        for i in idx[:2]:
            excerpt += lines[max(0, i - 3): i + 12] + ["    ..."]
        notes.append(f"volume {v}: no dataset rows parsed. Report lines that mention it:\n"
                     + "\n".join("    " + l[:150] for l in excerpt))
    if rowlike:
        notes.append(f"{len(rowlike)} dataset-like lines did not match the row format, first lines:\n"
                     + "\n".join("    " + l[:150] for l in rowlike[:12]))
    if not rd("listalias-report.txt"):
        problems.append("no alias catalog report; user-catalog entries are missing")
    for n in notes:
        print("NOTE: " + n, file=sys.stderr)
    if problems:
        print("AUDIT INCOMPLETE (the report is still written, and the exit code is 3):\n  "
              + "\n  ".join(problems), file=sys.stderr)
        notes = [f"INCOMPLETE: {p}" for p in problems] + notes
    cat, pristine, classified = classified_rows(folder, rows, core, config)
    table = []
    for r, kind, why, incat in classified:
        table.append((kind, r["dsn"], r["volume"], r["created"].isoformat() if r["created"] else "-", incat, why))
    vt_names = {r["dsn"] for r in rows}
    for d in sorted(cat - vt_names):
        table.append(("catalog-only", d, "-", "-", "yes", "cataloged but no VTOC entry on an online volume"))
    order = {"leftover": 0, "jobtemp": 1, "unknown": 2, "catalog-only": 3, "managed": 4, "tk5": 5}
    table.sort(key=lambda r: (order[r[0]], r[1]))
    with (folder / "audit-full.md").open("w") as f:
        f.write("| class | dataset | volume | created | cataloged | evidence |\n| --- | --- | --- | --- | --- | --- |\n")
        f.writelines("| " + " | ".join(r) + " |\n" for r in table)
    counts = {k: sum(1 for r in table if r[0] == k) for k in order}
    L = ["# MVS dataset audit (read-only)", "",
         f"Folder `{folder.name}`. Volumes listed: {len(seen_vols & set(expected))} of {len(expected) or '?'}. Pristine (byte-identical to the image): {', '.join(sorted(pristine)) or 'none'}.",
         "", "Counts: " + ", ".join(f"{k} {n}" for k, n in counts.items()), "",
         "## Per prefix", "", "| prefix | " + " | ".join(order) + " |", "| --- |" + " --- |" * len(order)]
    by: dict[str, dict[str, int]] = {}
    for r in table:
        by.setdefault(prefix(r[1]), {}).setdefault(r[0], 0)
        by[prefix(r[1])][r[0]] += 1
    for pf in sorted(by, key=lambda k: (-sum(by[k].values()), k)):
        if sum(v for c, v in by[pf].items() if c in ("tk5",)) == sum(by[pf].values()) and sum(by[pf].values()) < 3:
            continue
        L.append(f"| {pf} | " + " | ".join(str(by[pf].get(c, "")) for c in order) + " |")
    L += ["", "## Leftovers and unknown, in full", "", "| class | dataset | vol | created | cat | evidence |", "| --- | --- | --- | --- | --- | --- |"]
    L += ["| " + " | ".join(r) + " |" for r in table if r[0] in ("leftover", "unknown") and not r[1].startswith(("SYS1.", "SYS2."))][:80]
    if notes:
        L += ["", "## Volumes or lines the parser could not read (nothing on them is classed as leftover)", ""]
        L += ["```", *notes, "```"]
    L += ["", f"Job temporaries: {counts['jobtemp']}; see audit-full.md.", "", "## Host tape files (not proposed for deletion)", ""]
    L += [f"- {t}" for t in tape_lines(rd("host-dasd-files.txt"))]
    L += ["", "Nothing here is a deletion proposal. Unknown is never proposed; tapes need a separate owner decision."]
    (folder / "audit.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:12]))
    print(f"\nshort report: {folder / 'audit.md'}\nfull table:  {folder / 'audit-full.md'}")
    return 3 if problems else 0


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
