#!/usr/bin/env python3
"""Read-only CBR.0 lexical inventory; not a semantic allocation proof."""
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    "global-declaration": r"\b[A-Z][A-Z0-9_.]*\s*:\s*\d+\b",
    "global-reference": r"\b(?:[LSAJT]I?G|G)!?\s*\d+\b|\bG\d+L\d+\b",
    "global-storage": r"\b\d+\s*\(12\)|\b(?:GLOBAL|GLOBCNT|GLOBLEN|R1OWNB|BCEX|BCRG)\b",
    "debugint": r"\bDEBUGINT\b|\b(?:150|600|310|1240)\b|\b(?:[LSAJT]I?G|G)!?(?:150|310)(?!\d)",
    "slot310": r"(?<!\d)(?:310|1240)(?!\d)",
    "x-class": r"(?<![#\w])X[ILPG]*\s*\d+\b|\bOP7\b|\b(?:BE|B)\s+X\d+\b",
    "x-candidate": r"(?<![#\w])X[ILPG]*\s*(?:38|39)\b|(?<![#\w])(?:X[ILPG]*\s*)(?:[4-9]\d|\d{3,})\b",
    "word-representation": r"\b(?:PACKSTRING|UNPACKSTRING|GETBYTE|PUTBYTE|BYTESPERWORD|BITSPERWORD|WORDSIZE|STRSIZE|STC|STRING37|ICGETBY|ICPUTBY|CHARCODE|PK370|CODE370|MAPSTORE|PROGCNT|PROGLEN)\b|\b(?:32767|32768|65535|65536)\b|\b(?:REM|DIV)\s+[24]\b|[/%]\s*[24]\b|(?:<<|>>)\s*(?:8|16|24)\b|#(?:X(?:FFFF|8000|FF)|177777)\b",
}
REGEX = {k: re.compile(v, re.I) for k, v in PATTERNS.items()}


def logical_lines(text, deck):
    pending = ""
    start = 1
    for n, line in enumerate(text.splitlines(), 1):
        if not pending:
            start = n
        if deck and line.endswith("/"):
            pending += line[:-1]
            continue
        yield start, pending + line
        pending = ""
    if pending:
        yield start, pending


def classify(path):
    if path.endswith(".md"):
        return "documentation"
    if path.endswith((".int", ".intcode")) or re.search(r"/(?:syni|trni|cgi|blibi)$", path):
        return "deck"
    if path.endswith((".bcpl", ".h", ".asm", ".asmfrag", ".inc", ".jcl")) or path.startswith("richards-bcpltape/"):
        return "source"
    return "other"


def scan(path, text):
    kind = classify(path)
    for n, line in logical_lines(text, kind == "deck"):
        for category, pattern in REGEX.items():
            matches = sorted(set(m.group(0) for m in pattern.finditer(line)))
            if matches:
                yield {"path": path, "kind": kind, "line": n, "category": category, "matches": matches, "text": line}


def git(*args):
    return subprocess.check_output(["git", *args])


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    revision = git("rev-parse", "HEAD").decode().strip()
    tree = git("ls-tree", "-r", "-z", "HEAD").split(b"\0")
    entries = [x.split(b"\t", 1) for x in tree if x]
    totals = collections.Counter()
    categories = collections.Counter()
    paths = collections.defaultdict(set)
    with (out / "coverage.jsonl").open("w", encoding="utf-8") as cov, (out / "matches.jsonl").open("w", encoding="utf-8") as hits:
        for meta, rawpath in entries:
            mode, kind, sha = meta.decode("ascii").split()
            path = rawpath.decode("utf-8", errors="surrogateescape")
            state = "non-regular"
            totals["tracked"] += 1
            if mode in ("100644", "100755") and kind == "blob":
                data = git("cat-file", "blob", sha)
                state = "binary-or-non-UTF8"
                if b"\0" not in data:
                    try:
                        content = data.decode("utf-8")
                    except UnicodeDecodeError:
                        pass
                    else:
                        state = "scanned"
                        for hit in scan(path, content):
                            hits.write(json.dumps(hit) + "\n")
                            key = hit["category"]
                            categories[key] += 1
                            paths[key].add(path)
                            if key in ("slot310", "x-candidate") and hit["kind"] in ("source", "deck"):
                                print(json.dumps({k: hit[k] for k in ("path", "line", "category", "matches", "text")}))
            totals[state] += 1
            cov.write(json.dumps({"path": path, "mode": mode, "sha": sha, "state": state}) + "\n")
    summary = {"revision": revision, "coverage": dict(totals), "categories": {k: {"lines": categories[k], "files": len(paths[k])} for k in PATTERNS}, "qualification": "Lexical candidates only; computed references, syntax, effective owners and untracked/generated decks require separate reconciliation."}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    assert totals["tracked"] == sum(totals[k] for k in ("scanned", "binary-or-non-UTF8", "non-regular"))


def self_test():
    def categories(path, content):
        return {h["category"] for h in scan(path, content)}
    assert {"global-declaration", "slot310", "debugint"} <= categories("a.bcpl", "GLOBAL $( DEBUGINT:310 $)")
    assert {"global-storage", "slot310"} <= categories("a.asm", " ST 1,1240(12)")
    assert {"global-reference", "debugint", "slot310"} <= categories("a.int", "LIG3/\n10 K4")
    assert {"x-class", "x-candidate"} <= categories("a.int", "X3/\n8 X39")
    assert "x-candidate" not in categories("a.int", "X37 #X3900")
    assert "word-representation" in categories("a.bcpl", "LET I = N/2; PACKSTRING(V,S)")
    assert list(logical_lines("X3/\n8\nX39", True)) == [(1, "X38"), (3, "X39")]
    print("CBR.0 lexical self-test PASS")


if __name__ == "__main__":
    self_test()
    if len(sys.argv) != 2:
        raise SystemExit("usage: audit-cbr0.py OUTPUT-DIRECTORY")
    main(Path(sys.argv[1]))
