"""Host checks shared by runtime dispatch and the independent parity audit."""
import csv
import runpy
import ncc3_registry as nc3
import ncc_equivalence as ncc

from registry import ROOT, path, require, adapter_rows, panel_text


def rows(file):
    with file.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


# Independent adapter contracts. No paths or expectations come from the coordinator.
MR10_ROOT = ROOT / "mr10-kit-compiler/tests"
RUNNERS = {
    "NCC": ncc.RUNNER,
    "MR10": ROOT / "tools/mr10/run-regression-panel",
    "MR10_SUPPORTED": ROOT / "tools/mr10/run-supported-coroutines.py",
    "MR10_PROBES": ROOT / "tools/mr10/run-dev-probes",
    "NATIVE": ROOT / "tools/tests/run-suite",
    "COROUTINE_CONTRACT": ROOT / "tools/coroutines/run-co6-contract-regressions.py",
    "ICINT20G_RUNNER": ROOT / "tools/tests/run-icint20g-regression",
    "PROMOTED_RUNNER": ROOT / "tools/tests/run-promoted-suite",
}


def adapters(reg):
    native = runpy.run_path(str(RUNNERS["NATIVE"]))
    cases = native["validate"](ROOT)
    # Non-native profile labels describe fixed contexts, never new CLI flags.
    contracts = {
        ncc.NAME: ("NCC", "native-cambridge-compiler", "native", "job-private", ncc.REQUIRES),
        "mr10": ("MR10", "mr10-kit", "mr10", "mr10-kit", "mr10-kit"),
        "mr10-coroutines-supported": ("MR10_SUPPORTED", "mr10-kit", "mr10", "mr10-kit", "mr10-kit"),
        "mr10-coroutines": ("MR10_PROBES", "mr10-kit", "mr10", "mr10-kit", "mr10-kit"),
        "mr10-probes": ("MR10_PROBES", "mr10-kit", "mr10", "mr10-kit", "mr10-kit"),
        "coroutine-contract": ("COROUTINE_CONTRACT", "coroutine-contract", "paired",
                               "paired", "mr10-kit boot-obj"),
        "icint20g": ("ICINT20G_RUNNER", "interpreter-and-compiler", "icint20g",
                     "RSTCOMP", "icint20g rstcomp"),
        "icint20-interp": ("PROMOTED_RUNNER", "promoted", "icint20", "ICINT20", "icint20 iclib"),
        "native-float": ("PROMOTED_RUNNER", "promoted", "native", "RSTCOMP", "rstcomp boot-obj"),
        "native-checking": ("PROMOTED_RUNNER", "promoted", "native", "RSTCOMP", "rstcomp boot-obj"),
        "native-compiler-build": ("PROMOTED_RUNNER", "promoted", "native",
                                  "job-private", "compiler-sources rstcomp"),
        "native-runtime-candidate": ("PROMOTED_RUNNER", "promoted", "native",
                                     "job-private", "candidate-runtime"),
    }
    for name in nc3.IDS:
        contracts[name] = ("PROMOTED_RUNNER", "native-cambridge-compiler", "native",
                           "job-private", nc3.BUILD_REQUIRES if name in (nc3.BUILD, nc3.BSL, nc3.BSL2, nc3.BSL3, nc3.BSL4, nc3.NCO) else nc3.REQUIRES)
    for name in native["SUITES"]:
        contracts[name] = ("NATIVE", "numbered-native", "native", " ".join(native["PROFILES"]), "")
    require(contracts.keys() == reg.suites.keys(), "adapter coverage")
    for name in contracts:
        runner, family, engine, profiles, requires = contracts[name]
        s = reg.suites[name]
        require(path(s["runner"]) == RUNNERS[runner] and s["family"] == family
                and s["engine"] == engine and s["profiles"] == profiles.split(),
                f"{name}: adapter, family, engine or profile")
        for identity in reg.select(name):
            t = reg.tests[identity]
            if t["unit"] in reg.units:
                require(reg.units[t["unit"]]["adapter"] == name, f"{identity}: wrong unit adapter")
            if t["legacy_id"] in nc3.FRAMES:
                require(name == "native-checking" and t["requires"] == nc3.REQUIRES.split(),
                        f"{identity}: Round B prerequisites")
            elif requires:
                require(t["requires"] == requires.split(), f"{identity}: prerequisites")
        if name in cases:
            check_order(reg, name, [case.ident for case in cases[name]])
        for case in cases.get(name, []):
            t = reg.tests[reg.resolve(case.ident, name)]
            folder = path(t["fixture"])
            require(folder == ROOT / native["CASE_ROOTS"][name] / case.directory and
                    t["requires"] == list(case.requires) and s["profiles"] == list(case.profiles)
                    and t["policy"] == case.policy, f"{case.ident}: native manifest mismatch")
            marker = "registrar-native.txt" if 194 <= case.number <= 197 else (
                "source.bcpl" if case.number == 48 else "expected.txt")
            require((folder / marker).is_file(), f"{case.ident}: missing {marker}")


def check_order(reg, name, ids):
    require(ids == [reg.tests[i]["legacy_id"] for i in reg.select(name)],
            f"{name}: adapter membership or order")


def sources(reg):
    def check(key, value):
        files = value.split(",")
        require(reg.tests[reg.resolve(key)]["fixture"] == (files[0] if len(files) == 1 else files),
                f"{key}: source differs from manifest")

    panel = MR10_ROOT / "00-regression-panel/manifest.tsv"
    require(panel.read_bytes() == panel_text(reg).encode(), "stale MR10 panel export")
    manifest = rows(panel)
    check_order(reg, "mr10", [r["category"] + "/" + r["# name"] for r in manifest])
    for r in manifest:
        check(r["category"] + "/" + r["# name"], r["source"])
    manifest = adapter_rows("mr10-coroutines-supported", reg)
    check_order(reg, "mr10-coroutines-supported", [r["case_id"] for r in manifest])
    for r in manifest:
        check(r["case_id"], r["source"])
        path(r["oracle"])
    excluded = []
    manifest = rows(MR10_ROOT / "dev-probes-manifest.tsv")
    check_order(reg, "mr10-probes", [r["case_id"] for r in manifest if r["verification"] == "ACCEPTED"])
    for r in manifest:
        if r["verification"] == "ACCEPTED":
            check(r["case_id"], r["source"])
        else:
            excluded.append(r["case_id"])
    require(excluded == ["01-echo-test", "02-honors-thesis-and-mapstore/honors-thesis",
                         "02-honors-thesis-and-mapstore/mapstore",
                         "03-compile-richards-factorial/compile",
                         "03-compile-richards-factorial/v14-intcode", "08-character-translation"]
            and not set(excluded).intersection(reg.aliases), "unverified probe numbering")
    manifest = adapter_rows("coroutine-contract", reg)
    check_order(reg, "coroutine-contract", [r["case_id"] for r in manifest])
    for r in manifest:
        check(r["case_id"], r["runner"])
        path(r["oracle"])
    check_order(reg, ncc.NAME, list(ncc.IDS))
    for row in adapter_rows(ncc.NAME, reg):
        key = row["case_id"]
        require(reg.tests[reg.resolve(key)]["fixture"] == ncc.FILES[key], f"{key}: fixture mismatch")
    promoted = runpy.run_path(str(RUNNERS["PROMOTED_RUNNER"]))
    # A runner must never launch a larger job than the registry advertises.
    shared = {"icint20g": "ICINT20G", "native-float": "native-float",
              "native-checking": "native-checking"}
    integration = {case for case, _ in promoted["INTEGRATION"]}
    for identity, test in reg.tests.items():
        legacy = test["legacy_id"]
        adapter = reg.execution(identity)["adapter"]
        expected = shared.get(adapter, legacy)
        if adapter in nc3.IDS or legacy in nc3.FRAMES:
            expected = nc3.unit(legacy)
        elif adapter == ncc.NAME:
            expected = ncc.unit(legacy)
        elif adapter == "native-compiler-build":
            expected = "CBR5OBJ" if legacy.startswith("ncb-object-") else "CBR8RDC"
        elif legacy in integration:
            expected = "run-cbr4-integration"
            require(adapter == "native-runtime-candidate", f"{identity}: integration adapter")
        require(test["unit"] == expected, f"{identity}: adapter unit mismatch")
        if reg.suites[adapter]["family"] != "numbered-native":
            policy = "diagnostic" if legacy == "10-coroutines/fixed-stack-producer-consumer" else "standard"
            require(test["policy"] == policy, f"{identity}: adapter policy mismatch")
    for name in ("icint20g", *promoted["IDS"]):
        manifest = adapter_rows(name, reg)
        check_order(reg, name, [r["case_id"] for r in manifest])
        if name in promoted["IDS"]:
            check_order(reg, name, list(promoted["IDS"][name]))
        for r in manifest:
            check(r["case_id"], r.get("source") or r["fixture"])
    for i in range(1, 6):
        path(f"tests/icint20g/malformed-literal-{i}.bcpl")
    for file in ("bcpl", "syn", "trn", "cg", "blib"):
        path("richards-bcpltape/bcplib/bcpl/" + file)
    for _, script, _ in promoted["SCRIPTS"]:
        path("tools/checks/" + script)
