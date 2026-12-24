#!/usr/bin/env python3
"""NCC.5 host-side preparation: section members and static MVS job bodies.

Generates (and with --check verifies) the committed inputs of the MVS-only cycle:

  native-cambridge-compiler/members/   section sources, one file per CAMB_LIBRARY member
  native-cambridge-compiler/jcl/       job bodies NCCRT, NCCAPP, NCCREB, NCCMOD

The job bodies carry no job card (dspal submit supplies it) and run on MVS with no host
tool. This script only prepares and lints them. It never submits anything.

  prepare-ncc5.py            print the plan and lint the committed files
  prepare-ncc5.py --write    regenerate the committed files
  prepare-ncc5.py --check    fail if a committed file differs from regeneration
"""
from pathlib import Path
import re
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NCC = ROOT / "native-cambridge-compiler"
MEMBERS, JCL = NCC / "members", NCC / "jcl"
HLQ = "HERC02.BCPL.CAMBRIDG"
LIBRARY, ASM, OBJ, LOAD = (f"{HLQ}.{n}" for n in ("LIBRARY", "ASM", "OBJ", "LOAD"))
BOOT_OBJ = "HERC02.BCPL.BOOT.OBJ"
MAX_STEPS = 255
FORBIDDEN = ("ICINT19", "ICINT20", "ICINT20G", "RSTCOMP", "CAMB_INTCODE", "INTCODE")
# Section members (compiler order) and the application fixtures with their output markers.
UNITS = ("BCPL", "SYN", "LEX", "TRNA", "TRNB", "CGA", "CGB", "CGC", "CGD", "CGE")
KEYS = dict(BCPL="BC", SYN="SY", LEX="LX", TRNA="TA", TRNB="TB", CGA="CA",
            CGB="CB", CGC="CC", CGD="CD", CGE="CE", BLIB="BL")
# Runtime assembler members: (member, ASM source in the repository). The members are written
# to CAMB_ASM and assembled on MVS into the CAMB_OBJ member of the same name.
RUNTIME = (("NCCAPT", "core-runtime/asm/bcplapt.asm"), ("NCCIO", "core-runtime/asm/bcplio.asm"),
           ("NCCMAIN", "core-runtime/asm/bcplmain.asm"), ("NCCSEC", "core-runtime/asm/bcplsect.asm"),
           ("NCCLEV", "core-runtime/asm/bcpllevel.asm"),
           ("NCCTABLE", "native-cambridge-compiler/jcl/bcplstb.asm"),
           ("NCCTEMPT", "core-runtime/asm/bcplstb-empty.asm"))
SHARED = ("NCCAPT", "NCCIO", "NCCMAIN", "NCCSEC", "NCCLEV")       # linked into everything
BOOT_RUNTIME = ("BCPLMEM", "BCPLBYTE", "BCPLRGS", "BCPLREG")      # installed, not rebuilt here
HEADERS = (("LIBHDR", "core-runtime/headers/libhdr"), ("SYNHDR", "native-cambridge-compiler/headers/synhdr"),
           ("TRNHDR", "native-cambridge-compiler/headers/trnhdr"), ("CGHDR", "native-cambridge-compiler/headers/cghdr"))
FIXTURES = (("NCCEMPTY", "native-cambridge-compiler/tests/ncc1/empty.bcpl", "NCC1 EMPTY TABLE PASS"),
            ("NC2WORDS", "native-cambridge-compiler/tests/ncc2/words.bcpl", "NC2 WORDS AB3ZD"),
            ("NC2FLOAT", "native-cambridge-compiler/tests/ncc2/float.bcpl", "NC2 FLOAT PASS"))
# D5: the controlled modification. One diagnostic string in a copy of the BCPL section.
MARK_FROM = 'WRITES("COMPILATION SUCCESSFUL*N")'
MARK_TO = 'WRITES("COMPILATION SUCCESSFUL NCC5MOD*N")'
MARK_OUTPUT = "COMPILATION SUCCESSFUL NCC5MOD"
JOBS = ("NCCRT", "NCCAPP", "NCCREB", "NCCMOD")


def rd(path):
    data = (ROOT / path).read_bytes().decode("ascii")
    bad = [i for i, row in enumerate(data.split("\n"), 1) if len(row) > 80]
    if bad:
        raise ValueError(f"{path}: records over 80 columns at {bad[:3]}")
    return data


def member_texts():
    """Member name -> text for the committed section members."""
    C = runpy.run_path(str(HERE / "check-ncc1-compiler"))
    sources = C["inputs"]()
    if list(sources) != [*UNITS, "BLIB"]:
        raise ValueError("compiler source inventory drift")
    texts = dict(sources)
    bcpl = texts["BCPL"]
    if bcpl.count(MARK_FROM) != 1:
        raise ValueError("D5 marker site not found exactly once")
    texts["BCPLMOD"] = bcpl.replace(MARK_FROM, MARK_TO)
    return {name: text if text.endswith("\n") else text + "\n" for name, text in texts.items()}


# ---- job body building blocks -------------------------------------------------------------

def card(step, program, *params):
    head = f"//{step:<8} EXEC PGM={program}"
    return head + ("," + ",\n//             ".join(params) if params else "") + "\n"


def stage_headers():
    out = ""
    for i, (name, _) in enumerate(HEADERS):
        out += card(f"HDR{i}", "IEBGENER", "COND=(0,NE)") + "//SYSPRINT DD SYSOUT=*\n//SYSIN    DD DUMMY\n"
        out += f"//SYSUT1   DD DSN={LIBRARY}({name}),DISP=SHR\n"
        if i == 0:
            out += ("//SYSUT2   DD DSN=&&HDR,UNIT=SYSDA,SPACE=(TRK,(2,1)),\n"
                    "//             DCB=(DSORG=PS,RECFM=FB,LRECL=80,BLKSIZE=800),\n"
                    "//             DISP=(NEW,PASS)\n")
        else:
            out += f"//SYSUT2   DD DSN=&&HDRLIB({name}),\n"
            out += ("//             DISP=(NEW,PASS),UNIT=SYSDA,SPACE=(TRK,(5,5,5)),\n"
                    "//             DCB=(DSORG=PO,RECFM=FB,LRECL=80,BLKSIZE=80)\n" if i == 1
                    else "//             DISP=(OLD,PASS)\n")
    return out


def member_dd(member, dd="SYSIN"):
    return f"//{dd:<8} DD DSN={LIBRARY}({member}),DISP=SHR\n"


def sysgo(dsn, *, permanent=False):
    if permanent:
        return f"//SYSGO    DD DSN={dsn},DISP=SHR\n"
    return (f"//SYSGO    DD DSN={dsn},UNIT=SYSDA,SPACE=(TRK,(40,20)),\n"
            "//             DCB=(DSORG=PS,RECFM=FB,LRECL=80,BLKSIZE=800),\n"
            "//             DISP=(NEW,PASS)\n")


def native(step, source_dd, *, obj, direct, trailer=False, application=False, unit=None,
           program=None):
    """One native compile. Direct writes SYSGO to obj, text writes CODE and IFOX00 assembles it.
    program None runs the installed CBRCOMP from CAMB_LOAD, else a *.step.SYSLMOD reference."""
    if application:
        parm = "/" if direct else "/LN/"
    else:
        parm = ("/C/" if direct else "/CLN/")
        if unit not in ("BCPL", "SYN", "LEX"):
            parm = "$128S$" + parm        # larger workspace for every unit but the front three
    exe = program or "CBRCOMP"
    text = card(step, exe, "REGION=1024K", "TIME=(,10)", f"PARM='{parm}'", "COND=(0,NE)")
    if program is None:
        text += f"//STEPLIB  DD DSN={LOAD},DISP=SHR\n"
    text += "//SYSPRINT DD SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)\n//SYSUDUMP DD SYSOUT=*\n"
    text += source_dd
    text += "//LIBHDR   DD DSN=&&HDR,DISP=(OLD,PASS)\n"
    if trailer:
        # The ABORT declaration joins the LIBHDR concatenation, as every NCC.4 BLIB compile did. Appended
        # to SYSIN instead (the first NCC.5 layout) it follows the section and changes what BLIB exports.
        text += "//         DD DATA,DLM=Z9\nGLOBAL $( ABORT:112 $)\nZ9\n"
    if not application:
        text += ("//HEADERS  DD DSN=&&HDRLIB,DISP=(OLD,PASS),\n"
                 "//             DCB=(DSORG=PO,RECFM=FB,LRECL=80,BLKSIZE=80)\n")
    if direct:
        return text + sysgo(obj, permanent=not obj.startswith("&&"))
    code = "&&C" + step
    text += (f"//CODE     DD DSN={code},UNIT=SYSDA,SPACE=(TRK,(80,40)),\n"
             "//             DCB=(DSORG=PS,RECFM=FB,LRECL=80,BLKSIZE=800),\n"
             "//             DISP=(NEW,PASS)\n")
    text += card("H" + step[1:], "IFOX00", "REGION=4000K", "PARM='OBJECT,NODECK,NOLIST,NOXREF'",
                 f"COND=(0,NE,{step})")
    text += ("//SYSLIB   DD DSN=SYS1.MACLIB,DISP=SHR\n"
             "//SYSUT1   DD UNIT=SYSDA,SPACE=(1700,(2000,500))\n"
             "//SYSUT2   DD UNIT=SYSDA,SPACE=(1700,(1000,200))\n"
             "//SYSUT3   DD UNIT=SYSDA,SPACE=(1700,(1000,200))\n"
             "//SYSPRINT DD SYSOUT=*\n//SYSPUNCH DD DUMMY\n"
             f"//SYSGO    DD DSN={obj},UNIT=SYSDA,SPACE=(80,(8000,2000)),\n"
             "//             DISP=(NEW,PASS)\n"
             f"//SYSIN    DD DSN={code},DISP=(OLD,PASS)\n")
    return text


def link(step, objects, entry, module, runtime_objs, *, space="(1024,(300,80,1))"):
    """IEWL. objects are temporary names, runtime_objs are CAMB_OBJ members, BOOT_OBJ supplies four."""
    text = card(step, "IEWL", "REGION=1024K", "COND=(0,NE)", "PARM='NCAL,LIST,XREF,MAP'")
    text += f"//OBJ      DD DSN={OBJ},DISP=SHR\n//BOOT     DD DSN={BOOT_OBJ},DISP=SHR\n"
    for i, obj in enumerate(objects):
        text += f"//{'SYSLIN' if not i else '':<8} DD DSN={obj},DISP=(OLD,PASS)\n"
    text += "//         DD *\n"
    text += "".join(f" INCLUDE OBJ({m})\n" for m in runtime_objs)
    text += "".join(f" INCLUDE BOOT({m})\n" for m in BOOT_RUNTIME)
    text += f" ENTRY {entry}\n NAME {module}(R)\n/*\n"
    text += f"//SYSLMOD  DD DSN=&&L{step}({module}),UNIT=SYSDA,\n//             SPACE={space},DISP=(NEW,PASS)\n"
    text += "//SYSUT1   DD UNIT=SYSDA,SPACE=(1024,(300,80))\n//SYSPRINT DD SYSOUT=*\n"
    return text


def run(step, load_step):
    text = card(step, f"*.{load_step}.SYSLMOD", "REGION=512K", "TIME=(,1)", "COND=(0,NE)")
    return text + "//SYSPRINT DD SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)\n//SYSUDUMP DD SYSOUT=*\n"


def banner(name, lines):
    return "".join(f"//* {row}\n" for row in [f"{name} - NCC.5 MVS-ONLY JOB BODY - DSPAL SUBMIT CAMB_JCL {name}", *lines])


def marker(label, cond="(0,NE)"):
    """A step whose SYSOUT is one @@STEP label@@ line, so a report can be cut into segments.
    cond (4,LT) lets a marker follow a step that is expected to end RC 4 (LIBCHK)."""
    return (f"//MK{label:<6} EXEC PGM=IEBGENER,COND={cond}\n//SYSPRINT DD DUMMY\n//SYSIN    DD DUMMY\n"
            f"//SYSUT1   DD DATA,DLM=Z8\n@@STEP {label}@@\nZ8\n"
            "//SYSUT2   DD SYSOUT=*,DCB=(RECFM=FB,LRECL=80,BLKSIZE=80)\n")


def compare(label, first, second):
    return (f"//{label:<8} EXEC PGM=IEBCOMPR\n//SYSPRINT DD SYSOUT=*\n"
            f"//SYSUT1   DD DSN={first},DISP=(OLD,PASS)\n//SYSUT2   DD DSN={second},DISP=(OLD,PASS)\n"
            "//SYSIN    DD *\n COMPARE TYPORG=PS\n/*\n")


# ---- jobs -----------------------------------------------------------------------------------

def job_nccrt():
    """Assemble the runtime into CAMB_OBJ and compile the application library NCCLIB."""
    text = banner("NCCRT", [
        "DSPAL SUPPLIES THE JOB CARD. NEEDS CAMB_LOAD(CBRCOMP) INSTALLED BY NCCINST.",
        "ASSEMBLES THE NCC RUNTIME FROM CAMB_ASM INTO CAMB_OBJ AND COMPILES BLIB",
        "WITH CBRCOMP INTO CAMB_OBJ(NCCLIB). NO BOOTSTRAP COMPILER, NO HOST TOOL.",
        "CAMB_OBJ MEMBERS ARE REPLACED IN PLACE. BOOT_OBJ IS READ ONLY."])
    for member, _ in RUNTIME:
        text += card("A" + member[3:], "IFOX00", "REGION=4000K", "PARM='OBJECT,NODECK,NOLIST,NOXREF'",
                     "COND=(0,NE)")
        text += ("//SYSLIB   DD DSN=SYS1.MACLIB,DISP=SHR\n"
                 "//SYSUT1   DD UNIT=SYSDA,SPACE=(1700,(2000,500))\n"
                 "//SYSUT2   DD UNIT=SYSDA,SPACE=(1700,(1000,200))\n"
                 "//SYSUT3   DD UNIT=SYSDA,SPACE=(1700,(1000,200))\n"
                 "//SYSPRINT DD SYSOUT=*\n//SYSPUNCH DD DUMMY\n"
                 f"//SYSGO    DD DSN={OBJ}({member}),DISP=SHR\n"
                 f"//SYSIN    DD DSN={ASM}({member}),DISP=SHR\n")
    text += stage_headers()
    # The object goes to a temporary dataset exactly as every NCC.4 direct compile did, then IEBGENER
    # copies it into CAMB_OBJ. JOB 732 showed that CBRCOMP writing SYSGO straight into a PDS member
    # left no usable object, so the library is proven below before anything links against it.
    text += native("CLIB", member_dd("BLIB"), obj="&&LIBO", direct=True, application=True)
    text += ("//CPLIB    EXEC PGM=IEBGENER,COND=(0,NE)\n//SYSPRINT DD SYSOUT=*\n//SYSIN    DD DUMMY\n"
             "//SYSUT1   DD DSN=&&LIBO,DISP=(OLD,PASS)\n"
             f"//SYSUT2   DD DSN={OBJ}(NCCLIB),DISP=SHR\n")
    text += marker("LIBDMP")
    text += ("//LIBDMP   EXEC PGM=IEBPTPCH,COND=(0,NE)\n//SYSPRINT DD SYSOUT=*\n"
             f"//SYSUT1   DD DSN={OBJ},DISP=SHR\n//SYSUT2   DD SYSOUT=*\n//SYSIN    DD *\n"
             " PRINT TYPORG=PO,MAXNAME=1,MAXFLDS=1,STOPAFT=6\n MEMBER NAME=NCCLIB\n"
             " RECORD FIELD=(80)\n/*\n")
    # Prove the library defines section BLIB: link it alone. RC 4 is expected, because without
    # NCAL libraries its only unresolved reference is BCPLMAIN.
    text += marker("LIBCHK")
    text += (card("LIBCHK", "IEWL", "REGION=1024K", "COND=(0,NE)", "PARM='NCAL,LIST,XREF,MAP'")
             + f"//OBJ      DD DSN={OBJ},DISP=SHR\n//SYSLIN   DD *\n INCLUDE OBJ(NCCLIB)\n"
             " ENTRY BLIB\n NAME LIBCHK(R)\n/*\n"
             "//SYSLMOD  DD DSN=&&LCHK(LIBCHK),UNIT=SYSDA,\n//             SPACE=(1024,(100,20,1)),DISP=(NEW,PASS)\n"
             "//SYSUT1   DD UNIT=SYSDA,SPACE=(1024,(300,80))\n//SYSPRINT DD SYSOUT=*\n")
    text += marker("CHKEND", "(4,LT)")
    return text


def job_nccapp():
    """Compile, link and run each fixture on both paths with the installed compiler."""
    text = banner("NCCAPP", [
        "COMPILES THE THREE FIXTURES WITH THE INSTALLED CBRCOMP, DIRECT PATH (/)",
        "AND TEXT PATH (/LN/ THEN IFOX00), LINKS WITH CAMB_OBJ(NCCLIB) AND THE",
        "NCC RUNTIME, AND RUNS EACH. EXPECTED OUTPUT IS IN THE ROUND A RECORD."])
    text += stage_headers()
    for member, _, _ in FIXTURES:
        for path in "TD":
            tag = member[-2:] + path
            obj = "&&O" + tag
            text += native("C" + tag, member_dd(member), obj=obj, direct=path == "D", application=True)
            text += link("L" + tag, [obj], member, member, ("NCCTEMPT", "NCCLIB", *SHARED),
                         space="(1024,(100,20,1))")
            text += marker("R" + tag) + run("R" + tag, "L" + tag) + marker("E" + tag)
    return text


def job_rebuild(name, *, modified):
    """Installed CBRCOMP builds generation 1, which links CBRCOMPN, which builds generation 2."""
    text = banner(name, [
        "INSTALLED CBRCOMP COMPILES THE ELEVEN SECTION MEMBERS (GENERATION 1),",
        "LINKS CBRCOMPN, COMPILES THE SAME MEMBERS WITH IT (GENERATION 2) AND",
        "COMPARES THE OBJECTS RECORD BY RECORD. NO PERMANENT DATASET IS WRITTEN.",
        *( ["BCPLMOD REPLACES BCPL (D5 MARKER, COMMITTED COPY)."] if modified else [] )])
    text += stage_headers()

    def source(unit):
        return member_dd("BCPLMOD" if modified and unit == "BCPL" else unit)

    units = (*UNITS, "BLIB")
    g1, g2 = [], []
    for unit in units:
        obj = "&&G1" + KEYS[unit]
        text += native("G1" + KEYS[unit], source(unit), obj=obj, direct=True, unit=unit,
                       trailer=unit == "BLIB")
        g1.append(obj)
    text += link("LNK1", g1, "BCPL", "CBRCOMPN", ("NCCTABLE", *SHARED))
    text += "//* PROBE: THE REBUILT COMPILER COMPILES A FIXTURE AND REPORTS ITS DIAGNOSTIC\n"
    text += marker("PROBE")
    text += native("PROBE", member_dd("NCCEMPTY"), obj="&&PROBEO", direct=True, application=True,
                   program="*.LNK1.SYSLMOD")
    text += marker("PRBEND")
    for unit in units:
        obj = "&&G2" + KEYS[unit]
        text += native("G2" + KEYS[unit], source(unit), obj=obj, direct=True, unit=unit,
                       trailer=unit == "BLIB", program="*.LNK1.SYSLMOD")
        g2.append(obj)
    for unit, a, b in zip(units, g1, g2):
        text += compare("K" + KEYS[unit], a, b)
    return text


def probe(step, program, parm, *, steplib=False):
    """A diagnostic compile of NCCEMPTY. No COND: every probe runs, whatever the earlier ones did."""
    text = marker("P" + step[1:], "EVEN") + card(step, program, "REGION=1024K", "TIME=(,10)", f"PARM='{parm}'")
    if steplib:
        text += f"//STEPLIB  DD DSN={LOAD},DISP=SHR\n"
    text += "//SYSPRINT DD SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)\n//SYSUDUMP DD SYSOUT=*\n"
    text += member_dd("NCCEMPTY") + "//LIBHDR   DD DSN=&&HDR,DISP=(OLD,PASS)\n"
    return text + sysgo("&&O" + step)


def asm_temp(step, member, temp):
    """Assemble one CAMB_ASM member into a job-private temporary object (what NCCINST and NCC.4 did)."""
    return (card(step, "IFOX00", "REGION=4000K", "PARM='OBJECT,NODECK,NOLIST,NOXREF'")
            + "//SYSLIB   DD DSN=SYS1.MACLIB,DISP=SHR\n"
            "//SYSUT1   DD UNIT=SYSDA,SPACE=(1700,(2000,500))\n"
            "//SYSUT2   DD UNIT=SYSDA,SPACE=(1700,(1000,200))\n"
            "//SYSUT3   DD UNIT=SYSDA,SPACE=(1700,(1000,200))\n"
            "//SYSPRINT DD SYSOUT=*\n//SYSPUNCH DD DUMMY\n"
            f"//SYSGO    DD DSN={temp},UNIT=SYSDA,SPACE=(TRK,(10,5)),\n"
            "//             DCB=(DSORG=PS,RECFM=FB,LRECL=80,BLKSIZE=800),\n"
            "//             DISP=(NEW,PASS)\n"
            f"//SYSIN    DD DSN={ASM}({member}),DISP=SHR\n")


def job_nccdbg():
    """Diagnostic for the NCCREB PROBE failure (RC 16). The rebuilt compiler fails whether its sections
    are linked from direct or text-path objects, while the installed compiler works. Both were linked
    with runtime objects read from CAMB_OBJ members, where the installed one used job-private objects.
    This links the same generation 1 sections three ways and probes each: as NCCREB did, with only the
    section table object assembled in the job, and with the whole runtime assembled in the job."""
    text = banner("NCCDBG", ["WHY DOES THE REBUILT COMPILER END RC 16 ON NCCEMPTY (NCCREB PROBE)?",
                             "SAME SECTIONS, THREE RUNTIME PROVENANCES. EVERY PROBE RUNS REGARDLESS.",
                             "NO PERMANENT DATASET IS WRITTEN."])
    text += stage_headers()
    direct = []
    for unit in (*UNITS, "BLIB"):
        obj = "&&G1" + KEYS[unit]
        text += native("G1" + KEYS[unit], member_dd(unit), obj=obj, direct=True, unit=unit, trailer=unit == "BLIB")
        direct.append(obj)
    pairs = [("NCCTABLE", "&&TB"), ("NCCAPT", "&&AP"), ("NCCIO", "&&IO"), ("NCCMAIN", "&&MA"),
             ("NCCSEC", "&&SE"), ("NCCLEV", "&&LV")]
    for member, temp in pairs:
        text += asm_temp("T" + temp[2:], member, temp)
    text += link("LNK1", direct, "BCPL", "CBRCOMPN", ("NCCTABLE", *SHARED))
    text += link("LNK2", [*direct, "&&TB"], "BCPL", "CBRCOMPM", SHARED)
    text += link("LNK3", [*direct, *(t for _, t in pairs)], "BCPL", "CBRCOMPQ", ())
    text += probe("PA", "CBRCOMP", "/", steplib=True)
    text += probe("PB", "*.LNK1.SYSLMOD", "/")
    text += probe("PC", "*.LNK2.SYSLMOD", "/")
    text += probe("PD", "*.LNK3.SYSLMOD", "/")
    return text + "//\n"


def wrap_comments(text):
    """Keep every //* comment within 71 columns, as the promoted-suite JCL check requires."""
    out = []
    for row in text.split("\n"):
        while row.startswith("//*") and len(row) > 71:
            cut = row.rfind(" ", 4, 72)
            out.append(row[:cut])
            row = "//* " + row[cut + 1:]
        out.append(row)
    return "\n".join(out)


def build_jobs():
    jobs = {"NCCRT": job_nccrt(), "NCCAPP": job_nccapp(),
            "NCCREB": job_rebuild("NCCREB", modified=False),
            "NCCMOD": job_rebuild("NCCMOD", modified=True),
            "NCCDBG": job_nccdbg()}
    return {name: wrap_comments(text) for name, text in jobs.items()}


# ---- lint -----------------------------------------------------------------------------------

STEP = re.compile(r"^//(\w+)\s+EXEC\b", re.M)


def lint(name, text):
    """Return a list of findings for one job body. Empty means clean."""
    found = []
    rows = text.split("\n")
    if rows and rows[-1] == "":
        rows.pop()
    for number, row in enumerate(rows, 1):
        if row.startswith("//") and len(row) > 71:
            found.append(f"{name}:{number}: JCL record over 71 columns")
        if len(row) > 80:
            found.append(f"{name}:{number}: record over 80 columns")
        if not row.isascii():
            found.append(f"{name}:{number}: non-ASCII record")
    steps = STEP.findall(text)
    for step in steps:
        if not re.fullmatch(r"[A-Z@#$][A-Z0-9@#$]{0,7}", step):
            found.append(f"{name}: invalid step name {step}")
    if len(steps) != len(set(steps)):
        found.append(f"{name}: duplicate step names")
    if len(steps) > MAX_STEPS:
        found.append(f"{name}: {len(steps)} steps, limit {MAX_STEPS}")
    code = "\n".join(r for r in rows if not r.startswith("//*"))
    for word in FORBIDDEN:
        if re.search(rf"\b{word}\b", code):
            found.append(f"{name}: names bootstrap component {word}")
    if "PASSWORD" in code or "//" + name + " JOB" in code:
        found.append(f"{name}: carries a job card or credential")
    for dsn in re.findall(r"DSN=([A-Z0-9.$@#&]+(?:\([A-Z0-9]+\))?)", code):
        base = dsn.split("(")[0]
        if base.startswith("&&") or base.startswith("SYS1."):
            continue
        if base in (BOOT_OBJ, LIBRARY, ASM, LOAD):
            continue
        if base == OBJ:
            continue
        found.append(f"{name}: unexpected dataset {dsn}")
    for match in re.finditer(r"DSN=(HERC02\.[A-Z0-9.]+)(?:\([A-Z0-9]+\))?,DISP=(\w+)", code):
        if match[1] in (BOOT_OBJ, LIBRARY, ASM, LOAD) and match[2] != "SHR":
            found.append(f"{name}: {match[1]} not read with DISP=SHR")
    if name != "NCCRT" and re.search(r"(?m)^//SYS(GO|UT2) +DD DSN=HERC02", code):
        found.append(f"{name}: writes a permanent object outside NCCRT")
    if re.search(r"(?m)^//SYSLMOD +DD DSN=HERC02", code):
        found.append(f"{name}: writes a permanent load module (install is NCCINST only)")
    return found


def expected_files():
    files = {}
    for member, text in member_texts().items():
        files[MEMBERS / member.lower()] = text
    for job, text in build_jobs().items():
        files[JCL / (job.lower() + ".jcl")] = text
    return files


def main(argv):
    mode = argv[1] if len(argv) > 1 else "--plan"
    files = expected_files()
    problems = []
    for path, text in files.items():
        if path.parent == JCL:
            problems += lint(path.stem.upper(), text)
    if mode == "--write":
        for path, text in files.items():
            path.parent.mkdir(exist_ok=True)
            path.write_text(text, encoding="ascii", newline="\n")
    elif mode == "--check":
        for path, text in files.items():
            if not path.is_file() or path.read_text(encoding="ascii") != text:
                problems.append(f"{path.relative_to(ROOT)} differs from regeneration")
    elif mode != "--plan":
        raise SystemExit(__doc__)
    for path, text in files.items():
        print(f"{path.relative_to(ROOT)}: {len(text.splitlines())} records"
              + (f", {len(STEP.findall(text))} steps" if path.parent == JCL else ""))
    for problem in problems:
        print("FAIL", problem)
    print("FAIL NCC.5 preparation" if problems else "PASS NCC.5 preparation")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
