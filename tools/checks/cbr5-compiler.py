"""Build and substitute the three private ICINT20 CG370 sections for CBR.5."""

from pathlib import Path
import re
import runpy
import subprocess

ROOT = Path(__file__).resolve().parents[2]
DEMOTE = runpy.run_path(str(ROOT / "bootstrap-toolchain/bootstrap-cambridge/make-demoted.py"))
MR10 = runpy.run_path(str(ROOT / "tools/mr10/compile-and-run-core.py"))
SECTIONS = {"CGA": (6, 450), "CGB": (7, 622), "CGD": (9, 648)}
# CBR.6 adds CGE (GENDCF owns G!611) and two constant-representation fixes.
# The default profile stays the accepted CBR.5 candidate.
PROFILES = {"cbr5": SECTIONS, "cbr6": {**SECTIONS, "CGE": (10, 611)}}
# cbr6float also rebuilds LEX (READFLOAT is G!137) with the FLTOP helper.
PROFILES["cbr6float"] = {**PROFILES["cbr6"], "LEX": (3, 137)}
# cbr7 keeps the cbr6 fixes and replaces the unrepresentable checked-entry
# frame-size placeholder PUTFW(#XAAAAAAAA) with a run-time value.
PROFILES["cbr7"] = dict(PROFILES["cbr6"])
# cbr8 (CBR.8 round A) is the cbr7 candidate with one demotion removed from
# the interpreted compiler: CGA keeps the historical PACKSTRING calls (row 11).
# An attempt to also keep LEX's unsplit reserved-word tables (row 7) was
# rejected by MR10 in job 3002 ("STRING TOO LONG"), so LEX stays as built.
PROFILES["cbr8"] = dict(PROFILES["cbr7"])
# cbr8float (CBR.8 round D) is cbr8 plus the CBR.6 FLTOP READFLOAT helper in LEX,
# the approved default for the interpreted compiler: without it the interpreted
# compiler rejects every float literal (job 3045, case DR1).
PROFILES["cbr8float"] = {**PROFILES["cbr8"], "LEX": (3, 137)}
JOB = "CBR5CG"
SIGNBIT = """AND SIGNBIT() = VALOF
$( LET M = #X40000000
   RESULTIS M + M
$)

"""
SENTINEL = """AND SENTINEL() = VALOF
$( LET M = #X55555555
   RESULTIS M + M
$)

"""
MODULE_END = re.compile(r"(?m)^[ \t]*Z[ \t]*(?:\n|\Z)")


def edit(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"expected exactly one CG370/JCL anchor {old!r}")
    return source.replace(old, new, 1)


def object_character():
    values = "".join(chr(i) for i in range(32, 127)).encode("cp037")
    rows = [", ".join(str(value) for value in values[i:i + 12])
            for i in range(0, len(values), 12)]
    return (
        "AND OBJCHAR(CH) = VALOF\n"
        "$( LET T = TABLE\n        " + ",\n        ".join(rows) + "\n"
        "   RESULTIS (32<=CH<=126) -> T!(CH-32), #X6F\n"
        "$)\n\n"
    )


def candidate_sources(out, profile="cbr5"):
    historical = DEMOTE["HIST"] / "cg"
    sections = ("CGA", "CGB", "CGC", "CGD", "CGE")
    units = dict(zip(sections, DEMOTE["split_sections"](historical, sections)))
    convert = object_character()
    cga = edit(units["CGA"], "        AND N = VEC 2\n",
               "        AND N = VEC 2\n        AND DT = VEC 2\n")
    cga = edit(cga, "        FOR I = 0 TO 2 DO GENDCX(I!D)\n",
               """        FOR I=0 TO 2 DO DT!I := D!I
        FOR I=1 TO GETBYTE(D,0) DO
            PUTBYTE(DT,I,OBJCHAR(GETBYTE(D,I)))
        FOR I=0 TO 2 DO GENDCX(DT!I)
        FOR I=1 TO W!0 DO W!I := OBJCHAR(W!I)
""")
    cga = edit(cga, "\nLET SCAN() BE", "\n" + convert + "LET SCAN() BE")
    units["CGA"] = cga if profile in ("cbr8", "cbr8float") else DEMOTE["demote_cg_target_pack"](cga, "CGA")

    cgb = edit(units["CGB"], "    $(  FOR I = 1 TO N DO W!I := READN()\n",
               """    $(  FOR I=1 TO N DO
        $(  LET CH = READN()
            IF I<=8 DO W!I := HOSTNAMECHAR(CH)
        $)
""")
    if profile == "cbr8float":
        # RSTCOMP receives EBCDIC procedure names from OCODE. Only the
        # listing passes through ICINT20 ASCII WRCH. Preserve GENDCX bytes.
        cgb = edit(cgb, '    GENLAB(M, " ENTRY TO ")\n'
                   '    IF LISTING DO\n        $( FOR I = 1 TO N DO WRCH(V!I)\n',
                   '    GENLAB(M, " ENTRY TO ")\n'
                   '    IF LISTING DO\n        $( FOR I = 1 TO N DO WRCH(HOSTNAMECHAR(V!I))\n')
    helpers = convert + """AND HOSTNAMECHAR(CH) = VALOF
$( FOR I=32 TO 126 IF OBJCHAR(I)=CH RESULTIS I
   RESULTIS '?'
$)
"""

    if profile == "cbr8float":
        # CGENTRY is in the first LET group. Declare both helpers in that
        # group so CGENTRY and the later CGSTART can both reference them.
        boundary = "LET CGSTRING(N) BE"
        units["CGB"] = edit(cgb, boundary, helpers + "\n" + boundary)
    else:
        units["CGB"] = cgb.rstrip() + "\n\n" + helpers

    cgd = edit(units["CGD"], "V!18 := CSECTN1", "V!18 := OBJNAMEWORD(CSECTN1)")
    cgd = edit(cgd, "N REM 10 + '0'", "N REM 10 + #XF0")
    if profile.startswith(("cbr6", "cbr7", "cbr8")):
        # MR10 loses the literal #X80000000 (its decimal INTCODE writer cannot
        # represent the most negative word), so CGFLOAT's sign mask became
        # zero. Build the mask at run time instead.
        cgd = edit(cgd, "FDATA(#X80000000))", "FDATA(SIGNBIT()))")
    start = cgd.index("AND DECKOUT() BE")
    end = cgd.index("LET USINGF(R)", start)
    deckout = cgd[start:end].replace("'*S'", "#X40")
    for tag in ("ESD", "TXT", "RLD", "END"):
        literal = "CARDWORD(2, " + ", ".join(f"'{ch}'" for ch in tag) + ")"
        deckout = edit(deckout, literal, "#X02" + tag.encode("cp037").hex().upper())
    deckout = edit(deckout, "V!4, V!5 := CSECTN1, CSECTN2",
                   """V!4, V!5 :=
            OBJNAMEWORD(CSECTN1), OBJNAMEWORD(CSECTN2)""")
    deckout = edit(deckout, "V!J, V!(J+1) := 1!P, 2!P",
                   "V!J, V!(J+1) := OBJNAMEWORD(1!P), OBJNAMEWORD(2!P)")
    units["CGD"] = cgd[:start] + deckout + """AND OBJNAMEWORD(W) =
    CARDWORD(OBJCHAR(W>>24 & 255), OBJCHAR(W>>16 & 255),
             OBJCHAR(W>>8 & 255), OBJCHAR(W & 255))

""" + (SIGNBIT if profile.startswith(("cbr6", "cbr7", "cbr8")) else "") + convert + cgd[end:]
    if profile.startswith(("cbr6", "cbr7", "cbr8")):
        # The historical decimal writer cannot print the most negative word, so
        # list it in hexadecimal. N+N=0 holds only for 0 and that word.
        units["CGE"] = edit(units["CGE"],
            """    $(  IF LISTING DO WRITEF("*SDC*SF'%N'*N", N)
""", """    $(  IF LISTING DO
            TEST N+N=0 & N NE 0
            THEN WRITES("*SDC*SX'80000000'*N")
            OR WRITEF("*SDC*SF'%N'*N", N)
""")

    if profile in ("cbr7", "cbr8", "cbr8float"):
        # #XAAAAAAAA is 2*#X55555555 modulo 2**32; GENSTKCK2 overwrites it in
        # the binary path and the listing path emits the EQU instead.
        units["CGE"] = edit(units["CGE"], "PUTFW(#XAAAAAAAA)", "PUTFW(SENTINEL())")
        units["CGE"] = units["CGE"].rstrip() + "\n\n" + SENTINEL

    if "LEX" in PROFILES[profile]:
        units["LEX"] = DEMOTE["split_container"](DEMOTE["SOURCE"] / "syn", "SYN", "LEX")[1]
    paths = {}
    for section in PROFILES[profile]:
        path = out / f"{section.lower()}.bcpl"
        DEMOTE["write_unit"](path.name, section, units[section], out_dir=out,
                             helper_readfloat=section == "LEX" and profile in ("cbr6float", "cbr8float"))
        paths[section] = path
    return paths


def source_record_dd(name, source):
    lines = source.read_text("ascii").splitlines()
    if any(len(line) > 80 or line.startswith("Z8") for line in lines):
        raise ValueError(f"{source}: invalid private BCPL source record")
    return f"//{name:<8} DD DATA,DLM=Z8\n" + "\n".join(lines) + "\nZ8\n"


def build_jcl(core, config, paths, profile="cbr5", *, redact=False):
    dsn = {name: core.full_dsn(config, config["datasets"][name]) for name in
           ("MR10_LOAD", "MR10_SOURCE", "BOOT_SOURCE", "BOOT_INTCODE")}
    template = (ROOT / "bootstrap-toolchain/jcl/cambbld.jcl").read_text("ascii")
    head = core.authenticated_job_card(config, JOB, "CBR5 PRIVATE CG370", redact)
    steps = []
    for section, (number, _) in PROFILES[profile].items():
        prefix = f"C{number:02}"
        parts = []
        for suffix in ("CMP", "CG"):
            match = re.search(rf"(?ms)^//{prefix}{suffix} .*?^//SYSUDUMP DD  DUMMY\n",
                              template)
            if match is None:
                raise ValueError(f"missing {prefix}{suffix} in CAMBBLD")
            parts.append(match[0])
        compile_bcpl, generate = parts
        compile_bcpl = edit(compile_bcpl,
                            f"//SYSIN    DD  DSN=HERC02.BCPL.BOOT.SOURCE({section}),DISP=SHR\n",
                            source_record_dd("SYSIN", paths[section]))
        generate = edit(generate, "REGION=256K,TIME=(,30)\n",
                        f"REGION=256K,TIME=(,30),COND=(0,NE,{prefix}CMP)\n")
        generate = edit(generate,
                        f"//INTCODE  DD  DSN=HERC02.BCPL.BOOT.INTCODE({section}),DISP=SHR\n",
                        f"//INTCODE  DD  DSN=&&{section},UNIT=SYSDA,DISP=(NEW,PASS),\n"
                        "//             SPACE=(80,(1000,500)),\n"
                        "//             DCB=(RECFM=FB,LRECL=80,BLKSIZE=80)\n")
        cards = compile_bcpl + generate
        for old, logical in (("MR10KIT.LOAD", "MR10_LOAD"),
                             ("MR10KIT.SOURCE", "MR10_SOURCE"),
                             ("BOOT.SOURCE", "BOOT_SOURCE"),
                             ("BOOT.INTCODE", "BOOT_INTCODE")):
            cards = cards.replace(f"DSN=HERC02.BCPL.{old}", f"DSN={dsn[logical]}")
        save = MR10["save_step"](f"SV{section}", "intcode", number, paths[section], f"&&{section}")
        save = edit(save, "COND=(4,LT)\n",
                    f"COND=((0,NE,{prefix}CMP),(0,NE,{prefix}CG))\n")
        steps.append(cards + save)
    return "\n".join(head) + "\n" + "".join(steps) + "//\n"


def modules(intin):
    start = 0
    for end in MODULE_END.finditer(intin):
        yield intin[start:end.end()]
        start = end.end()
    if intin[start:].strip():
        raise ValueError("unterminated INTCODE module")


def exports(module):
    logical = re.sub(r"/[ \t]*\n", "", module)
    return set(map(int, re.findall(r"(?<![A-Z])G\s*(\d+)\s*L\s*\d+", logical)))


def replace_sections(baseline, replacements, profile="cbr5"):
    result = list(modules(baseline))
    for section, (_, owner) in PROFILES[profile].items():
        matches = [i for i, module in enumerate(result) if owner in exports(module)]
        if len(matches) != 1:
            raise ValueError(f"expected one baseline {section} module binding G!{owner}")
        index = matches[0]
        original = exports(result[index])
        candidate = [exports(module) for module in modules(replacements[section])
                     if exports(module)]
        if candidate != [original]:
            raise ValueError(f"{section} global exports differ: {candidate} != {sorted(original)}")
        result[index] = replacements[section]
    return "".join(result)


def build(out, baseline, core, config, cbr3, *, prepare_only, profile="cbr5"):
    sections = PROFILES[profile]
    paths = candidate_sources(out, profile)
    deck = build_jcl(core, config, paths, profile)
    if any(len(line) > (71 if line.startswith("//") else 80) for line in deck.splitlines()):
        raise ValueError("overlong CBR.5 candidate-build JCL record")
    jcl = out / f"{JOB}.jcl"
    jcl.write_text(deck, encoding="ascii")
    if prepare_only:
        print(f"Prepared {jcl}")
        return None

    job = cbr3["submit"](jcl, JOB)
    try:
        report = cbr3["ic"]["wait_for_job_report"](job, 180, 0.25)
        (out / "build.report").write_text(report)
        summary = subprocess.run(["tools/mvs/job-summary", "--verbose", "--max-rc", "0", str(job)],
                                 capture_output=True, text=True)
        receipt = summary.stdout + summary.stderr
        (out / "build.summary").write_text(receipt)
        print(receipt.rstrip())
        positions = dict(re.findall(r"^\s*(\w+) +\S+ +RC=(\d{4})$", receipt, re.M))
        expected = [step for section, (n, _) in sections.items()
                    for step in (f"C{n:02}CMP", f"C{n:02}CG", f"SV{section}")]
        codes = MR10["interpreted_execution_codes"](report)
        if (summary.returncode != 0 or positions != dict.fromkeys(expected, "0000")
                or codes != [0] * (2 * len(sections))):
            for line in report.splitlines():
                if re.search(r"ERROR|REPORT|COMPILATION FAILED|EXECUTION CYCLES", line, re.I):
                    print(line.rstrip())
            raise ValueError(f"MR10 build failed or was bypassed; ICINT19 results={codes}")
        replacements = {}
        for section, (number, _) in sections.items():
            content = MR10["extract_saved_stream"](report, "intcode", number)
            (out / f"{section.lower()}.intcode").write_text(content, encoding="ascii")
            replacements[section] = content
        result = replace_sections(baseline, replacements, profile)
        (out / "compiler.intcode").write_text(result, encoding="ascii")
    except (OSError, RuntimeError, ValueError) as error:
        raise ValueError(f"{JOB} JOB {job}: {error}") from error
    names = ", ".join(sections)
    print(f"PASS {JOB} JOB {job}: replaced {names}")
    return result
