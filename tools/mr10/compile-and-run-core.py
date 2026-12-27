#!/usr/bin/env python3
"""
Compile one or more BCPL source modules through the interpreted MR10 compiler
pipeline and run the generated INTCODE under a selected ICINT implementation.

This is intentionally separate from tools/run-intcode.  run-intcode remains
the small interpreter/runtime test driver; compile-and-run owns compiler phase
staging and MVS dataset handoffs.

Additional BCPL modules use the same +PATH convention as run-intcode:

    compile-and-run interpreter.asm main.bcpl +module2.bcpl +module3.bcpl

Each BCPL module is compiled separately through SYNI/TRNI and CGI.  Only the
generated INTCODE modules are concatenated, in command-line order, for the
final ICINT load/run with BLIBI and ICLIB.

Optional --dd NAME=PATH arguments make ASCII host files available to each BCPL
compile step as ordinary MVS DDNAME input streams and to the final RUN step.
Optional save taps copy each module's OCODE and/or INTCODE to marked SYSOUT
data sets and recover those records into host files after job completion.
"""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path
import re
import socket
import sys
import textwrap
import time

ROOT = Path(__file__).resolve().parents[2]
MAKE_ASM = ROOT / "tools" / "mvs" / "make-asm-job.py"
PRINTER = ROOT / "mvs-state" / "prt" / "prt00e.txt"

def _load_session():
    path = ROOT / "tools" / "mvs" / "printer_session.py"
    spec = importlib.util.spec_from_file_location("printer_session", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("printer_session", module)
    spec.loader.exec_module(module)
    return module


_SESSION_MODULE = _load_session()
SESSION = _SESSION_MODULE.PrinterSession(PRINTER)


def cursor_args(job_number):
    """Extra job-summary arguments that confine its read to this job's window."""
    return SESSION.args(job_number)

WORKAREA = ROOT / "workarea"


SYNI = ROOT / "mr10-kit-compiler" / "source" / "syni.int"
TRNI = ROOT / "mr10-kit-compiler" / "source" / "trni.int"
CGI = ROOT / "mr10-kit-compiler" / "source" / "cgi.int"
BLIBI = ROOT / "mr10-kit-compiler" / "source" / "blibi.int"
ICLIB = ROOT / "mr10-kit-compiler" / "source" / "iclib.int"

DEFAULT_READER_HOST = "127.0.0.1"
DEFAULT_READER_PORT = 3505
DEFAULT_TIMEOUT = 180.0
DEFAULT_POLL = 0.25
MAX_MODULES = 99
INSTALLED_LOAD: str | None = None

MVS_NAME = re.compile(r"[A-Z@#$][A-Z0-9@#$]{0,7}\Z")
RESERVED_COMPILE_DDNAMES = {
    "STEPLIB",
    "SYSPRINT",
    "INTIN",
    "SYSIN",
    "OCODE",
    "SYSUDUMP",
}
PROFILES = {
    "light": ("OBJECT,NODECK,NOLIST,NOXREF", "LET,NCAL"),
    "medium": ("OBJECT,NODECK,LIST,XREF(SHORT)", "LET,NCAL,MAP"),
    "heavy": (
        "OBJECT,NODECK,LIST,XREF(FULL),ESD,RLD",
        "LET,NCAL,LIST,XREF",
    ),
}


def load_make_asm():
    spec = importlib.util.spec_from_file_location("make_asm_job", MAKE_ASM)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {MAKE_ASM}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def resolve_repo_path(text: str) -> Path:
    path = Path(text)
    if not path.is_absolute():
        path = ROOT / path
    return path.resolve()


def parse_modules(tokens: list[str]) -> list[Path]:
    modules = []
    for token in tokens:
        if not token.startswith("+") or token == "+":
            raise ValueError(
                f"additional BCPL module must use +PATH syntax: {token}"
            )
        modules.append(resolve_repo_path(token[1:]))
    return modules


def parse_named_dds(tokens: list[str]) -> list[tuple[str, Path]]:
    named_dds = []
    used = set()
    for token in tokens:
        if "=" not in token:
            raise ValueError(f"--dd must use NAME=PATH syntax: {token}")
        name, path_text = token.split("=", 1)
        name = name.upper()
        if not MVS_NAME.fullmatch(name):
            raise ValueError(
                f"--dd name must be a valid MVS DDNAME of at most 8 characters: {name}"
            )
        if name in RESERVED_COMPILE_DDNAMES:
            raise ValueError(f"--dd {name} conflicts with a compile-and-run DDNAME")
        if name in used:
            raise ValueError(f"duplicate --dd name: {name}")
        if not path_text:
            raise ValueError(f"--dd {name} requires a host file path")
        used.add(name)
        named_dds.append((name, resolve_repo_path(path_text)))
    return named_dds


def read_ascii_records(path: Path, description: str, width: int = 80) -> str:
    if not path.is_file():
        raise ValueError(f"{description} does not exist: {path}")
    try:
        text = path.read_text(encoding="ascii")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"cannot read ASCII {description} {path}: {exc}") from exc

    records = text.splitlines()
    if not records:
        raise ValueError(f"{description} is empty: {path}")

    for number, record in enumerate(records, 1):
        if len(record) > width:
            raise ValueError(
                f"{description} {path}:{number}: record is {len(record)} "
                f"characters; maximum is {width}"
            )
        if record == "/*":
            raise ValueError(
                f"{description} {path}:{number}: '/*' would terminate "
                "in-stream JCL data"
            )
    return "".join(record + "\n" for record in records)


def read_intcode_records(path: Path, description: str) -> str:
    """Prepare INTCODE for JCL DD * staging without source-only // comments.

    JES treats column-one // as a JCL statement, even inside DD * input.
    Remove only standalone INTCODE comment records, never executable data.
    This is deliberately distinct from BCPL/SYSIN record handling.
    """
    records = read_ascii_records(path, description).splitlines()
    executable = [record for record in records if not record.lstrip().startswith("//")]
    if not executable:
        raise ValueError(f"{description} contains no INTCODE records: {path}")
    return "".join(record + "\n" for record in executable)


def derive_job_name(source: Path) -> str:
    stem = re.sub(r"[^A-Z0-9]", "", source.stem.upper())
    job = "BC" + stem[:6]
    if not MVS_NAME.fullmatch(job):
        raise ValueError(f"cannot derive a valid MVS job name from {source.name}")
    return job


def numbered_name(base: str, number: int, count: int) -> str:
    if count == 1:
        return base
    return f"{base}{number:02d}"


def ocode_dsn(number: int) -> str:
    return f"&&OC{number:02d}"


def intcode_dsn(number: int) -> str:
    return f"&&IC{number:02d}"


def save_markers(kind: str, number: int) -> tuple[str, str]:
    label = kind.upper()
    return (
        f"@@BCPL-{label}-{number:02d}-BEGIN@@",
        f"@@BCPL-{label}-{number:02d}-END@@",
    )


def jcl_banner(title: str, *details: str) -> str:
    width = 68
    lines = ["//*" + "*" * width + "\n"]
    for text in (title, *details):
        if not text:
            continue
        wrapped = textwrap.wrap(str(text), width=66) or [""]
        lines.extend(f"//*  {part}\n" for part in wrapped)
    lines.append("//*" + "*" * width + "\n")
    return "".join(lines)


def job_map(
    interpreter: Path,
    sources: list[Path],
    listing: str,
    save_ocode: bool,
    save_intcode: bool,
    named_dds: list[tuple[str, Path]],
    installed_load: str | None = None,
) -> str:
    dd_summary = (
        "NAMED INPUT DDS: " + ", ".join(name for name, _ in named_dds)
        if named_dds
        else "NAMED INPUT DDS: NONE"
    )
    lines = [
        jcl_banner(
            "BCPL COMPILE-AND-RUN JOB MAP",
            f"INTERPRETER: {interpreter.name}",
            f"COMPILATION UNITS: {len(sources)}",
            f"LISTING: {listing.upper()}",
            f"SAVE OCODE: {'YES' if save_ocode else 'NO'}",
            f"SAVE INTCODE: {'YES' if save_intcode else 'NO'}",
            dd_summary,
        ),
        *([] if installed_load else [
            "//*  ASM       BUILD ICINT WITH IFOX\n",
            "//*  LKED      LINK-EDIT ICINT AS RUNMOD\n",
        ]),
        "//*  STGSYNI   STAGE SYNI\n",
        "//*  STGTRNI   STAGE TRNI\n",
        "//*  STGCGI    STAGE CGI\n",
        "//*  STGBLIB   STAGE BLIBI\n",
        "//*  STGICLIB  STAGE ICLIB\n",
    ]
    for number, source in enumerate(sources, 1):
        comp = numbered_name("COMP", number, len(sources))
        cg = numbered_name("CG", number, len(sources))
        lines.append(f"//*  {comp:<8} {source.name} -> {ocode_dsn(number)}\n")
        if save_ocode:
            step = numbered_name("SVOC", number, len(sources))
            lines.append(f"//*  {step:<8} SAVE {source.name} OCODE\n")
        lines.append(f"//*  {cg:<8} {ocode_dsn(number)} -> {intcode_dsn(number)}\n")
        if save_intcode:
            step = numbered_name("SVIN", number, len(sources))
            lines.append(f"//*  {step:<8} SAVE {source.name} INTCODE\n")
    lines.append("//*  RUN       LOAD ALL INTCODE UNITS + BLIBI + ICLIB\n")
    lines.append("//*\n")
    return "".join(lines)


def temp_output_dd(ddname: str, dsn: str, disposition: str = "PASS") -> str:
    return (
        f"//{ddname:<8} DD  DSN={dsn},UNIT=SYSDA,\n"
        "//             SPACE=(80,(1000,500)),\n"
        "//             DCB=(RECFM=FB,LRECL=80,BLKSIZE=80),\n"
        f"//             DISP=(NEW,{disposition})\n"
    )


def inline_dd(ddname: str, content: str) -> str:
    return f"//{ddname:<8} DD  DATA\n" + content + "/*\n"


def stage_step(step: str, title: str, dsn: str, content: str) -> str:
    return (
        jcl_banner(title, f"OUTPUT DATASET: {dsn}")
        + f"//{step:<8} EXEC PGM=IEBGENER,COND=(4,LT)\n"
        + "//SYSPRINT DD  SYSOUT=*\n"
        + "//SYSIN    DD  DUMMY\n"
        + f"//SYSUT2   DD  DSN={dsn},UNIT=SYSDA,\n"
        + "//             SPACE=(80,(1000,500)),\n"
        + "//             DCB=(RECFM=FB,LRECL=80,BLKSIZE=80),\n"
        + "//             DISP=(NEW,PASS)\n"
        + "//SYSUT1   DD  *\n"
        + content
        + "/*\n"
        + "//*\n"
    )


def save_step(step: str, kind: str, number: int, source: Path, dsn: str) -> str:
    begin, end = save_markers(kind, number)
    label = kind.upper()
    return (
        jcl_banner(
            f"SAVE {label} - COMPILATION UNIT {number}",
            f"SOURCE: {source.name}",
            f"COPY {dsn} TO MARKED SYSOUT FOR HOST RECOVERY",
        )
        + f"//{step:<8} EXEC PGM=IEBGENER,COND=(4,LT)\n"
        + "//SYSPRINT DD  SYSOUT=*\n"
        + "//SYSIN    DD  DUMMY\n"
        + "//SYSUT1   DD  *\n"
        + f"{begin}\n"
        + "/*\n"
        + f"//         DD  DSN={dsn},DISP=(OLD,PASS)\n"
        + "//         DD  *\n"
        + f"{end}\n"
        + "/*\n"
        + "//SYSUT2   DD  SYSOUT=*,DCB=(RECFM=FB,LRECL=80,BLKSIZE=80)\n"
        + "//*\n"
    )


def intin_concat(parts: list[tuple[str, str]]) -> str:
    if not parts:
        raise ValueError("empty INTIN concatenation")
    lines = []
    for index, (dsn, disposition) in enumerate(parts):
        ddname = "INTIN" if index == 0 else ""
        lines.append(f"//{ddname:<8} DD  DSN={dsn},DISP=(OLD,{disposition})\n")
    return "".join(lines)


def runtime_step(
    step: str,
    title: str,
    details: tuple[str, ...],
    intin_parts: list[tuple[str, str]],
    extra_dds: str = "",
) -> str:
    installed = INSTALLED_LOAD is not None
    return (
        jcl_banner(title, *details)
        + (f"//{step:<8} EXEC PGM=ICINT19,REGION=256K,TIME=(,30),COND=(4,LT)\n"
           if installed else f"//{step:<8} EXEC PGM=RUNMOD,REGION=256K,COND=(4,LT)\n")
        + (f"//STEPLIB  DD  DSN={INSTALLED_LOAD},DISP=SHR\n"
           if installed else "//STEPLIB  DD  DSN=&&GOSET,DISP=(OLD,PASS)\n")
        + "//SYSPRINT DD  SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)\n"
        + intin_concat(intin_parts)
        + extra_dds
        + "//SYSUDUMP DD  SYSOUT=*\n"
        + "//*\n"
    )


def build_deck(
    interpreter: Path,
    sources: list[Path],
    job_name: str,
    listing: str,
    named_dds: list[tuple[str, Path]],
    save_ocode: bool = False,
    save_intcode: bool = False,
    installed_load: str | None = None,
    iclib_path: Path | None = None,
) -> str:
    global INSTALLED_LOAD
    INSTALLED_LOAD = installed_load
    if installed_load is None:
        if interpreter is None:
            raise ValueError("interpreter source is required without --installed-icint")
        make_asm = load_make_asm()
        asm_source = make_asm.check_source(interpreter)
        entry = (make_asm.source_entry(asm_source) or "ICINT").upper()
        if not MVS_NAME.fullmatch(entry):
            raise ValueError(f"cannot infer valid interpreter entry point from {interpreter}")

    bcpl_sources = [
        read_ascii_records(source, f"BCPL source {source.name}")
        for source in sources
    ]
    named_inputs = [
        (name, path, read_ascii_records(path, f"--dd {name} input"))
        for name, path in named_dds
    ]
    syni = read_intcode_records(SYNI, "SYNI")
    trni = read_intcode_records(TRNI, "TRNI")
    cgi = read_intcode_records(CGI, "CGI")
    blibi = read_intcode_records(BLIBI, "BLIBI")
    iclib = read_intcode_records(iclib_path or ICLIB, "ICLIB")
    asm_options, link_options = PROFILES[listing]

    deck = (
        f"//{job_name:<8} JOB (BCPL),'BCPL COMPILE RUN',CLASS=A,MSGCLASS=A,\n"
        "//             MSGLEVEL=(1,1)\n"
        + job_map(
            interpreter if interpreter is not None else Path("MR10_LOAD(ICINT19)"),
            sources,
            listing,
            save_ocode,
            save_intcode,
            named_dds,
            installed_load,
        )
    )
    if installed_load is None:
        deck += (
          jcl_banner(
            "PHASE 1 - ASSEMBLE ICINT",
            f"SOURCE: {interpreter.name}",
            f"PROFILE: {listing.upper()}",
        )
        + "//ASM      EXEC PGM=IFOX00,\n"
        + f"//             PARM='{asm_options}',REGION=256K\n"
        + "//SYSLIB   DD  DSN=SYS1.MACLIB,DISP=SHR\n"
        + "//SYSUT1   DD  UNIT=SYSDA,SPACE=(1700,(600,100))\n"
        + "//SYSUT2   DD  UNIT=SYSDA,SPACE=(1700,(300,50))\n"
        + "//SYSUT3   DD  UNIT=SYSDA,SPACE=(1700,(300,50))\n"
        + "//SYSPRINT DD  SYSOUT=*\n"
        + "//SYSPUNCH DD  DUMMY\n"
        + "//SYSGO    DD  DSN=&&OBJSET,UNIT=SYSDA,SPACE=(80,(300,100)),\n"
        + "//             DISP=(MOD,PASS)\n"
        + "//SYSIN    DD  *\n"
        + asm_source
        + "/*\n"
        + "//*\n"
        + jcl_banner(
            "PHASE 2 - LINK-EDIT ICINT",
            f"ENTRY: {entry}",
            "OUTPUT: &&GOSET(RUNMOD)",
        )
        + f"//LKED     EXEC PGM=IEWL,PARM='{link_options}',REGION=256K,\n"
        + "//             COND=(4,LT,ASM)\n"
        + "//SYSLIN   DD  DSN=&&OBJSET,DISP=(OLD,DELETE)\n"
        + "//         DD  *\n"
        + f"  ENTRY {entry}\n"
        + "  NAME RUNMOD(R)\n"
        + "/*\n"
        + "//SYSLMOD  DD  DSN=&&GOSET(RUNMOD),UNIT=SYSDA,\n"
        + "//             SPACE=(1024,(50,20,1)),DISP=(MOD,PASS)\n"
        + "//SYSUT1   DD  UNIT=SYSDA,SPACE=(1024,(50,20))\n"
        + "//SYSPRINT DD  SYSOUT=*\n"
        + "//*\n"
        )
    else:
        deck += jcl_banner("USE INSTALLED MR10 INTERPRETER",
                           f"LOAD LIBRARY: {installed_load}",
                           "PROGRAM: ICINT19; NO ASM OR LKED STEP")

    deck += stage_step("STGSYNI", "STAGE COMPILER PHASE - SYNI", "&&SYNI", syni)
    deck += stage_step("STGTRNI", "STAGE COMPILER PHASE - TRNI", "&&TRNI", trni)
    deck += stage_step("STGCGI", "STAGE CODE GENERATOR - CGI", "&&CGI", cgi)
    deck += stage_step("STGBLIB", "STAGE RUNTIME - BLIBI", "&&BLIBI", blibi)
    deck += stage_step("STGICLIB", "STAGE RUNTIME - ICLIB", "&&ICLIB", iclib)

    count = len(sources)
    named_dd_text = "".join(
        inline_dd(name, content) for name, _path, content in named_inputs
    )
    for number, (source, bcpl) in enumerate(zip(sources, bcpl_sources), 1):
        ocode = ocode_dsn(number)
        intcode = intcode_dsn(number)
        comp_step = numbered_name("COMP", number, count)
        cg_step = numbered_name("CG", number, count)

        comp_dds = (
            inline_dd("SYSIN", bcpl)
            + named_dd_text
            + temp_output_dd("OCODE", ocode)
        )
        details = [f"SOURCE: {source.name}", f"OUTPUT: {ocode}"]
        if named_dds:
            details.append(
                "NAMED INPUT DDS: " + ", ".join(name for name, _ in named_dds)
            )
        deck += runtime_step(
            comp_step,
            f"COMPILE {number} - BCPL TO OCODE",
            tuple(details),
            [
                ("&&SYNI", "PASS"),
                ("&&TRNI", "PASS"),
                ("&&BLIBI", "PASS"),
                ("&&ICLIB", "PASS"),
            ],
            comp_dds,
        )

        if save_ocode:
            save_name = numbered_name("SVOC", number, count)
            deck += save_step(save_name, "ocode", number, source, ocode)

        cg_dds = (
            f"//SYSIN    DD  DSN={ocode},DISP=(OLD,DELETE)\n"
            + temp_output_dd("INTCODE", intcode)
        )
        deck += runtime_step(
            cg_step,
            f"CODE GENERATION {number} - OCODE TO INTCODE",
            (f"SOURCE: {ocode}", f"OUTPUT: {intcode}"),
            [
                ("&&CGI", "PASS"),
                ("&&BLIBI", "PASS"),
                ("&&ICLIB", "PASS"),
            ],
            cg_dds,
        )

        if save_intcode:
            save_name = numbered_name("SVIN", number, count)
            deck += save_step(save_name, "intcode", number, source, intcode)

    run_parts = [(intcode_dsn(number), "DELETE") for number in range(1, count + 1)]
    run_parts.extend([
        ("&&BLIBI", "DELETE"),
        ("&&ICLIB", "DELETE"),
    ])
    module_list = " + ".join(intcode_dsn(number) for number in range(1, count + 1))
    deck += runtime_step(
        "RUN",
        "EXECUTE COMPILED BCPL PROGRAM",
        (f"INPUT: {module_list} + &&BLIBI + &&ICLIB",),
        run_parts,
        named_dd_text,
    )

    deck += "//\n"
    return deck


def read_printer() -> str:
    if not PRINTER.is_file():
        return ""
    try:
        return PRINTER.read_text(encoding="latin-1", errors="replace")
    except OSError as exc:
        raise RuntimeError(f"cannot read printer report {PRINTER}: {exc}") from exc


def printer_offset() -> int:
    if not PRINTER.exists():
        return 0
    try:
        return PRINTER.stat().st_size
    except OSError as exc:
        raise RuntimeError(f"cannot stat printer report {PRINTER}: {exc}") from exc


def submit_job(jcl_path: Path, reader_host: str, reader_port: int) -> int:
    try:
        deck = jcl_path.read_bytes()
    except OSError as exc:
        raise RuntimeError(f"cannot read JCL deck {jcl_path}: {exc}") from exc
    if not deck.endswith(b"\n"):
        deck += b"\n"
    try:
        before = printer_offset()
        SESSION.capture(before)
        with socket.create_connection(
            (reader_host, reader_port), timeout=10.0
        ) as sock:
            sock.sendall(deck)
    except OSError as exc:
        raise RuntimeError(
            f"cannot submit JCL to {reader_host}:{reader_port}: {exc}"
        ) from exc
    return before


def find_new_job_number(job_name: str, start_offset: int) -> int | None:
    if not PRINTER.is_file():
        return None
    try:
        with PRINTER.open("rb") as stream:
            stream.seek(start_offset)
            data = stream.read()
    except OSError as exc:
        raise RuntimeError(f"cannot read printer report {PRINTER}: {exc}") from exc

    text = data.decode("latin-1", errors="replace")
    escaped = re.escape(job_name)
    patterns = (
        re.compile(rf"\bJOB\s+([0-9]+)\b.*\b{escaped}\b"),
        re.compile(rf"\b{escaped}\b.*\bJOB\s+([0-9]+)\b"),
    )
    for line in text.splitlines():
        if "****A  START" not in line:
            continue
        for pattern in patterns:
            match = pattern.search(line)
            if match is not None:
                return int(match.group(1))
    return None


def wait_for_new_job(
    job_name: str,
    start_offset: int,
    timeout: float,
    poll: float,
) -> int:
    deadline = time.monotonic() + timeout
    while True:
        number = find_new_job_number(job_name, start_offset)
        if number is not None:
            SESSION.bind(start_offset, number)
            return number
        if time.monotonic() >= deadline:
            raise TimeoutError(
                f"could not find JES job number for {job_name} "
                f"within {timeout:g} seconds"
            )
        time.sleep(poll)


def job_banner(job_number: int) -> str:
    return f"JOB {job_number:4d}"


def extract_complete_job(report: str, job_number: int) -> str | None:
    wanted = job_banner(job_number)
    lines = report.splitlines()
    # JES job numbers are reused. Select the most recent START,
    # never an older completed occurrence with the same job number.
    start = None
    for index, line in enumerate(lines):
        if "****A  START" in line and wanted in line:
            start = index + 1
    if start is None:
        return None
    for index in range(start, len(lines)):
        if "****A   END" in lines[index] and wanted in lines[index]:
            return "\n".join(lines[start:index]) + "\n"
    # The latest occurrence has not completed. Do not return an older job.
    return None


def wait_for_job_report(job_number: int, timeout: float, poll: float) -> str:
    deadline = time.monotonic() + timeout
    while True:
        window = SESSION.read(job_number)
        job = extract_complete_job(read_printer() if window is None else window, job_number)
        if job is not None:
            return job
        if time.monotonic() >= deadline:
            raise TimeoutError(
                f"job {job_number} did not complete within {timeout:g} seconds"
            )
        time.sleep(poll)


def interpreted_execution_codes(job_report: str) -> list[int | None]:
    lines = [line.replace("\f", "") for line in job_report.splitlines()]
    starts = [
        index
        for index, line in enumerate(lines)
        if line.strip() == "INTCODE SYSTEM ENTERED"
    ]
    codes: list[int | None] = []
    code_pattern = re.compile(r"EXECUTION CYCLES\s*=\s*\d+,\s*CODE\s*=\s*(-?\d+)")
    for position, start in enumerate(starts):
        stop = starts[position + 1] if position + 1 < len(starts) else len(lines)
        code = None
        for line in lines[start:stop]:
            match = code_pattern.search(line)
            if match is not None:
                code = int(match.group(1))
                break
        codes.append(code)
    return codes


def validate_compiler_pipeline(job_report: str, module_count: int) -> None:
    codes = interpreted_execution_codes(job_report)
    expected = module_count * 2 + 1
    if len(codes) < expected:
        raise RuntimeError(
            "compiler pipeline did not reach final RUN step "
            f"(found {len(codes)} ICINT execution(s), expected {expected})"
        )

    for number in range(1, module_count + 1):
        comp_index = (number - 1) * 2
        cg_index = comp_index + 1
        comp_code = codes[comp_index]
        cg_code = codes[cg_index]
        if comp_code is None:
            raise RuntimeError(
                f"BCPL compile unit {number} has no execution-completion record"
            )
        if comp_code != 0:
            raise RuntimeError(f"BCPL compile unit {number} failed with code {comp_code}")
        if cg_code is None:
            raise RuntimeError(
                f"CGI unit {number} has no execution-completion record"
            )
        if cg_code != 0:
            raise RuntimeError(f"CGI unit {number} failed with code {cg_code}")


def extract_final_results(job_report: str, module_count: int) -> str:
    lines = [line.replace("\f", "") for line in job_report.splitlines()]
    starts = [
        index
        for index, line in enumerate(lines)
        if line.strip() == "INTCODE SYSTEM ENTERED"
    ]
    expected = module_count * 2 + 1
    if len(starts) < expected:
        raise RuntimeError(
            "compiler pipeline did not reach final RUN step "
            f"(found {len(starts)} ICINT execution(s), expected {expected})"
        )

    start = starts[-1]
    execution_end = None
    mapstore_end = None
    for index in range(start, len(lines)):
        stripped = lines[index].strip()
        if stripped.startswith("EXECUTION CYCLES ="):
            execution_end = index
        if stripped == "*** END MAPSTORE ***":
            mapstore_end = index
            break

    if mapstore_end is not None:
        end = mapstore_end
    elif execution_end is not None:
        end = execution_end
    else:
        raise RuntimeError("final RUN output has no execution-completion record")

    return "\n".join(lines[start:end + 1]).strip("\r\n") + "\n"


def extract_saved_stream(job_report: str, kind: str, number: int) -> str:
    begin, end = save_markers(kind, number)
    lines = [line.replace("\f", "") for line in job_report.splitlines()]
    begin_index = None
    for index, line in enumerate(lines):
        if line.strip() == begin:
            begin_index = index + 1
            break
    if begin_index is None:
        raise RuntimeError(
            f"saved {kind.upper()} unit {number} begin marker not found"
        )

    records = []
    for line in lines[begin_index:]:
        if line.strip() == end:
            content = "\n".join(record.rstrip() for record in records).rstrip()
            if not content:
                raise RuntimeError(f"saved {kind.upper()} unit {number} is empty")
            return content + "\n"
        records.append(line)

    raise RuntimeError(f"saved {kind.upper()} unit {number} end marker not found")


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="compile-and-run",
        description=(
            "Compile one or more BCPL modules through SYNI/TRNI and CGI under "
            "ICINT, then load/run their INTCODE with BLIBI and ICLIB."
        ),
        epilog=(
            "Example: tools/mr10/compile-and-run --results --save-ocode "
            "--save-intcode --dd EXTRA=extra.bcpl mr10-kit-compiler/asm/icintv15.asm "
            "main.bcpl +module2.bcpl"
        ),
    )
    parser.add_argument(
        "--installed-icint", metavar="LOGICAL",
        help="use ICINT19 in dspal logical load library (e.g. MR10_LOAD); omit interpreter source",
    )
    parser.add_argument("interpreter", nargs="?",
                        help="IFOX ICINT assembler source (legacy mode)")
    parser.add_argument("source", nargs="?", help="primary BCPL source module")
    parser.add_argument(
        "modules",
        nargs="*",
        metavar="+MODULE",
        help="additional BCPL module; repeat in desired INTCODE load order",
    )
    parser.add_argument(
        "--dd",
        action="append",
        default=[],
        metavar="NAME=PATH",
        help=(
            "make an ASCII host file available as named input DDNAME on every "
            "BCPL compile step and the final RUN step; repeat as needed"
        ),
    )
    parser.add_argument(
        "--iclib", metavar="PATH",
        help="alternate MR10 ICLIB INTCODE source (default: canonical source/iclib.int)",
    )
    parser.add_argument(
        "--results",
        action="store_true",
        help="wait for completion and print only the final BCPL program results",
    )
    parser.add_argument(
        "--save-ocode",
        action="store_true",
        help="save generated OCODE as workarea/MODULE.ocode for each module",
    )
    parser.add_argument(
        "--save-intcode",
        action="store_true",
        help="save generated INTCODE as workarea/MODULE.intcode for each module",
    )
    parser.add_argument(
        "--artifact-dir",
        metavar="PATH",
        help="directory within workarea/ for saved OCODE and INTCODE (default: workarea/)",
    )
    parser.add_argument(
        "--jcl",
        metavar="PATH",
        help="generated JCL deck (default: workarea/compile-and-run-SOURCE.jcl)",
    )
    parser.add_argument(
        "--job-name",
        metavar="NAME",
        help="override the generated MVS JOB name",
    )
    parser.add_argument(
        "--listing",
        choices=tuple(PROFILES),
        default="light",
        help="assembler/linker listing profile (default: light)",
    )
    parser.add_argument(
        "--reader-host",
        default=DEFAULT_READER_HOST,
        metavar="HOST",
        help=f"Hercules socket-reader host (default: {DEFAULT_READER_HOST})",
    )
    parser.add_argument(
        "--reader-port",
        type=int,
        default=DEFAULT_READER_PORT,
        metavar="PORT",
        help=f"Hercules socket-reader port (default: {DEFAULT_READER_PORT})",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        metavar="SECONDS",
        help=f"maximum wait for JES/result completion (default: {DEFAULT_TIMEOUT:g})",
    )
    parser.add_argument(
        "--poll",
        type=float,
        default=DEFAULT_POLL,
        metavar="SECONDS",
        help=f"printer-report polling interval (default: {DEFAULT_POLL:g})",
    )
    return parser


def normalize_installed_positionals(args) -> None:
    # The positional grammar also supports legacy INTERPRETER SOURCE.
    # In installed mode, the second positional is the first +MODULE.
    if args.source is not None:
        if not args.source.startswith("+") or args.source == "+":
            raise ValueError("installed mode requires SOURCE followed by +MODULE arguments")
        args.modules.insert(0, args.source)
    if args.interpreter is None:
        raise ValueError("BCPL source is required")
    args.source = args.interpreter
    args.interpreter = None


def main(argv=None) -> int:
    parser = make_parser()
    args = parser.parse_args(argv)

    try:
        installed_load = None
        if args.installed_icint:
            normalize_installed_positionals(args)
            from importlib.util import spec_from_file_location, module_from_spec
            core_path = ROOT / "tools" / "datasets" / "dspal-core.py"
            spec = spec_from_file_location("dspal_core_installed", core_path)
            if spec is None or spec.loader is None:
                raise RuntimeError(f"cannot load {core_path}")
            dcore = module_from_spec(spec)
            spec.loader.exec_module(dcore)
            cfg = dcore.load_config()
            logical = args.installed_icint.upper()
            if logical != "MR10_LOAD":
                raise ValueError("--installed-icint currently requires MR10_LOAD")
            lib = cfg["datasets"][logical]
            if str(lib.get("type", "")).lower() != "loadlib":
                raise ValueError(f"{logical} is not a load library")
            installed_load = dcore.full_dsn(cfg, lib)
        elif args.interpreter is None or args.source is None:
            raise ValueError("interpreter assembler and BCPL source arguments are required")
        interpreter = resolve_repo_path(args.interpreter) if args.interpreter else None
        primary = resolve_repo_path(args.source)
        modules = parse_modules(args.modules)
        iclib_path = resolve_repo_path(args.iclib) if args.iclib else None
        named_dds = parse_named_dds(args.dd)
        sources = [primary, *modules]

        if len(sources) > MAX_MODULES:
            raise ValueError(f"at most {MAX_MODULES} BCPL modules are supported")
        if interpreter is not None and not interpreter.is_file():
            raise ValueError(f"interpreter does not exist: {interpreter}")
        for source in sources:
            if not source.is_file():
                raise ValueError(f"BCPL source does not exist: {source}")
        for name, path in named_dds:
            if not path.is_file():
                raise ValueError(f"--dd {name} input does not exist: {path}")

        for description, path in (
            ("SYNI", SYNI),
            ("TRNI", TRNI),
            ("CGI", CGI),
            ("BLIBI", BLIBI),
            ("ICLIB", iclib_path or ICLIB),
        ):
            if not path.is_file():
                raise ValueError(f"{description} does not exist: {path}")

        if (args.save_ocode or args.save_intcode) and len(
            {source.stem for source in sources}
        ) != len(sources):
            raise ValueError(
                "saved intermediate files require unique BCPL source stems"
            )
        artifact_dir = resolve_repo_path(args.artifact_dir) if args.artifact_dir else WORKAREA
        if args.artifact_dir and not (args.save_ocode or args.save_intcode):
            raise ValueError("--artifact-dir requires --save-ocode or --save-intcode")
        if not artifact_dir.is_relative_to(WORKAREA.resolve()):
            raise ValueError("--artifact-dir must remain under workarea/")
        if args.save_ocode or args.save_intcode:
            artifact_dir.mkdir(parents=True, exist_ok=True)

        if not 1 <= args.reader_port <= 65535:
            raise ValueError("--reader-port must be between 1 and 65535")
        if args.timeout <= 0:
            raise ValueError("--timeout must be greater than zero")
        if args.poll <= 0:
            raise ValueError("--poll must be greater than zero")

        job_name = args.job_name.upper() if args.job_name else derive_job_name(primary)
        if not MVS_NAME.fullmatch(job_name):
            raise ValueError(
                "--job-name must be a valid MVS name of at most 8 characters"
            )

        deck = build_deck(
            interpreter=interpreter,
            sources=sources,
            job_name=job_name,
            listing=args.listing,
            named_dds=named_dds,
            save_ocode=args.save_ocode,
            save_intcode=args.save_intcode,
            installed_load=installed_load,
            iclib_path=iclib_path,
        )

        jcl_path = (
            resolve_repo_path(args.jcl)
            if args.jcl
            else WORKAREA / f"compile-and-run-{primary.stem}.jcl"
        )
        jcl_path.parent.mkdir(parents=True, exist_ok=True)
        jcl_path.write_text(deck, encoding="ascii", newline="\n")

        if args.save_ocode:
            for source in sources:
                output = artifact_dir / f"{source.stem}.ocode"
                if output.exists():
                    output.unlink()
        if args.save_intcode:
            for source in sources:
                output = artifact_dir / f"{source.stem}.intcode"
                if output.exists():
                    output.unlink()

        print(
            f"submitting {jcl_path.relative_to(ROOT)} as {job_name} "
            f"through reader port {args.reader_port}"
        )
        start_offset = submit_job(jcl_path, args.reader_host, args.reader_port)
        job_number = wait_for_new_job(
            job_name,
            start_offset,
            args.timeout,
            args.poll,
        )
        print(f"JOB {job_number}")

        report = None
        if args.results or args.save_ocode or args.save_intcode:
            report = wait_for_job_report(job_number, args.timeout, args.poll)
            validate_compiler_pipeline(report, len(sources))

        if args.save_ocode:
            for number, source in enumerate(sources, 1):
                output = artifact_dir / f"{source.stem}.ocode"
                output.write_text(
                    extract_saved_stream(report, "ocode", number),
                    encoding="ascii",
                    newline="\n",
                )
                print(f"saved OCODE: {output.relative_to(ROOT)}")

        if args.save_intcode:
            for number, source in enumerate(sources, 1):
                output = artifact_dir / f"{source.stem}.intcode"
                output.write_text(
                    extract_saved_stream(report, "intcode", number),
                    encoding="ascii",
                    newline="\n",
                )
                print(f"saved INTCODE: {output.relative_to(ROOT)}")

        if args.results:
            sys.stdout.write(extract_final_results(report, len(sources)))

        return 0

    except (ValueError, RuntimeError, OSError, TimeoutError) as exc:
        print(f"compile-and-run: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
