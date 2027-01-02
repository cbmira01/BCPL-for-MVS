"""RTR.1 offline contracts. Never request --run from an adapter."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
try:
    from registry import DIRECTORY, Registry, number, path, read
    from registry_history import references
    from registry_parity import baseline, gates, validate
finally:
    sys.path.pop(0)


class RegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = Registry()

    def test_inventory_and_manifests(self):
        validate(self.reg)
        self.assertEqual(len(self.reg.tests), 398)
        self.assertEqual(sum(map(len, self.reg.selections.values())), 407)

    def test_scopes_and_aliases(self):
        for no, name, owned, selected in (
                ("003", "mr10-coroutines", 1, 5), ("004", "mr10-probes", 6, 11),
                ("009", "coroutines", 16, 13), ("016", "native-runtime-candidate", 14, 17)):
            self.assertEqual(len(self.reg.select(no)), owned)
            self.assertEqual(len(self.reg.select(name)), selected)
        self.assertEqual(self.reg.resolve("mr10/bytes"), self.reg.resolve("data-movement/bytes"))
        self.assertEqual(self.reg.display("007-0002"), "007-0002 bcpldemo-bcpltime (160)")
        self.assertEqual(self.reg.resolve("161")[:3], "007")
        self.assertRaises(KeyError, self.reg.resolve, "bytes")
        self.assertRaises(KeyError, self.reg.resolve, "83")
        self.assertRaises(KeyError, self.reg.resolve, "01-echo-test")

    def test_promoted_shared_unit(self):
        identity = self.reg.resolve("nr-coroutine-switch", "native-runtime-candidate")
        self.assertEqual(identity, "009-0014")
        self.assertRaises(ValueError, self.reg.resolve, "nr-coroutine-switch", "coroutines")
        unit = self.reg.tests[identity]["unit"]
        self.assertEqual(self.reg.execution(identity)["profiles"], ["job-private"])
        self.assertEqual(self.reg.execution(identity), self.reg.execution("016-0001"))
        self.assertEqual(self.reg.execution("009-0001")["adapter"], "coroutines")
        self.assertEqual(sum(row["unit"] == unit for row in self.reg.tests.values()), 8)

    def test_diagnostic_and_candidate(self):
        self.assertEqual(self.reg.select("mr10-probes")[7], "003-0001")
        self.assertEqual(self.reg.tests["003-0001"]["policy"], "diagnostic")
        self.assertEqual(self.reg.tests["002-0005"]["policy"], "standard")
        self.assertNotIn("003-0001", self.reg.select("mr10-coroutines-supported"))

    def test_number_limits(self):
        for width in (3, 4):
            number("9" * width, width)
            number("1".zfill(width), width)
            for bad in (1, "0" * width, "1", "０" * width, "1" * (width + 1)):
                self.assertRaises(ValueError, number, bad, width)

    def test_unsafe_or_missing_paths(self):
        for bad in ("/etc/passwd", "../README.md", "tests/registry/no-such-file"):
            self.assertRaises(ValueError, path, bad)

    def test_duplicate_yaml_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "bad.yaml"
            file.write_text("tests: []\ntests: []\n")
            self.assertRaisesRegex(ValueError, "duplicate", read, file)

    def test_yaml_rejections(self):
        for file, old, new, reason in (
                ("001", "mr10/bytes", "mr10/scalar-vector", "alias"),
                ("001", "test_name: bytes", "test_name: scalar-vector", "name"),
                ("001", '"0002"', '"0001"', "number"),
                ("001", '"0002"', "0002", "digit"),
                ("003", "reason:", "wrong:", "fields"),
                ("003", "reason: Original", "# reason: Original", "policy"),
                ("suites", "002-0002", "999-9999", "unknown test"),
                ("suites", 'suite_no: "002"', 'suite_no: "001"', "suite")):
            with self.subTest(old=old), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp) / "registry"
                shutil.copytree(DIRECTORY, folder)
                target = next(folder.glob(file + "*.yaml"))
                data = target.read_text()
                self.assertIn(old, data)
                target.write_text(data.replace(old, new, 1))
                self.assertRaisesRegex(ValueError, reason, Registry, folder)

    def test_policy_or_identity_drift(self):
        for key, field, value in (("083", "policy", "standard"), ("175", "policy", "standard"),
                                  ("176", "policy", "standard"), ("194", "fixture", "tests"),
                                  ("160", "legacy_id", "0160"), ("161", "unit", "160")):
            r = deepcopy(self.reg)
            r.tests[r.resolve(key)][field] = value
            self.assertRaisesRegex(ValueError, field, baseline, r)

    def test_order_and_gate_drift(self):
        r = deepcopy(self.reg)
        r.selections["mr10-probes"].reverse()
        self.assertRaisesRegex(ValueError, "order", baseline, r)
        r.gates["round-c"]["selectors"].pop()
        self.assertRaisesRegex(ValueError, "gate", gates, r)

    def test_adapters_and_prerequisites(self):
        for field, value in (("profiles", ["unknown"]), ("runner", "tools/tests/run-suite"),
                             ("engine", "native"), ("family", "promoted")):
            r = deepcopy(self.reg)
            r.suites["mr10"][field] = value
            self.assertRaisesRegex(ValueError, "adapter", validate, r)
        r = deepcopy(self.reg)
        r.tests[r.resolve("175")]["requires"].remove("jes-punch")
        self.assertRaisesRegex(ValueError, "175", validate, r)

    def test_live_coordinator_parity(self):
        with redirect_stdout(StringIO()):
            validate(self.reg, compare=True)

    def test_contradictory_unit(self):
        r = deepcopy(self.reg)
        r.units["run-cbr4-integration"]["profiles"] = ["production"]
        self.assertRaisesRegex(ValueError, "inconsistent", r.check_units)

    def test_historical_context(self):
        def refs(line):
            return references("record.md", line, re.compile("never-match"), {})
        self.assertEqual(refs("cases 052–054"), {"52", "053", "054"})
        self.assertEqual(refs("JOB 175 RC 8, 200 PASS"), set())
        self.assertEqual(refs("case 999 and nr-unknown"), {"999", "nr-unknown"})
        self.assertEqual(refs("tools/mr10/run-dev-probes"), set())

    def test_live_folder_names_and_count_phrase(self):
        from registry_history import spellings
        labels = spellings(self.reg)
        self.assertEqual(labels["201-conversation-loop"], "201")
        self.assertEqual(labels["202-control-record-loop"], "202")
        self.assertNotIn("201-conversation-lop", labels)
        pattern = re.compile("never-match")
        line = "see tests/bootstrap/201-conversation-lop"
        self.assertEqual(references("r.md", line, pattern, labels), {"201-conversation-lop"})
        self.assertNotIn("201-conversation-lop", self.reg.aliases)
        rel3 = "packaging/milestones/release/rel3-opening-and-path-20261228.md"
        self.assertEqual(references(rel3, "manifest tests 402 OK", pattern, labels), set())
        self.assertEqual(references("other.md", "manifest tests 402 OK", pattern, labels), {"402"})

    def test_legacy_adapter_inputs(self):
        """Digest of the original fourteen TSV inputs, grouped by suite at e738bb94."""
        import hashlib
        import json
        from registry import adapter_rows
        from registry_parity import frozen
        counts = {}
        for row in frozen("selections"):
            name = row["selector"]
            counts[name] = counts.get(name, 0) + 1
        original = {name: adapter_rows(name, self.reg)[:count] for name, count in counts.items()
                    if name not in ("mr10-coroutines", "mr10-probes")}
        self.assertEqual(hashlib.sha256(json.dumps(original, sort_keys=True).encode()).hexdigest(),
                         "e79cbb783a675419847cb6b02152db8cb4353665792bccbadec145e7d1de0dcd")

    def test_growth_and_retirement(self):
        import yaml
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
        try:
            from registry_plan import plan
        finally:
            sys.path.pop(0)
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "registry"
            shutil.copytree(DIRECTORY, directory)
            index = read(directory / "suites.yaml")
            suite = dict(index["suites"][0], suite_no="999", suite_name="example",
                         tests="999-example.yaml", label="Host fixture")
            index["suites"].append(suite)
            index["selections"]["example"] = "owned"
            (directory / "suites.yaml").write_text(yaml.safe_dump(index, sort_keys=False))
            dest = directory / suite["tests"]
            doc = {"tests": [dict(self.reg.tests["001-0001"], test_no=no, test_name=name,
                                  legacy_id=name, aliases=["old-" + name], unit=name)
                             for no, name in (("0001", "one"), ("0002", "two"))]}
            dest.write_text(yaml.safe_dump(doc))
            reg = Registry(directory)
            baseline(reg)
            self.assertEqual(plan(reg, suites=["999"])[0].requested, ("999-0001", "999-0002"))
            # An unimplemented adapter must still fail closed.
            self.assertRaisesRegex(ValueError, "adapter coverage", validate, reg)
            doc["tests"].pop()
            doc["retired"] = [dict(test_no="0002", legacy_id="two", aliases=["old-two"],
                                   reason="Synthetic retirement")]
            dest.write_text(yaml.safe_dump(doc))
            reg = Registry(directory)
            baseline(reg)
            self.assertEqual(reg.resolve("old-two"), "999-0002")
            self.assertEqual(reg.select("example"), ("999-0001",))
            self.assertRaisesRegex(ValueError, "retired", plan, reg, tests=["two"])
            doc["tests"][0]["aliases"].append("old-two")
            dest.write_text(yaml.safe_dump(doc))
            self.assertRaisesRegex(ValueError, "alias", Registry, directory)

    def test_append_to_existing_selection(self):
        reg = deepcopy(self.reg)
        reg.add_test("005", dict(reg.tests["005-0001"], test_no="0153", legacy_id="203",
                                 unit="203", test_name="example"), set())
        baseline(reg)
        reg.selections["bootstrap"].insert(0, reg.selections["bootstrap"].pop())
        self.assertRaisesRegex(ValueError, "order", baseline, reg)
