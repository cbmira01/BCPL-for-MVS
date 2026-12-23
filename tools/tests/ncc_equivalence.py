"""Independent invocation and evidence contract for the four-way NCC suite."""
from pathlib import Path
import json
import re

from registry import ROOT, require

NAME = "native-compiler-equivalence"
RUNNER = ROOT / "tools/tests/run-native-compiler-equivalence"
COMPILER = ("NC2FRONT", "NC2TRANS", "NC2GEN", "NC2LIB")
VISITS = ("NC2VISIT-OFF", "NC2VISIT-P", "NC2VISIT-CP")
IDS = ("NCCEMPTY", "NC2WORDS", "NC2FLOAT", "NC2STORE", "NC2SECTS", "NC2CHARS",
       *COMPILER, "NC2CHK", "NC2COUNT", "NC2BOTH", "NC2OVC", "NC2OVCK", *VISITS)
REQUIRES = "compiler-sources mr10-kit boot-intcode rstcomp icint20g boot-obj"
FIX = "native-cambridge-compiler/tests/ncc2/"
SRC = "native-cambridge-compiler/source/"
FILES = {
    "NCCEMPTY": "native-cambridge-compiler/tests/ncc1/empty.bcpl",
    "NC2WORDS": FIX+"words.bcpl", "NC2FLOAT": FIX+"float.bcpl",
    "NC2STORE": FIX+"store.bcpl", "NC2SECTS": [FIX+"caller.bcpl", FIX+"math.bcpl"],
    "NC2CHARS": FIX+"chars.bcpl",
    "NC2FRONT": [SRC+"bcpl", SRC+"syn"], "NC2TRANS": [SRC+"trn", SRC+"cg"],
    "NC2GEN": SRC+"cg", "NC2LIB": [SRC+"cg", "core-runtime/source/blib"],
    **{k: FIX+"entries.bcpl" for k in ("NC2CHK", "NC2COUNT", "NC2BOTH")},
    **{k: [FIX+"overflow.bcpl", FIX+"overflow.asm"] for k in ("NC2OVC", "NC2OVCK")},
    **{k: [FIX+f for f in ("visits.bcpl", "visit-raw.asm", "visit-copy.asm",
                            "visits-624.json")] for k in VISITS},
}


def unit(case):
    if case in COMPILER:
        return "NC2COMPILER"
    if case in VISITS:
        return "NC2VISITS"
    return case


def selection(requested):
    if not requested:
        return list(IDS)
    require(len(set(requested)) == len(requested) and set(requested) <= set(IDS),
            "duplicate or unknown NCC case")
    units = {unit(k) for k in requested}
    result = [k for k in IDS if unit(k) in units]
    require(set(requested) == set(result), "incomplete NCC shared unit")
    return result


def jobs(ids):
    names = ["NC2CGB"]
    for key in ids:
        if key == VISITS[0]:
            names.extend(("NC2SITES", "NC2RUN"))
        elif key not in VISITS:
            names.append("NC2ENTRY" if key == "NCCEMPTY" else key)
    return names


def parse(log, declared, rc, root=ROOT):
    markers = re.findall(r"(?m)^NCC EVIDENCE: (.+)$", log)
    require(len(markers) == 1, "expected one NCC evidence directory")
    folder = Path(markers[0]).resolve()
    require(folder.parent == (root/"workarea"/NAME).resolve(), "wrong NCC evidence root")
    result = json.loads((folder/"summary.json").read_text())
    rows = result["cases"]
    require(result["schema"] == 1 and result["suite"] == NAME and
            [r["id"] for r in rows] == declared == selection(declared), "wrong NCC evidence")
    states = [r["status"] for r in rows]
    require(set(states) <= {"PASS", "FAIL", "NOT_RUN"}, "invalid NCC verdict")
    status = "PASS" if set(states) == {"PASS"} else "FAIL"
    require(result["status"] == status and rc == int(status != "PASS"), "NCC status/RC mismatch")
    numbers = result["jobs"]
    require(list(numbers) == jobs(declared)[:len(numbers)] and
            (status != "PASS" or list(numbers) == jobs(declared)), "NCC job inventory")
    for job, number in numbers.items():
        require(re.fullmatch(r"[0-9]+", number) and
                (folder/job/"job.txt").read_text().strip() == number, "NCC job identity")
    counts = {key: states.count(key) for key in ("PASS", "FAIL", "NOT_RUN")}
    return dict(status=status, cases=rows, jobs=numbers, counts=dict(counts, TOTAL=len(rows)),
                evidence=str(folder.relative_to(root)), **({"error": result["error"]} if "error" in result else {}))
