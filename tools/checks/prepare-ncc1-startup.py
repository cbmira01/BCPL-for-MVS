#!/usr/bin/env python3
"""Prepare job-private NCC.1 startup probes; never submit JES jobs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "native-cambridge-compiler/tests/ncc1"
ASM = ROOT / "core-runtime/asm"
LIB = ROOT / "core-runtime/source/blib"
CORE = runpy.run_path(str(ROOT / "tools/datasets/dspal-core.py"))
RUNTIME = ("BCPLMEM", "BCPLBYTE", "BCPLRGS", "BCPLREG")


def read(path, width=71):
    rows = path.read_text("ascii").splitlines()
    if not rows or any(len(row) > width or "\t" in row or (width == 71 and row.startswith("//"))
                       or row in ("/*", "Z9") for row in rows):
        raise ValueError(f"invalid source cards: {path}")
    return "\n".join(rows) + "\n"


def dsn(config, role):
    return CORE["full_dsn"](config, config["datasets"][role])


def private_output(name, blksize=800):
    return (f"//SYSGO    DD DSN=&&{name},UNIT=SYSDA,SPACE=(TRK,(10,5)),\n"
            f"//             DCB=(DSORG=PS,RECFM=FB,LRECL=80,BLKSIZE={blksize}),\n"
            "//             DISP=(NEW,PASS)\n")


def compile_bcpl(config, step, name, source, *, compblib=False):
    return (f"//{step:<8} EXEC PGM=ICINT20G,REGION=384K,TIME=(,30),\n"
            "//             PARM='/',COND=(0,NE)\n"
            f"//STEPLIB  DD DSN={dsn(config, 'CAMB_LOAD')},DISP=SHR\n"
            f"//INTIN    DD DSN={dsn(config, 'CAMB_INTCODE')}(RSTCOMP),DISP=SHR\n"
            "//SYSPRINT DD SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)\n"
            "//SYSUDUMP DD SYSOUT=*\n"
            "//SYSIN    DD DATA,DLM=Z9\n" + source + "Z9\n"
            f"//LIBHDR   DD DSN={dsn(config, 'BOOT_SOURCE')}(LIBHDR),DISP=SHR\n"
            + ("//         DD DATA,DLM=Z9\nGLOBAL $( ABORT:112 $)\nZ9\n"
               if compblib else "")
            + "".join(f"//{header:<8} DD DSN={dsn(config, 'BOOT_SOURCE')}({header}),DISP=SHR\n"
                      for header in ("SYNHDR", "TRNHDR", "CGHDR"))
            # Direct / compilation has SYSGO only, as in the accepted
            # CBR.5 and installed ICINT20G campaigns. A CODE DD, even
            # DUMMY, makes FINDOUTPUT("CODE") select a text stream.
            + private_output(name))


def assembly(step, name, source):
    return (f"//{step:<8} EXEC PGM=IFOX00,REGION=512K,COND=(0,NE),\n"
            "//             PARM='OBJECT,NODECK,LIST,XREF'\n"
            "//SYSLIB   DD DSN=SYS1.MACLIB,DISP=SHR\n"
            "//SYSUT1   DD UNIT=SYSDA,SPACE=(1700,(600,100))\n"
            "//SYSUT2   DD UNIT=SYSDA,SPACE=(1700,(300,50))\n"
            "//SYSUT3   DD UNIT=SYSDA,SPACE=(1700,(300,50))\n"
            "//SYSPRINT DD SYSOUT=*\n//SYSPUNCH DD DUMMY\n"
            + private_output(name) + "//SYSIN    DD *\n" + source + "/*\n")


def table(addresses):
    if not addresses:
        return read(ASM / "bcplstb-empty.asm")
    names = ",".join(dict.fromkeys(addresses))
    return ("BCPLSTB  CSECT\n         ENTRY BSECBEG,BSECEND\n"
            f"         EXTRN {names}\nBSECBEG  DS    0F\n"
            f"         DC    A({','.join(addresses)})\nBSECEND  EQU   *\n"
            "         END   BCPLSTB\n")


def malformed(kind):
    # A controlled synthetic CSECT with actual bytes through its declared
    # end; the primary is a real BCPL program and must never reach START.
    sentinel = "" if kind == "sentinel" else "         DC    F'600',F'0'\n"
    export = {"offset": "-4", "alignment": "601", "owner": "600",
              "sentinel": "600", "zero": "0", "core": "1240"}[kind]
    # Sentinel max must encompass a core collision as well.
    if kind == "core":
        sentinel = "         DC    F'1240',F'0'\n"
    if kind == "alignment":
        sentinel = "         DC    F'604',F'0'\n"
    return ("BADSEC   CSECT\n         DC    10X'00'\n"
            "         DC    AL2(BADEND-BADSEC)\n"
            "         DC    28X'00'\n"
            "         DC    X'0700070007000700'\n"
            + sentinel + f"         DC    F'{export}',A(BADSEC+40)\n"
            "BADEND   EQU   *\n         END   BADSEC\n")


def link(config, name, entry, objs, *, run=True):
    load = "L" + name
    dd = "".join(f"//{'SYSLIN' if i == 0 else '':<8} DD DSN=&&{obj},DISP=(OLD,PASS)\n"
                 for i, obj in enumerate(objs))
    deck = (f"//{load:<8} EXEC PGM=IEWL,REGION=1024K,COND=(0,NE),\n"
            "//             PARM='NCAL,LIST,XREF,MAP'\n"
            f"//OBJ      DD DSN={dsn(config, 'BOOT_OBJ')},DISP=SHR\n"
            + dd + "//         DD *\n"
            + "".join(f" INCLUDE OBJ({obj})\n" for obj in RUNTIME)
            + f" ENTRY {entry}\n NAME {entry}(R)\n/*\n"
            f"//SYSLMOD  DD DSN=&&{load}({entry}),UNIT=SYSDA,\n"
            "//             SPACE=(1024,(100,20,1)),DISP=(NEW,PASS)\n"
            "//SYSUT1   DD UNIT=SYSDA,SPACE=(1024,(100,20))\n"
            "//SYSPRINT DD SYSOUT=*\n")
    if run:
        deck += (f"//R{name:<7} EXEC PGM=*.{load}.SYSLMOD,REGION=512K,TIME=(,1),\n"
                 "//             COND=(0,NE)\n"
                 "//SYSPRINT DD SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)\n"
                 "//SYSUDUMP DD SYSOUT=*\n")
    return deck


def start(config, name):
    card = CORE["authenticated_job_card"](config, name, "NCC1 PRIVATE", True)
    return "\n".join(card) + "\n"


def common():
    return (assembly("ASAPT", "APT", read(ASM / "bcplapt.asm"))
            + assembly("ASIO", "IO", read(ASM / "bcplio.asm"))
            + assembly("ASMAIN", "MAIN", read(ASM / "bcplmain.asm"))
            + assembly("ASSEC", "SEC", read(ASM / "bcplsect.asm"))
            + assembly("ASLEV", "LEV", read(ASM / "bcpllevel.asm")))


def decks(config):
    shared = ["APT", "IO", "MAIN", "SEC", "LEV"]
    # One positive campaign: identical temporary runtime objects and ordinary
    # library reused across all links, including reversed link order.
    text = start(config, "NCC1POS") + common()
    for step, obj, file in (("CEMPTY", "EMPTY", "empty"), ("CFIRST", "FIRST", "primary"),
                            ("COTHER", "OTHER", "secondary"), ("CLEVEL", "LEVEL", "level"),
                            ("CBAPP", "BAPP", "blib"), ("CCAPP", "CAPP", "compblib")):
        text += compile_bcpl(config, step, obj, read(FIX / (file + ".bcpl"), 80))
    text += compile_bcpl(config, "CBLIB", "LIB", read(LIB, 80))
    text += compile_bcpl(config, "CCLIB", "CLIB", read(LIB, 80), compblib=True)
    text += assembly("ASEMPTY", "TEMPTY", table(()))
    text += assembly("ASMULTI", "TMULTI", table(("NCCOTHER",)))
    for name, entry, objs in (
        ("EMPTY", "NCCEMPTY", ["EMPTY", "TEMPTY", "LIB"]),
        ("FIRST", "NCCFIRST", ["FIRST", "OTHER", "TMULTI", "LIB"]),
        ("REVERSE", "NCCFIRST", ["OTHER", "FIRST", "TMULTI", "LIB"]),
        ("LEVEL", "NCCLEVEL", ["LEVEL", "TEMPTY", "LIB"]),
        ("BLIB", "NCCLIB", ["BAPP", "TEMPTY", "LIB"]),
        ("COMPLIB", "NCCLIB", ["CAPP", "TEMPTY", "CLIB"]),
    ):
        text += link(config, name, entry, objs + shared)
    result = {"NCC1POS": text + "//\n"}
    expected = {"NCC1POS": {"runs": {
        "REMPTY": [0, "NCC1 EMPTY TABLE PASS"],
        "RFIRST": [0, ["NCC1 CROSS SECTION PASS", "73"]],
        "RREVERSE": [0, ["NCC1 CROSS SECTION PASS", "73"]],
        "RLEVEL": [0, "NCC1 LEVEL LONGJUMP PASS"],
        "RBLIB": [0, "NCC1 BLIB BINDINGS PASS"],
        "RCOMPLIB": [0, "NCC1 COMPBLIB BINDINGS PASS"]}}}
    for arm, name in (("duplicate", "NCC1DUP"), ("owner", "NCC1OWN"),
                      ("offset", "NCC1OFF"), ("alignment", "NCC1ALN"),
                      ("sentinel", "NCC1SEN"), ("zero", "NCC1ZERO"),
                      ("core", "NCC1CORE"), ("missing", "NCC1MISS")):
        text = start(config, name) + common()
        text += compile_bcpl(config, "CFIRST", "FIRST", read(FIX / "primary.bcpl", 80))
        text += compile_bcpl(config, "COTHER", "OTHER", read(FIX / "secondary.bcpl", 80))
        text += compile_bcpl(config, "CBLIB", "LIB", read(LIB, 80))
        objs = ["FIRST", "OTHER", "TABLE", "LIB"] + shared
        if arm == "duplicate":
            addresses = ("NCCOTHER", "NCCOTHER")
        elif arm == "missing":
            addresses = ("NCCMISS",)
        else:
            addresses = ("NCCOTHER", "BADSEC")
            text += assembly("ASBAD", "BADOBJ", malformed(arm))
            objs.insert(2, "BADOBJ")
        text += assembly("ASTABLE", "TABLE", table(addresses))
        text += link(config, "BAD", "NCCFIRST", objs, run=arm != "missing")
        result[name] = text + "//\n"
        expected[name] = ({"link": {"LBAD": {"rc": [4, 8], "unresolved": "NCCMISS"}}, "runs": {}}
                          if arm == "missing" else
                          {"runs": {"RBAD": [16, None]}})
    for name, deck in result.items():
        steps = re.findall(r"^//(\w+) +EXEC ", deck, re.M)
        expected[name]["prerequisites_rc0"] = [step for step in steps
            if step not in expected[name]["runs"] and step not in expected[name].get("link", {})]
        if name != "NCC1POS":
            expected[name]["forbidden_output"] = ["NCC1 CROSS SECTION PASS"]
    return result, expected


def check(config):
    # Candidate reservations must equal actual unconditional assignments;
    # G76 is deliberately conditional (BLIB supplies WRITEF).
    main = read(ASM / "bcplmain.asm")
    slots = {int(n) for n in re.findall(r"OI +([0-9]+)\(8\),X'04'", main)}
    sec = read(ASM / "bcplsect.asm")
    reservations = {int(n) for n in re.findall(r"H'([0-9]+)'",
                    sec.split("SCRES    DC", 1)[1].split("SCREND", 1)[0])}
    if slots - {76} != reservations:
        raise ValueError(f"reserved/actual core slots differ: {slots ^ reservations}")
    if "OI    150(8),X'04'" in main:
        raise ValueError("legacy DEBUGINT alias in candidate")
    read(ROOT / "native-cambridge-compiler/jcl/bcplstb.asm")
    ds, expect = decks(config)
    for name, text in ds.items():
        if not text.isascii() or any(len(row) > (71 if row.startswith("//") else 80)
                                    for row in text.splitlines()):
            raise ValueError(f"bad JCL record width in {name}")
        steps = re.findall(r"^//(\w+) +EXEC ", text, re.M)
        if len(steps) != len(set(steps)):
            raise ValueError(f"duplicate step in {name}")
        if re.search(r"INCLUDE OBJ\((?:BCPLIO|BCPLMAIN|BCPLAPT|BLIB)\)", text):
            raise ValueError("installed incompatible object selected")
        if text.count("PASSWORD=REDACTED") != 1:
            raise ValueError("expected redacted job card")
        if any("DISP=SHR" not in row for row in text.splitlines()
               if row.startswith("//") and "DSN=" in row and "&&" not in row
               and "SYS1.MACLIB" not in row):
            raise ValueError(f"non-private dataset selection in {name}")
        if any(step not in steps for step in expect[name]["runs"]):
            raise ValueError(f"missing expected run in {name}")
    return ds, expect


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, help="write review-only redacted JCL")
    args = ap.parse_args()
    ds, expect = check(CORE["load_config"]())
    print(f"NCC.1 startup source/JCL check PASS: {len(ds)} job decks (host only)")
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for name, text in ds.items():
            (args.out / (name + ".jcl")).write_text(text, encoding="ascii")
        evidence = {"expected": expect, "sha256": {
            name: hashlib.sha256(text.encode("ascii")).hexdigest()
            for name, text in ds.items()}}
        (args.out / "expectations.json").write_text(json.dumps(evidence, indent=2) + "\n")
        print(f"Review-only JCL (password redacted): {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
