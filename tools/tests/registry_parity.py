"""Compare RTR.1 with independent historical and current listings on the host."""
import csv
import hashlib
import re
import runpy

from registry import ROOT, path, require

RECORDS = ROOT / "packaging/milestones/regression-test-registry"
DIGESTS = {
    "inventory": "07526f90bae2bb8c108bfda2a91b79e7da7d052c606690c88cb286755daf0605",
    "selections": "b659984fa97cb52c4998925ab03940333f5a4fc1990d704ff58e94888353e91e",
}


def rows(file):
    with file.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def frozen(name):
    file = RECORDS / f"rtr0-{name}.tsv"
    require(hashlib.sha256(file.read_bytes()).hexdigest() == DIGESTS[name],
            f"changed RTR.0 {name}")
    return rows(file)


def baseline(reg):
    inventory = frozen("inventory")
    require(list(reg.tests) == [r["identity"] for r in inventory], "owner order or numbering")
    for r in inventory:
        identity = r["identity"]
        t = reg.tests[identity]
        require(reg.suites[r["suite_name"]]["suite_no"] == identity[:3], f"{identity}: owner")
        for key in ("legacy_id", "test_name", "unit", "policy"):
            require(t[key] == r[key], f"{identity}: changed {key}")
        files = r["fixture_or_driver"].split(",")
        require(t["fixture"] == (files[0] if len(files) == 1 else files), f"{identity}: fixture")
        if identity.startswith("001-"):
            require(reg.resolve("mr10/" + r["test_name"]) == identity, f"{identity}: MR10 alias")
    positions = {s: [] for s in reg.suites}
    for r in frozen("selections"):
        name, key, identity = r["selector"], r["existing_id"], r["identity"]
        positions[name].append(identity)
        require(len(positions[name]) == int(r["position"]) and reg.resolve(key, name) == identity,
                f"{name}: {key} reference")
    for name, ids in positions.items():
        require(tuple(ids) == reg.select(name), f"{name}: changed selection order or membership")


def gates(reg):
    workflow = path(".github/workflows/dr5-offline-verification.yml").read_text()
    expected = {
        "round-c": ["mr10", {"selector": "mr10-probes", "anticipated_failure": "003-0001",
                             "suite_rc": 1}, "mr10-coroutines-supported", "coroutine-contract",
                    "icint20g", {"selector": "bootstrap", "compiler": "default"},
                    {"selector": "bootstrap", "compiler": "ICINT20G/RSTCOMP"},
                    "runtime-extensions", "bcpltime", "bcplqsam", "coroutines"],
        "promoted-bench": ["icint20g", "icint20-interp", "native-float", "native-checking",
                           "native-compiler-build", "native-runtime-candidate"],
        "dr5-production": ["mr10", "mr10-coroutines-supported", "bootstrap", "runtime-extensions",
                           "bcpltime", "bcplqsam", "coroutines", "coroutine-contract"],
        "dr5-offline": re.findall(r"^ +gate ([\w-]+) ", workflow, re.M),
    }
    for name in ("round-c", "dr5-production"):
        expected[name] = {"native_profile": "production", "selectors": expected[name]}
    require(reg.gates == expected, "gate membership, order or compiler context")
    require({"unit-tests", "release-tests", "coordinator", "bootstrap-inputs", "debugint"}
            <= set(expected["dr5-offline"]), "missing DR.5 gate")
    for name, group in expected.items():
        if name != "dr5-offline":
            for item in group["selectors"] if isinstance(group, dict) else group:
                reg.select(item if isinstance(item, str) else item["selector"])


def adapters(reg, c):
    native = runpy.run_path(str(c["NATIVE"]))
    cases = native["validate"](ROOT)
    # Non-native profile labels describe fixed contexts, never new CLI flags.
    contracts = {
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
    for name in c["NATIVE_SUITES"]:
        contracts[name] = ("NATIVE", "numbered-native", "native", " ".join(native["PROFILES"]), "")
    for name in c["SUITES"]:
        runner, family, engine, profiles, requires = contracts[name]
        s = reg.suites[name]
        require(path(s["runner"]) == c[runner] and s["family"] == family
                and s["engine"] == engine and s["profiles"] == profiles.split(),
                f"{name}: adapter, family, engine or profile")
        for identity in reg.select(name):
            t = reg.tests[identity]
            if t["unit"] in reg.units:
                require(reg.units[t["unit"]]["adapter"] == name, f"{identity}: wrong unit adapter")
            if requires:
                require(t["requires"] == requires.split(), f"{identity}: prerequisites")
        for case in cases.get(name, []):
            t = reg.tests[reg.resolve(case.ident, name)]
            folder = path(t["fixture"])
            require(folder == ROOT / native["CASE_ROOTS"][name] / case.directory and
                    t["requires"] == list(case.requires) and s["profiles"] == list(case.profiles)
                    and t["policy"] == case.policy, f"{case.ident}: native manifest mismatch")
            marker = "registrar-native.txt" if 194 <= case.number <= 197 else (
                "source.bcpl" if case.number == 48 else "expected.txt")
            require((folder / marker).is_file(), f"{case.ident}: missing {marker}")


def sources(reg, c):
    def check(key, value):
        files = value.split(",")
        require(reg.tests[reg.resolve(key)]["fixture"] == (files[0] if len(files) == 1 else files),
                f"{key}: source differs from manifest")

    for r in rows(c["MR10_MANIFEST"]):
        check(r["category"] + "/" + r["# name"], r["source"])
    for r in rows(c["MR10_SUPPORTED_MANIFEST"]):
        check(r["case_id"], r["source"])
        path(r["oracle"])
    excluded = []
    for r in rows(c["MR10_PROBES_MANIFEST"]):
        if r["verification"] == "ACCEPTED":
            check(r["case_id"], r["source"])
        else:
            excluded.append(r["case_id"])
    require(excluded == ["01-echo-test", "02-honors-thesis-and-mapstore/honors-thesis",
                         "02-honors-thesis-and-mapstore/mapstore",
                         "03-compile-richards-factorial/compile",
                         "03-compile-richards-factorial/v14-intcode", "08-character-translation"]
            and not set(excluded).intersection(reg.aliases), "unverified probe numbering")
    for r in rows(c["COROUTINE_CONTRACT_MANIFEST"]):
        check(r["case_id"], r["runner"])
        path(r["oracle"])
    for name in ("icint20g", *c["PROMOTED_SUITES"]):
        manifest = rows(path(f"tests/{name}/manifest.tsv"))
        require([r["case_id"] for r in manifest] ==
                [reg.tests[x]["legacy_id"] for x in reg.select(name)], f"{name}: order")
        for r in manifest:
            check(r["case_id"], r.get("source") or r["fixture"])
    for i in range(1, 6):
        path(f"tests/icint20g/malformed-literal-{i}.bcpl")
    for file in ("bcpl", "syn", "trn", "cg", "blib"):
        path("richards-bcpltape/bcplib/bcpl/" + file)
    promoted = runpy.run_path(str(c["PROMOTED_RUNNER"]))
    for _, script, _ in promoted["SCRIPTS"]:
        path("tools/checks/" + script)


def validate(reg, compare=False):
    baseline(reg)
    gates(reg)
    c = runpy.run_path(str(ROOT / "tools/tests/run-project-regressions"))
    require(tuple(reg.suites) == c["SUITES"], "coordinator suite order")
    adapters(reg, c)
    sources(reg, c)
    if not compare:
        return
    current = c["inventory"]()  # Existing --check preflights only.
    require(current.keys() == reg.suites.keys(), "coordinator suite membership")
    for name, suite in reg.suites.items():
        selected = reg.select(name)
        require([reg.tests[x]["legacy_id"] for x in selected] == current[name],
                f"{name}: coordinator order or membership")
        no = suite["suite_no"]
        print(f"PASS {no} {name} owned={len(reg.select(no))} selected={len(selected)}")
