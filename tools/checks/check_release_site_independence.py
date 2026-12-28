#!/usr/bin/env python3
"""Site-independence scan of the Git-backed members a release manifest selects (REL.1, decision D7d).

Read-only. Reports, per dataset and member, text that ties a recipient-facing member to the development
bench: the HERC02 user and high-level qualifier, JOB cards, VOL=SER or UNIT=SYSDA-style volume pins, and
bench paths. Binary and generated members have no Git text and are listed as not scanned.

  usage: check_release_site_independence.py [--manifest PATH] [--strict]
  exit 0 unless --strict and there are findings (the REL.2 burn-down uses --strict); 2 on a usage or read error.
"""
from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "packaging/distribution/manifest/drafts/BCPL-0.2.0-rc1.draft.yaml"
PATTERNS = {
    "HERC02": re.compile(r"HERC02", re.I),
    "job-card": re.compile(r"^//\S+\s+JOB\b"),
    "volume-pin": re.compile(r"VOL=SER=|VOLUME=SER=", re.I),
    "bench-path": re.compile(r"/home/|~/Source|/tk5/|mvs38j|workarea/"),
}


def load_validator():
    spec = importlib.util.spec_from_file_location("sitecheck_validate", ROOT / "tools/distribution/validate-manifest.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def scan_text(text: str) -> dict[str, int]:
    found: dict[str, int] = {}
    for line in text.splitlines():
        for name, pattern in PATTERNS.items():
            if pattern.search(line):
                found[name] = found.get(name, 0) + 1
    return found


def members_with_paths(row: dict, dspal: dict) -> dict[str, str]:
    if "bsl_key" in row:
        return dict(row.get("source_map", {}) or {})
    managed = dspal["datasets"].get(row.get("dspal_key"), {})
    return {m: p for m, p in (managed.get("members", {}) or {}).items() if m in row.get("members", [])}


def scan(manifest: dict, dspal: dict, root: Path = ROOT) -> list[dict]:
    results = []
    for row in manifest["datasets"][2:]:
        label = row.get("dspal_key") or row.get("bsl_key")
        paths = members_with_paths(row, dspal)
        for member in row["members"]:
            if member not in paths:
                results.append({"dataset": label, "member": member, "scanned": False, "findings": {}})
                continue
            text = (root / paths[member]).read_text(encoding="utf-8", errors="replace")
            results.append({"dataset": label, "member": member, "scanned": True, "findings": scan_text(text)})
    return results


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, default=DEFAULT)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)
    try:
        v = load_validator()
        manifest, dspal = v.load(args.manifest), v.load(v.DSPAL)
        results = scan(manifest, dspal)
    except Exception as exc:  # report and stop; no traceback noise for the operator
        print(f"site-independence scan could not run: {exc}", file=sys.stderr)
        return 2
    bad = [r for r in results if r["findings"]]
    unscanned = [r for r in results if not r["scanned"]]
    for r in bad:
        print(f"{r['dataset']}({r['member']}): " + ", ".join(f"{k} x{n}" for k, n in sorted(r["findings"].items())))
    print(f"scanned {sum(r['scanned'] for r in results)} Git-backed members, {len(bad)} with findings, "
          f"{len(unscanned)} binary or generated not scanned")
    return 1 if (bad and args.strict) else 0


if __name__ == "__main__":
    raise SystemExit(main())
