"""Independent invocation and evidence contract for the four-way NCC suite."""
from pathlib import Path
from datetime import datetime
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


# The Cambridge compiler stamps each section with the job's own DATE (length byte 0B plus eleven EBCDIC
# characters, for example "  24 DEC 26"). That text is part of the generated assembler source and of every
# object, so the digests frozen from JOB 624 hold only for the date JOB 624 compiled on. Suite 017 passed on
# 23 December (JOB 644) for that reason alone. FROZEN_DATE is that date; a fresh run is compared after
# replacing its own, verified job date and nothing else.
FROZEN_DATE = "  23 DEC 26"


def job_date(receipt):
    match = re.search(r"(?m)^(\d{1,2}) ([A-Z]{3}) (\d{2})(?:\s|$)", receipt)
    require(match is not None, "could not read the JES job date")
    day, month, year = match.groups()
    return f"  {int(day):2d} {month} {year}"


def yyddd(stamp):
    """'  24 DEC 26' -> '26358' (the assembler's translator IDR date)."""
    day = datetime.strptime(stamp.split(None, 1)[0] + " " + " ".join(stamp.split()[1:]), "%d %b %y")
    return f"{day:%y}{day.timetuple().tm_yday:03d}"


def retime_object(data, live, frozen=FROZEN_DATE, assembled=False):
    """Replace the one section date stamp in an object deck; refuse anything but exactly one.

    An object produced by the assembler (IFOX00) also carries the assembly date, yyddd, in the translator IDR
    field of its END record, after the translator id 5741SC103 and the four-digit version and level. For
    assembled objects exactly one such field is required, it must hold the job's own date, and only those
    five digits are replaced."""
    old, new = b"\x0b"+live.encode("cp037"), b"\x0b"+frozen.encode("cp037")
    require(data.count(old) == 1, f"expected exactly one {live.strip()} section stamp, found {data.count(old)}")
    data = data.replace(old, new)
    if assembled:
        require(len(data) % 80 == 0, "object is not whole 80-byte records")
        ends = [i for i in range(0, len(data), 80) if data[i:i+4] == b"\x02"+"END".encode("cp037")]
        require(len(ends) == 1, f"expected one END record, found {len(ends)}")
        at = ends[0]
        text = data[at:at+80].decode("cp037")
        found = list(re.finditer(r"5741SC103 \d{4}(\d{5})(?!\d)", text))
        require(len(found) == 1, f"expected one translator IDR date in the END record, found {len(found)}")
        require(found[0][1] == yyddd(live), f"END record date {found[0][1]} is not the job's own {yyddd(live)}")
        span = found[0].span(1)
        rec = text[:span[0]] + yyddd(frozen) + text[span[1]:]
        data = data[:at] + rec.encode("cp037") + data[at+80:]
    return data


def retime_source(data, live, frozen=FROZEN_DATE):
    """The same replacement in generated assembler text, where it is spread over DC X'hhhhhhhh' cards."""
    rows = [data[i:i+80].decode("cp037") for i in range(0, len(data), 80)]
    require(b"".join(r.encode("cp037") for r in rows) == data, "source is not whole 80-byte records")
    old, new = ("0B"+live.encode("cp037").hex().upper()), ("0B"+frozen.encode("cp037").hex().upper())
    card = re.compile(r"^( DC X')([0-9A-F]{8})('\s*)$")
    index, hits, i = [], 0, 0
    while i < len(rows):
        run = []
        while i < len(rows) and card.match(rows[i]):
            run.append(i)
            i += 1
        if run:
            stream = "".join(card.match(rows[k])[2] for k in run)
            hits += stream.count(old)
            stream = stream.replace(old, new)
            for n, k in enumerate(run):
                m = card.match(rows[k])
                rows[k] = m[1]+stream[8*n:8*n+8]+m[3]
        i += 1
    require(hits == 1, f"expected exactly one {live.strip()} section stamp in the source, found {hits}")
    return "".join(rows).encode("cp037")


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
