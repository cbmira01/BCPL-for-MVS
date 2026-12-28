"""Tape copies of recipient-facing JCL job bodies (REL.2, decisions E1 and E3, proposed).

Bench job bodies name the development datasets `HERC02.BCPL.<suffix>`. A tape copy replaces that prefix with the
placeholder `@HLQ@.BCPL.@SITE@.<suffix>` so an unedited copy cannot touch the bench's own datasets, and an MVS
tailoring step substitutes the recipient's HLQ and SITE (the installer's own parameters; installed datasets are
`<HLQ>.BCPL.<SITE>.<suffix>`). Rules this module enforces:

* No tailoring of in-stream data: `DD DATA,DLM=x` and `DD *` sections are copied byte for byte and must not
  contain the development prefix.
* A JCL statement must still fit in column 71 after the worst-case substitution (HLQ and SITE of 8 characters
  each), so the copy is pre-wrapped at a comma outside parentheses and quotes; the tailoring step only substitutes.
  A statement that cannot be wrapped is refused, never truncated. Comment cards are exempt: text past column 71
  is not JCL and a tailored comment is cut at column 80.
* The tape copy carries no JOB card; the recipient supplies their own (a header comment says so).

Offline only: no JES, MVS, Git writes or media I/O.
"""
from __future__ import annotations

import re

DEV = "HERC02.BCPL."
HLQ_TOKEN, SITE_TOKEN = "@HLQ@", "@SITE@"
PLACEHOLDER = f"{HLQ_TOKEN}.BCPL.{SITE_TOKEN}."
LIMIT = 71
# Worst-case growth of one placeholder pair on tailoring: HLQ 5 -> 8 and SITE 6 -> 8 characters.
GROWTH = 3 + 2
WIDTH = LIMIT - GROWTH            # longest placeholder-form statement line per prefix occurrence set
NAME = re.compile(r"[A-Z@$#][A-Z0-9@$#]{0,7}\Z")
HEADER = ["//* TAPE COPY. SUPPLY AN AUTHORIZED JOB CARD BEFORE THESE RECORDS.",
          "//* TAILOR FIRST: SUBSTITUTE YOUR HLQ AND SITE NAME FOR THE TWO AT-NAMES.",
          f"//* AN UNTAILORED COPY NAMES NO REAL DATA SET AND FAILS SAFE."]


class TapeJclError(ValueError):
    pass


def need(ok: bool, why: str) -> None:
    if not ok:
        raise TapeJclError(why)


def classify(lines: list[str]) -> list[str]:
    """Return 'jcl', 'comment' or 'data' for each record; data sections include their delimiter record."""
    kinds, delim = [], None
    for line in lines:
        if delim is not None:
            kinds.append("data")
            if (delim == "/*" and line.startswith("/*")) or (delim != "/*" and line == delim):
                delim = None
            continue
        if line.startswith("//*"):
            kinds.append("comment")
            continue
        kinds.append("jcl")
        found = re.search(r"\sDD\s+DATA,DLM=(\w+)", line)
        if found:
            delim = found.group(1)
        elif re.search(r"\sDD\s+\*(\s|$|,)", line):
            delim = "/*"
    need(delim is None, "unterminated in-stream data section")
    return kinds


def split_points(line: str) -> list[int]:
    """Indexes just after each comma that is outside parentheses and quotes."""
    depth, quoted, points = 0, False, []
    for i, ch in enumerate(line):
        if ch == "'":
            quoted = not quoted
        elif not quoted:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == "," and depth == 0:
                points.append(i + 1)
    return points


def wrap(line: str, where: str) -> list[str]:
    """Pre-wrap a statement longer than WIDTH at a top-level comma; continuation operands start in column 16."""
    out = []
    while len(line.rstrip()) > WIDTH:
        cut = [p for p in split_points(line) if p <= WIDTH and len(line[p:].strip()) > 0]
        need(bool(cut), f"{where}: cannot wrap statement within column {WIDTH}: {line.strip()}")
        point = max(cut)
        out.append(line[:point].rstrip())
        line = "//" + " " * 13 + line[point:].lstrip()
    out.append(line.rstrip())
    return out


def to_tape_copy(text: str, name: str = "MEMBER") -> str:
    lines = text.splitlines()
    kinds = classify(lines)
    result = list(HEADER)
    for number, (line, kind) in enumerate(zip(lines, kinds), 1):
        where = f"{name} record {number}"
        if kind == "data":
            need(DEV not in line, f"{where}: development prefix inside in-stream data")
            result.append(line)
            continue
        if kind == "jcl":
            need(not re.match(r"//\S+\s+JOB\b", line), f"{where}: JOB card in a recipient copy")
            need(len(line.rstrip()) <= LIMIT and (len(line) <= LIMIT or line[LIMIT] == " "),
                 f"{where}: record already past column {LIMIT}")
        new = line.replace(DEV, PLACEHOLDER)
        need("HERC02" not in new.upper().replace("@", "") or kind == "comment",
             f"{where}: HERC02 outside the standard prefix: {line.strip()}")
        if kind == "jcl" and DEV in line:
            result.extend(wrap(new, where))
        else:
            result.append(new.rstrip())
    return "\n".join(result) + "\n"


def tailor(text: str, hlq: str, site: str) -> str:
    """Reference behavior of the MVS tailoring step: pure token substitution, comments cut at column 80."""
    need(NAME.fullmatch(hlq) is not None and NAME.fullmatch(site) is not None, "invalid HLQ or SITE name")
    lines = text.splitlines()
    kinds = classify(lines)
    out = []
    for number, (line, kind) in enumerate(zip(lines, kinds), 1):
        if kind == "data":
            need(HLQ_TOKEN not in line and SITE_TOKEN not in line, f"record {number}: token inside in-stream data")
            out.append(line)
            continue
        new = line.replace(HLQ_TOKEN, hlq).replace(SITE_TOKEN, site)
        if kind == "comment":
            new = new[:80].rstrip()
        else:
            need(len(new.rstrip()) <= LIMIT, f"record {number}: tailored statement passes column {LIMIT}")
        out.append(new)
    return "\n".join(out) + "\n"


def logical(lines: list[str]) -> list[str]:
    """Join continuation statements (a JCL record ending in a comma) so wrapped and unwrapped copies compare equal."""
    kinds = classify(lines)
    result, pending = [], None
    for line, kind in zip(lines, kinds):
        if kind != "jcl":
            if pending is not None:
                result.append(pending); pending = None
            result.append(line.rstrip()); continue
        if pending is not None and line.startswith("//") and line[2:3] == " ":
            pending += line[2:].strip()
        else:
            if pending is not None:
                result.append(pending)
            pending = line.rstrip()
        if not pending.endswith(","):
            result.append(pending); pending = None
    if pending is not None:
        result.append(pending)
    return result


def verify(source: str, tape: str, name: str = "MEMBER") -> None:
    """Fail closed unless the tape copy is the source with only the prefix replaced, wrapped, headed and safe."""
    src, tp = source.splitlines(), tape.splitlines()
    need(tp[: len(HEADER)] == HEADER, f"{name}: header missing")
    body = tp[len(HEADER):]
    kinds = classify(body)
    for number, (line, kind) in enumerate(zip(body, kinds), 1):
        if kind != "data":
            need("HERC02" not in line or kind == "comment" and DEV not in line,
                 f"{name} record {number}: development name left in the tape copy")
        if kind == "jcl":
            need(len(line.rstrip()) <= WIDTH or PLACEHOLDER not in line,
                 f"{name} record {number}: statement too long for worst-case tailoring")
    worst = tailor("\n".join(body) + "\n", "ABCDEFGH", "ABCDEFGH")
    need(all(len(l) <= LIMIT for l, k in zip(worst.splitlines(), kinds) if k == "jcl"),
         f"{name}: worst-case tailoring passes column {LIMIT}")
    restored = [l.replace(PLACEHOLDER, DEV) for l in logical(body)]
    need(restored == [l.rstrip() for l in logical(src)], f"{name}: tape copy differs from the source beyond the prefix")
    need(data_blocks(src) == data_blocks(body), f"{name}: in-stream data differs from the source")


def data_blocks(lines: list[str]) -> list[list[str]]:
    """In-stream data records, grouped per section, for a byte-for-byte comparison."""
    blocks, current = [], None
    for line, kind in zip(lines, classify(lines)):
        if kind == "data":
            if current is None:
                current = []
            current.append(line)
        elif current is not None:
            blocks.append(current); current = None
    if current is not None:
        blocks.append(current)
    return blocks
