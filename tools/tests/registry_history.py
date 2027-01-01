"""Resolve explicit historical citations using independent RTR.0 spellings."""
import re
import subprocess

from registry import ROOT, require
from registry_parity import frozen

NUMBER = re.compile(r"(?i)\b(?:cases?|tests?|regressions?)\s+[*`#]*(\d{1,3})\b"
                    r"(?:(?:\.\.|–|-| to | through )(\d{1,3})\b)?")
TEXT_ID = re.compile(r"(?<![\w-])(?:nr|nk|ncb|nf|ii|ig|co6)-[a-z][a-z0-9-]*[a-z0-9](?![\w-]|\.md)")
# These exact statements describe experiments, a capacity limit and a PASS count.
NON_CASES = {
    ("bootstrap-toolchain/probes/m42-real-open/README.md", "no regression 890 is registered."),
    ("packaging/milestones/bcplio-dynamic-stream/Milestone-BCPLIO-dynamic-stream-M4.2-plan.md",
     "registered regression 891. The operator output does not"),
    ("bootstrap-toolchain/regression/README.md", "through test 999."),
    ("packaging/milestones/release/rel3-opening-and-path-20261228.md", "manifest tests 402 OK"),
    ("packaging/architecture/post-documentation-refactoring-development-direction-20261128.md",
     "production regression 219 PASS / 0 FAIL"),
}
DIRECTORY_ID = re.compile(
    r"\btests/(?:bootstrap|runtime-extensions|coroutines|system-extensions/bcpl(?:time|qsam))/"
    r"(\d{2,3}-[a-z0-9-]+)")
MR10_ID = re.compile(r"(?<![\w/{-])(?:10-coroutines|mr10)/[a-z][a-z0-9-]+(?![\w./-])")


def spellings(reg=None):
    labels = {}
    for t in frozen("inventory"):
        key = t["legacy_id"]
        if key.isdecimal():
            labels[key + "-" + t["test_name"]] = key
        else:
            labels[key] = key
        if t["suite_name"] == "mr10":
            alias = "mr10/" + t["test_name"]
            labels[alias] = alias
    # Tests added after the frozen inventory: cite them by fixture folder name.
    for t in (reg.tests.values() if reg else ()):
        fixtures = [t["fixture"]] if isinstance(t["fixture"], str) else t["fixture"]
        for fixture in fixtures:
            name = fixture.rsplit("/", 1)[-1]
            if t["legacy_id"].isdecimal() and name.startswith(t["legacy_id"] + "-"):
                labels.setdefault(name, t["legacy_id"])
    return labels


def references(file, line, pattern, labels):
    refs = {labels[token] for token in pattern.findall(line)}
    refs.update(TEXT_ID.findall(line))
    refs.update(MR10_ID.findall(line))
    for token in DIRECTORY_ID.findall(line):
        refs.add(labels.get(token, token))
    for match in NUMBER.finditer(line):
        if any(file == f and phrase in line and match.group() in phrase for f, phrase in NON_CASES):
            continue
        lo, hi = match.groups()
        require(int(hi or lo) >= int(lo), f"{file}: reversed range {match.group()}")
        for n in range(int(lo), int(hi or lo) + 1):
            refs.add(f"{n:02}" if n <= 52 else f"{n:03}")
    return refs


def citations(reg, report=False):
    labels = spellings(reg)
    keys = sorted(labels, key=len, reverse=True)
    pattern = re.compile(r"(?<![\w-])(?:" + "|".join(map(re.escape, keys)) + r")(?![\w-])")
    files = subprocess.check_output(["git", "ls-files", "-z", "--", "*.md", "*.tsv",
                                     "*.txt", "*.rst", "*.log"], cwd=ROOT).decode().split("\0")
    failures = []
    hits = 0
    matched = set()
    for file in files:
        if not file or file.startswith(("tests/registry/", "packaging/milestones/regression-test-registry/")):
            continue
        for i, line in enumerate((ROOT / file).read_text(errors="replace").splitlines(), 1):
            for key in sorted(references(file, line, pattern, labels)):
                where = f"{file}:{i}: {key}"
                if key not in reg.aliases:
                    failures.append(where)
                    continue
                identity = reg.resolve(key)
                if report:
                    print(where, "=>", reg.display(identity))
                hits += 1
                matched.add(file)
    require(not failures, "unresolved references:\n" + "\n".join(failures))
    require(hits, "no historical references found")
    print(f"PASS historical references={hits} files={len(matched)}")
