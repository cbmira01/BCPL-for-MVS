"""Standard Library tape members written by the host at freeze time (REL.2 E5): SECTAB, SAMPJCL and MANUAL.

* SECTAB  the section address table (assembler source) for example 1, the same text the host table generator
          `tools/checks/bsl_table.py` writes, so a recipient has a ready-made table to copy and edit.
* SAMPJCL a site-independent job body (no JOB card, placeholder names, see tape_jcl.py) that compiles example 1
          with the shipped native compiler, assembles SECTAB, links with the shipped section objects and runs it.
          It is a DRAFT until the REL.2 bench round judges it: nothing here proves it runs.
* MANUAL  the reference manual as plain ASCII text records of at most 72 characters.

Offline only. The generated members stay in this process or an output directory the caller names.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
MANUAL_SOURCE = ROOT / "docs/product/Reference-for-the-BCPL-Standard-Library.md"
EXAMPLE = {"name": "BSLEX1", "member": "EX1", "expected": "EX1EXP", "sections": ["BSLSTR", "BSLCVT"]}
HEADER_MEMBERS = ["BSLCHR", "BSLSTR", "BSLCVT", "BSLMATH", "BSLARR", "BSLSORT", "BSLCOLL"]
P = "@HLQ@.BCPL.@SITE@."


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def section_table(sections: list[str]) -> str:
    return _load(ROOT / "tools/checks/bsl_table.py", "bsl_table_rel2").table_source(sections)


def _cards(lines: list[str]) -> str:
    return "\n".join(lines) + "\n"


def sample_job(example: dict = EXAMPLE) -> str:
    """Placeholder-form job body for one example. Every statement is at most 66 columns before tailoring."""
    out = [
        "//* BSLSAMP - COMPILE, LINK AND RUN BSL EXAMPLE 1 ON THE INSTALLED SYSTEM.",
        "//* SUPPLY A JOB CARD FIRST. TAILOR FIRST: SEE THE TAPE COPY NOTES.",
        f"//* COMPARE THE PRINTED OUTPUT WITH MEMBER {example['expected']} OF BSL.SAMPLE.",
        "//HDR0     EXEC PGM=IEBGENER",
        "//SYSPRINT DD SYSOUT=*",
        "//SYSIN    DD DUMMY",
        f"//SYSUT1   DD DSN={P}CAMBRIDG.LIBRARY(LIBHDR),",
        "//             DISP=SHR",
        "//SYSUT2   DD DSN=&&HDR,UNIT=SYSDA,SPACE=(TRK,(2,1)),",
        "//             DCB=(DSORG=PS,RECFM=FB,LRECL=80,BLKSIZE=800),",
        "//             DISP=(NEW,PASS)",
    ]
    for n, member in enumerate(HEADER_MEMBERS, 1):
        first = n == 1
        out += [
            f"//HB{n}      EXEC PGM=IEBGENER,COND=(0,NE)",
            "//SYSPRINT DD SYSOUT=*",
            "//SYSIN    DD DUMMY",
            f"//SYSUT1   DD DSN={P}BSL.HEADERS({member}),",
            "//             DISP=SHR",
            f"//SYSUT2   DD DSN=&&HDRLIB({member}),",
            "//             DISP=(NEW,PASS),UNIT=SYSDA,SPACE=(TRK,(5,5,5)),"
            if first else "//             DISP=(OLD,PASS),",
            "//             DCB=(DSORG=PO,RECFM=FB,LRECL=80,BLKSIZE=80)",
        ]
    out += [
        "//CMP      EXEC PGM=CBRCOMP,REGION=1024K,",
        "//             TIME=(,10),",
        "//             PARM='/',",
        "//             COND=(0,NE)",
        f"//STEPLIB  DD DSN={P}CAMBRIDG.LOAD,DISP=SHR",
        "//SYSPRINT DD SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)",
        "//SYSUDUMP DD SYSOUT=*",
        f"//SYSIN    DD DSN={P}BSL.SAMPLE({example['member']}),",
        "//             DISP=SHR",
        "//HEADERS  DD DSN=&&HDRLIB,DISP=(OLD,PASS),",
        "//             DCB=(DSORG=PO,RECFM=FB,LRECL=80,BLKSIZE=80)",
        "//LIBHDR   DD DSN=&&HDR,DISP=(OLD,PASS)",
        "//SYSGO    DD DSN=&&OAPP,UNIT=SYSDA,SPACE=(TRK,(40,20)),",
        "//             DCB=(DSORG=PS,RECFM=FB,LRECL=80,BLKSIZE=800),",
        "//             DISP=(NEW,PASS)",
        "//TAB      EXEC PGM=IFOX00,REGION=4000K,",
        "//             PARM='OBJECT,NODECK,NOLIST,NOXREF',",
        "//             COND=(0,NE)",
        "//SYSLIB   DD DSN=SYS1.MACLIB,DISP=SHR",
        "//SYSUT1   DD UNIT=SYSDA,SPACE=(1700,(2000,500))",
        "//SYSUT2   DD UNIT=SYSDA,SPACE=(1700,(1000,200))",
        "//SYSUT3   DD UNIT=SYSDA,SPACE=(1700,(1000,200))",
        "//SYSPRINT DD SYSOUT=*",
        "//SYSPUNCH DD DUMMY",
        "//SYSGO    DD DSN=&&OTAB,UNIT=SYSDA,SPACE=(80,(500,100)),",
        "//             DISP=(NEW,PASS)",
        f"//SYSIN    DD DSN={P}BSL.SAMPLE(SECTAB),",
        "//             DISP=SHR",
        "//LNK      EXEC PGM=IEWL,REGION=1024K,",
        "//             COND=(0,NE),",
        "//             PARM='NCAL,LIST,XREF,MAP'",
        f"//OBJ      DD DSN={P}CAMBRIDG.OBJ,DISP=SHR",
        f"//BOOT     DD DSN={P}BOOT.OBJ,DISP=SHR",
        f"//BSL      DD DSN={P}BSL.OBJ,DISP=SHR",
        "//SYSLIN   DD DSN=&&OAPP,DISP=(OLD,PASS)",
        "//         DD DSN=&&OTAB,DISP=(OLD,PASS)",
        "//         DD *",
        " INCLUDE OBJ(NCCLIB)",
        " INCLUDE OBJ(NCCAPT)",
        " INCLUDE OBJ(NCCIO)",
        " INCLUDE OBJ(NCCMAIN)",
        " INCLUDE OBJ(NCCSEC)",
        " INCLUDE OBJ(NCCLEV)",
        " INCLUDE BOOT(BCPLMEM)",
        " INCLUDE BOOT(BCPLBYTE)",
        " INCLUDE BOOT(BCPLRGS)",
        " INCLUDE BOOT(BCPLREG)",
        *[f" INCLUDE BSL({s})" for s in example["sections"]],
        f" ENTRY {example['name']}",
        f" NAME {example['name']}(R)",
        "/*",
        "//SYSLMOD  DD DSN=&&LOAD(" + example["name"] + "),UNIT=SYSDA,",
        "//             SPACE=(1024,(100,20,1)),DISP=(NEW,PASS)",
        "//SYSUT1   DD UNIT=SYSDA,SPACE=(1024,(300,80))",
        "//SYSPRINT DD SYSOUT=*",
        "//RUN      EXEC PGM=*.LNK.SYSLMOD,REGION=512K,",
        "//             TIME=(,1),",
        "//             COND=(0,NE)",
        "//SYSPRINT DD SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)",
        "//SYSUDUMP DD SYSOUT=*",
    ]
    return _cards(out)


MD_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
ASCII_MAP = {"\u2014": "--", "\u2013": "-", "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2026": "...",
             "\u00a0": " ", "\u2192": "->", "\u2264": "<=", "\u2265": ">="}


def manual_text(markdown: str, width: int = 72) -> str:
    """Plain ASCII text from the manual: markup removed, paragraphs wrapped, table rows kept one per line."""
    import textwrap
    lines = []
    for raw in markdown.splitlines():
        text = MD_LINK.sub(r"\1", raw).replace("`", "").replace("**", "")
        text = text.lstrip("# ") if text.startswith("#") else text
        for bad, good in ASCII_MAP.items():
            text = text.replace(bad, good)
        if re.fullmatch(r"\|?[\s:|-]+\|?", text) and "|" in text:
            continue
        if text.startswith("|"):
            text = " ".join(c.strip() for c in text.strip("|").split("|") if c.strip())
        text = text.expandtabs(4).rstrip()
        if not text:
            lines.append("")
            continue
        indent = re.match(r" *", text).group(0)
        lines.extend(textwrap.wrap(text, width=width, subsequent_indent=indent, break_long_words=True) or [""])
    bad = sorted({ch for line in lines for ch in line if not (32 <= ord(ch) < 127)})
    if bad:
        raise ValueError(f"non-ASCII characters left in the manual text: {bad!r}")
    return "\n".join(lines).rstrip("\n") + "\n"


def render() -> dict[str, str]:
    return {"SECTAB": section_table(EXAMPLE["sections"]), "SAMPJCL": sample_job(),
            "MANUAL": manual_text(MANUAL_SOURCE.read_text(encoding="utf-8"))}
