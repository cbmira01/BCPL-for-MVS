"""Execution units for the NCC.3 additions to the registry."""
import re
import runpy

from registry import ROOT, require

SECTIONS = "native-section-contract"
DIAGNOSTICS = "core-runtime-diagnostics"
SELFCOMP = "native-self-compilation"
BUILD = "native-build-cycle"
BUILD_JOBS = ("NCCRT", "NCCAPP", "NCCREB", "NCCMOD")
BSL = "bsl-strings-conversion"
BSL_JOBS = ("BSL1A", "BSL1B")
BSL2 = "bsl-math-arrays"
BSL2_JOBS = ("BSL2A", "BSL2B")
BSL3 = "bsl-sorting-collections"
BSL3_JOBS = ("BSL3A", "BSL3B")
BSL4 = "bsl-integration"
BSL4_JOBS = ("BSL4A", "BSL4B", "BSL4C", "BSL4D", "BSL4E")
NCO = "native-coroutines"
NCO_JOBS = ("NCOA", "NCOB", "NCOC", "NCOD", "NCOE", "NCOF")
FRAMES = tuple(f"nk-rb-{group}{i}" for group, count in zip("whbf", (2, 4, 6, 6))
               for i in range(1, count+1))
SIZES = tuple("NC3S" + str(n) for n in (4018, 4094, 4095, 4096, 4202))
DEPS = ("ns-names", "ns-repeat", "ns-distinct")
STATIC = ("ns-multi", "ns-bridge", "ns-decl", "ns-missing")
IDS = {SECTIONS: (*SIZES, *DEPS, *STATIC, "NC3NAME"),
       DIAGNOSTICS: ("NC3DEBUG", "NC3FULL", "NC1BOUND", "NC3STATD"),
       SELFCOMP: ("nc4-fixed-point", "nc4-applications"),
       BUILD: ("nc5-library", "nc5-applications", "nc5-rebuild", "nc5-source-change"),
       BSL: ("bsl-direct", "bsl-text"),
       BSL2: ("bsl2-direct", "bsl2-text"),
       BSL3: ("bsl3-direct", "bsl3-text"),
       BSL4: ("bsl4-direct", "bsl4-text", "bsl4-select-a", "bsl4-select-b", "bsl4-duplicate"),
       NCO: ("nco-lifecycle", "nco-contract", "nco-qsam", "nco-duplicate", "nco-inspect", "nco-qsam-coroutines")}
GROUPS = {"NC3FRAMES": FRAMES, "NC3DEPS": DEPS, "NC3STAT": STATIC, "NC4FIX": IDS[SELFCOMP],
          **{job: (key,) for job, key in zip(BUILD_JOBS, IDS[BUILD])},
          **{job: (key,) for job, key in zip(BSL_JOBS, IDS[BSL])},
          **{job: (key,) for job, key in zip(BSL2_JOBS, IDS[BSL2])},
          **{job: (key,) for job, key in zip(BSL3_JOBS, IDS[BSL3])},
          **{job: (key,) for job, key in zip(BSL4_JOBS, IDS[BSL4])},
          **{job: (key,) for job, key in zip(NCO_JOBS, IDS[NCO])}}
REQUIRES = "compiler-sources rstcomp icint20g boot-obj"
# Suite 021 runs on the installed native compiler only: no ICINT20G or RSTCOMP prerequisite.
BUILD_REQUIRES = "cbrcomp camb-populated boot-obj"


def unit(key):
    return next((job for job, group in GROUPS.items() if key in group), key)


def expected_jobs(ids):
    names = []
    for key in ids:
        name = unit(key)
        if key.startswith("nk-") and key not in FRAMES:
            name = "CBR7NAT"
        if name == "NC3FRAMES":
            names.extend(("NC3FRMD", "NC3FRMT"))
        else:
            names.append(name)
    return list(dict.fromkeys(names))


def check_evidence(folder, ids, jobs):
    require(isinstance(jobs, dict) and list(jobs) == expected_jobs(ids),
            "NCC.3 job membership or order")
    for name, number in jobs.items():
        require(re.fullmatch(r"[0-9]+", str(number)), f"{name}: invalid job number")
        if name == "CBR7NAT":
            summary = folder / "CBR7NAT.summary"
        else:
            summary = folder / name / "jes.summary"
            require((summary.parent/"job.txt").read_text().strip() == str(number),
                    f"{name}: job receipt differs")
        require(re.search(rf"(?m)^JOB +{number} +{name}\s*$", summary.read_text(errors="replace")),
                f"{name}: summary identity differs")


def load(script):
    return runpy.run_path(str(ROOT / "tools/checks" / script))


def verdict(check, *args):
    try:
        check(*args)
        return "PASS", ""
    except (ValueError, RuntimeError, IndexError, KeyError) as error:
        return "FAIL", str(error)[:500]


def _ncc5(J, name, receipt, report, plan):
    try:
        J["judge"](name, receipt, report, plan["body"])
    except J["Fail"] as error:
        return "FAIL", str(error)[:500]
    return "PASS", ""


def frame_case(b, row, report, codes):
    errors = b["analyze"](report, codes, cases=[row])
    if row[5] == "huge":
        tag = row[6]
        values = [frame for label, _, _, frame in b["BEGIN"].findall(report) if label == tag]
        require(values == [tag.split(".")[-1]], f"{tag}: wrong huge word {values}")
    require(not errors, ", ".join(errors))


def section_case(key, lib, deps, job, report, receipt, folder, codes):
    static, obj = lib["STATIC"], lib["OBJECT"]
    date = static["receipt_date"](receipt)

    def capture(arm):
        return static["capture"](report, arm, folder)

    if key == "ns-names":
        require(re.search(r"(?m)^ *CBR5EDGE +CSECT *$", report), "missing CSECT")
        cards = capture("M")
        require(sum(card[1:4].decode("cp037") == "ESD" for card in cards) == 2, "ESD count")
        obj["check_object"](cards, direct=True, jes_date=date, section_name="CBR5EDGE",
                            needs=deps["NEEDS"])
    elif key == "ns-repeat":
        names = re.findall(r"(?m)^ +EXTRN +(CBR5RPT\S*) *$", report)
        require(tuple(names) == deps["NEEDS"] and codes["ASDEPS"] == "0008" and
                re.search(r"\bIFO196 +CBR5RPT1 HAS BEEN PREVIOUSLY DEFINED\b", report),
                "ordered EXTRNs or IFO196 RC8 missing")
    elif key == "ns-distinct":
        require(codes["ASUNIQ"] == "0000", "distinct assembly failed")
    elif key == "ns-multi":
        obj["check_sections"](capture("M"), date, static["SECTIONS"])
    elif key == "ns-bridge":
        static["inspect_bridge"](capture("B"))
        static["inspect_entries"](job, report)
        require([l.strip() for l in report.splitlines() if l.strip() in ("A0", "B1")]
                == ["A0", "B1"], "wrong bridge output order")
    elif key in ("ns-decl", "ns-missing"):
        decl = key == "ns-decl"
        symbol = "CBR5GAP" if decl else "CBR5TWO"
        obj["check_sections"](capture("U" if decl else "S"), date,
                              [("CBR5APP", symbol if decl else "", "0")])
        if not decl:
            static["inspect_bridge"](capture("B"))
        require(codes["LINKDECL" if decl else "LINKMISS"] == "0004" and
                (static["unresolved"](report, symbol) or "").startswith("IEW0461"),
                f"missing IEW0461 RC4 for {symbol}")
    else:
        raise ValueError(key)


def decks(config, out, ids):
    n = load("prepare-ncc1-startup.py")
    lib = load("run-cbr5-limits")
    for name in dict.fromkeys(unit(k) for k in ids):
        if name == "NC3FRAMES":
            frames, b = load("run-ncc3-frames"), load("run-cbr7-round-b")
            require(tuple("nk-rb-" + row[0].lower() for row in b["build_cases"]()) == FRAMES,
                    "Round B inventory changed")
            for arm in frames["JOBS"]:
                yield arm, frames["render"](n, b, config, arm), frames["plan"](b, arm), 36
        elif name in SIZES:
            size = load("run-ncc3-size")
            words = int(name[4:])
            yield name, size["render"](lib, config, out, words), dict(size["plan"](words)), 8
        elif name == "NC3DEPS":
            deps = load("run-ncc3-deps")
            yield name, deps["render"](lib, config, out), dict.fromkeys(deps["STEPS"]), 8
        elif name in ("NC3STAT", "NC3NAME"):
            static = load("run-ncc3-static")
            yield (name, static["render"](n, lib["STATIC"], config, name),
                   dict.fromkeys(static["STEPS"][name]), 4 if name == "NC3STAT" else 0)
        elif name in BUILD_JOBS:
            body = load("prepare-ncc5.py")["build_jobs"]()[name]
            card = "\n".join(n["CORE"]["authenticated_job_card"](config, name, "NCC5 SUITE", True)) + "\n"
            steps = re.findall(r"(?m)^//(\w+)\s+EXEC\b", body)
            yield name, card + body, {"steps": steps, "body": body}, 4 if name == "NCCRT" else 0
        elif name in BSL_JOBS:
            build = load("run-bsl1-build")
            body, expect = build["body"](name, name == "BSL1A")
            card = "\n".join(n["CORE"]["authenticated_job_card"](config, name, "BSL1 SUITE", True)) + "\n"
            steps = re.findall(r"(?m)^//(\w+)\s+EXEC\b", body)
            yield name, card + body, {"steps": steps, "oracle": [0, expect]}, 0
        elif name in BSL2_JOBS:
            build = load("run-bsl2-build")
            body, expect = build["body"](name, name == "BSL2A")
            card = "\n".join(n["CORE"]["authenticated_job_card"](config, name, "BSL2 SUITE", True)) + "\n"
            steps = re.findall(r"(?m)^//(\w+)\s+EXEC\b", body)
            yield name, card + body, {"steps": steps, "oracle": [0, expect]}, 0
        elif name in BSL3_JOBS:
            build = load("run-bsl3-build")
            body, expect = build["body"](name, name == "BSL3A")
            card = "\n".join(n["CORE"]["authenticated_job_card"](config, name, "BSL3 SUITE", True)) + "\n"
            steps = re.findall(r"(?m)^//(\w+)\s+EXEC\b", body)
            yield name, card + body, {"steps": steps, "oracle": [0, expect]}, 0
        elif name in BSL4_JOBS:
            build = load("run-bsl4-build")
            body, expect = build["body"](name)
            card = "\n".join(n["CORE"]["authenticated_job_card"](config, name, "BSL4 SUITE", True)) + "\n"
            steps = re.findall(r"(?m)^//(\w+)\s+EXEC\b", body)
            yield name, card + body, {"steps": steps, "oracle": [0, expect]}, 16 if name == "BSL4E" else 0
        elif name in NCO_JOBS:
            build = load("run-nco-build")
            body, expect = build["body"](name)
            card = "\n".join(n["CORE"]["authenticated_job_card"](config, name, "NC2 SUITE", True)) + "\n"
            steps = re.findall(r"(?m)^//(\w+)\s+EXEC\b", body)
            yield name, card + body, {"steps": steps, "oracle": [0, expect]}, {"NCOD": 16, "NCOF": 8}.get(name, 0)
        elif name == "NC4FIX":
            fix, apps = load("run-ncc4-fixtures"), load("run-ncc2-apps")
            deck, spec = fix["tasks"](config, apps["candidate"](apps["IMAGE"]))["NC4FIX"]
            yield name, deck, spec, spec["oracle"][0]
        else:
            debug = load("run-ncc3-debugint")
            if name == "NC3STATD":
                tasks = load("run-ncc3-status")["prepare"](config)
            elif name == "NC1BOUND":
                tasks = debug["BOUND"]["prepare"](config)
            else:
                tasks = debug["prepare"](config, only=name)
            deck, spec = tasks[name]
            yield name, deck, spec, 0


def judge(name, plan, report, receipt, folder):
    job = (folder/"job.txt").read_text().strip()
    require(re.search(rf"(?m)^JOB +{job} +{name}\s*$", receipt) and
            "JOB RESULT: SUCCESS" in receipt, "bad JES identity or completion")
    rows = re.findall(r"^\s*(\w+) +\S+ +RC=(\d{4})$", receipt, re.M)
    require([k for k, rc in rows] == plan["steps"], "missing, extra or reordered steps")
    codes = dict(rows)
    if name in IDS[DIAGNOSTICS]:
        load("run-ncc3-debugint")["judge"](name, plan, report, receipt, folder)
    elif name in SIZES:
        load("run-ncc3-size")["verify"](int(name[4:]), job, report, receipt)
    elif name in ("NC3FRMD", "NC3FRMT"):
        b = load("run-cbr7-round-b")
        require(all(rc == "0000" for step, rc in rows if not step.startswith("R")),
                "frame setup failure")
        return {key: verdict(frame_case, b, row, report, codes)
                for key, row in zip(FRAMES, b["build_cases"]())}
    elif name in ("NC3DEPS", "NC3STAT"):
        lib = load("run-cbr5-limits")
        deps = load("run-ncc3-deps")
        require(all(rc == "0000" for step, rc in rows
                    if step not in ("ASDEPS", "ASUNIQ", "LINKDECL", "LINKMISS")),
                "section setup failure")
        return {key: verdict(section_case, key, lib, deps, job, report, receipt, folder, codes)
                for key in GROUPS[name]}
    elif name == "NC4FIX":
        fix = load("run-ncc4-fixtures")

        def fixed_point():
            fix["G"]["judge"](name, plan, report, receipt, folder)

        def applications():
            parts = fix["E"]["A"]["segments"](report)
            for app in plan["apps"]:
                require(len(re.findall(rf"(?m)^ *{re.escape(app['marker'])} *$", parts[app["label"]])) == 1,
                        f"{app['label']}: expected output {app['marker']!r} not found exactly once")

        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            return {IDS[SELFCOMP][0]: verdict(fixed_point), IDS[SELFCOMP][1]: verdict(applications)}
    elif name in BUILD_JOBS:
        # The same mechanical judge the owner-bench script used: step RCs, library section, fixture outputs,
        # eleven record comparisons and the predicted probe text.
        J = load("judge-ncc5")
        return {GROUPS[name][0]: _ncc5(J, name, receipt, report, plan)}
    elif name in BSL_JOBS:
        build = load("run-bsl1-build")
        return {GROUPS[name][0]: verdict(build["check"], name, plan, report, receipt, folder)}
    elif name in BSL2_JOBS:
        build = load("run-bsl2-build")
        return {GROUPS[name][0]: verdict(build["check"], name, plan, report, receipt, folder)}
    elif name in BSL3_JOBS:
        build = load("run-bsl3-build")
        return {GROUPS[name][0]: verdict(build["check"], name, plan, report, receipt, folder)}
    elif name in BSL4_JOBS:
        build = load("run-bsl4-build")
        return {GROUPS[name][0]: verdict(build["check"], name, plan, report, receipt, folder)}
    elif name in NCO_JOBS:
        build = load("run-nco-build")
        return {GROUPS[name][0]: verdict(build["check"], name, plan, report, receipt, folder)}
    elif name == "NC3NAME":
        static = load("run-cbr5-static")
        load("run-ncc3-static")["validate"](job, name, report, receipt, static["unresolved"])
        static["inspect_names"](job, report, receipt, folder, expected_steps=plan["steps"])
    else:
        raise ValueError(name)
    return {name: ("PASS", "")}


def run(out, prepare_only, ids, jobs, check_jcl):
    """Use the same cursor and job-number checks as NCC.1. Keep review decks redacted."""
    b = load("run-ncc1-startup-build")
    config = b["NCC"]["CORE"]["load_config"]()
    tasks = []
    for name, deck, spec, limit in decks(config, out, ids):
        deck = re.sub(r"(?m)^(// +USER=[^,\n]+,PASSWORD=)[^,\n]+,", r"\g<1>REDACTED,", deck)
        require(deck.count("PASSWORD=REDACTED") == 1, f"{name}: invalid JOB card")
        plan = spec if "steps" in spec else {"steps": list(spec)}
        check_jcl(deck, plan["steps"])
        tasks.append((name, deck, plan, limit))
        if prepare_only:
            (out / (name+".jcl")).write_text(deck, "ascii")
    require([task[0] for task in tasks] == expected_jobs(ids), "missing or reordered NCC.3 job")
    if prepare_only:
        return {}
    results = {}
    for name, deck, plan, limit in tasks:
        folder = out / name
        observed = {}

        def collect_results(*args):
            observed.update(judge(*args))

        try:
            b["collect"](name, deck, plan, config, folder, judge=collect_results, limit=limit)
            required = FRAMES if name in ("NC3FRMD", "NC3FRMT") else GROUPS.get(name, (name,))
            required = tuple(required)
            require(tuple(observed) == required, f"{name}: incomplete job verdicts")
        except Exception as error:
            print(f"FAIL {name} {error}", flush=True)
            if (folder/"job.txt").exists():
                jobs.append((name, (folder/"job.txt").read_text().strip()))
            for key in ids:
                if key not in results or key in FRAMES:
                    results[key] = ("FAIL", f"{name} incomplete campaign: {error}"[:500])
            break
        jobs.append((name, (folder/"job.txt").read_text().strip()))
        for key, result in observed.items():
            if key not in results or result[0] == "FAIL":
                results[key] = result
    return results
