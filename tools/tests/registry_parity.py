"""Compare RTR.1 with independent historical and current listings on the host."""
import hashlib
import re
import runpy
import subprocess

from registry import ROOT, path, require
from registry_adapters import adapters, rows, sources

RECORDS = ROOT / "packaging/milestones/regression-test-registry"
DIGESTS = {
    "inventory": "07526f90bae2bb8c108bfda2a91b79e7da7d052c606690c88cb286755daf0605",
    "selections": "b659984fa97cb52c4998925ab03940333f5a4fc1990d704ff58e94888353e91e",
}


def frozen(name):
    file = RECORDS / f"rtr0-{name}.tsv"
    require(hashlib.sha256(file.read_bytes()).hexdigest() == DIGESTS[name],
            f"changed RTR.0 {name}")
    return rows(file)


def baseline(reg):
    inventory = frozen("inventory")
    original = {r["identity"] for r in inventory}
    require([i for i in reg.tests if i in original] == [r["identity"] for r in inventory],
            "owner order or numbering")
    for no, ids in reg.owned.items():
        require(ids == sorted(ids), f"{no}: append tests in numeric order")
    require(list(reg.owned) == sorted(reg.owned), "append suites in numeric order")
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
        selected = reg.select(name)
        require(tuple(ids) == selected[:len(ids)] and original.isdisjoint(selected[len(ids):]),
                f"{name}: changed selection order or membership")


def gates(reg):
    # The ten DR.5 gates now live in the `full` job of offline-checks.yml (AC.2).
    workflow = path(".github/workflows/offline-checks.yml").read_text().split("\n  full:", 1)[1]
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
    require({"unit-tests", "release-tests", "registry", "coordinator", "bootstrap-inputs", "debugint"}
            <= set(expected["dr5-offline"]), "missing DR.5 gate")
    require(re.search(r"^ +gate registry tools/tests/check-registry *$", workflow, re.M),
            "DR.5 requires full registry validation")
    for name, group in expected.items():
        if name != "dr5-offline":
            for item in group["selectors"] if isinstance(group, dict) else group:
                reg.select(item if isinstance(item, str) else item["selector"])


def compact_rows():
    data = (RECORDS / "rtr2-legacy-list.tsv").read_bytes()
    require(hashlib.sha256(data).hexdigest() ==
            "17bd5edae07368a61cfcd1883c978bcd7937f11e8507ee325fa90ce62c88bed2",
            "changed RTR.2 compact listing")
    return data.decode("utf8").splitlines()


def compare_output(output, expected, footer):
    lines = output.splitlines()
    require(lines[:-1] == [*expected, footer] and
            re.fullmatch(r"TOTAL REGRESSION EXECUTION TIME: [0-9]+m [0-9]{2}s", lines[-1]),
            "coordinator listing, footer or timing differs")


def validate(reg, compare=False):
    baseline(reg)
    gates(reg)
    adapters(reg)
    sources(reg)
    if not compare:
        return
    # The pinned snapshot constrains existing labels, positions and counts.
    # Compare additions against the live registry only after checking the snapshot.
    expected = []
    selections = {name: [reg.tests[i]["legacy_id"] for i in reg.select(name)]
                  for name in reg.suites}
    old = compact_rows()
    for pos, (name, ids) in enumerate(selections.items()):
        if pos < len(old):
            frozen_name, count, label = old[pos].split("\t")
            require(name == frozen_name and len(ids) >= int(count), "changed baseline suite")
        else:
            label = reg.suites[name]["label"]
        expected.append(f"{name}\t{len(ids)}\t{label}")
    coordinator = ROOT / "tools/tests/run-project-regressions"
    # Only the observed side uses the live coordinator.
    actual = runpy.run_path(str(coordinator))["inventory"]()
    require(actual.keys() == selections.keys(), "coordinator suite membership")
    for name, ids in selections.items():
        require(ids == list(actual[name]), f"{name}: coordinator order or membership")
    for mode, footer in (("--list", "PROJECT SUITE LIST: host-only"),
                         ("--check", "PROJECT SUITE CHECK: PASS")):
        output = subprocess.check_output([str(coordinator), mode], cwd=ROOT, text=True)
        compare_output(output, expected, footer)
    for name, ids in selections.items():
        no = reg.suites[name]["suite_no"]
        print(f"PASS {no} {name} owned={len(reg.select(no))} selected={len(ids)}")
