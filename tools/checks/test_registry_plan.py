"""Host-only RTR.2 selection, grouping and independent comparison tests."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
try:
    from registry import Registry
    from registry_parity import compact_rows, compare_output, frozen
    from registry_plan import plan
finally:
    sys.path.pop(0)


class PlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = Registry()

    def test_all_historical_references(self):
        actual = [(c.selectors[0], i) for c in plan(self.reg) for i in c.requested]
        original = [(r["selector"], r["identity"]) for r in frozen("selections")]
        extra = [("native-checking", f"014-{i:04}") for i in range(13, 31)]
        pos = original.index(("native-checking", "014-0012")) + 1
        original[pos:pos] = extra
        pos = original.index(("bootstrap", "005-0150")) + 1
        original[pos:pos] = [("bootstrap", "005-0151"), ("bootstrap", "005-0152")]
        for suite, no, count in (("native-compiler-equivalence", 17, 18),
                                 ("native-section-contract", 18, 13),
                                 ("core-runtime-diagnostics", 19, 4),
                                 ("native-self-compilation", 20, 2),
                                 ("native-build-cycle", 21, 4),
                                 ("bsl-strings-conversion", 22, 2),
                                 ("bsl-math-arrays", 23, 2),
                                 ("bsl-sorting-collections", 24, 2),
                                 ("bsl-integration", 25, 5), ("native-coroutines", 26, 6)):
            original.extend((suite, f"{no:03}-{i:04}") for i in range(1, count + 1))
        self.assertEqual(actual, original)

    def test_all_owners_once(self):
        c, = plan(self.reg, suites=list(self.reg.owned))
        owners = [r["identity"] for r in frozen("inventory")]
        owners.extend(f"014-{i:04}" for i in range(13, 31))
        owners.extend(("005-0151", "005-0152"))
        for no, count in ((17, 18), (18, 13), (19, 4), (20, 2), (21, 4), (22, 2), (23, 2), (24, 2), (25, 5), (26, 6)):
            owners.extend(f"{no:03}-{i:04}" for i in range(1, count + 1))
        self.assertEqual(list(c.requested), sorted(owners))
        self.assertCountEqual([i for call in c.invocations for i in call.outcomes], c.requested)

    def test_named_campaigns_stay_separate(self):
        short, full = plan(self.reg, suites=["mr10-probes", "mr10-coroutines"])
        for c, name, count in ((short, "mr10-coroutines", 5), (full, "mr10-probes", 11)):
            self.assertTrue(c.historical)
            self.assertIn("003-0001", c.requested)
            self.assertEqual(len(c.requested), count)
            self.assertEqual({call.adapter for call in c.invocations}, {name})

    def test_owner_scope(self):
        c, = plan(self.reg, suites=["004"])
        self.assertEqual(len(c.requested), 6)
        self.assertNotIn("003-0001", c.requested)

    def test_aliases(self):
        c, = plan(self.reg, tests=["160", "161", "mr10/bytes"])
        self.assertEqual(c.requested[:2], ("007-0002", "007-0003"))
        self.assertEqual(c.requested[2], self.reg.resolve("data-movement/bytes"))

    def test_cross_owner_unit(self):
        c, = plan(self.reg, tests=["009-0014", "nr-coroutine-overflow"])
        call, = c.invocations
        self.assertEqual(call.requested, ("009-0014", "009-0015"))
        self.assertEqual(call.adapter, "native-runtime-candidate")
        self.assertEqual(call.unit, "run-cbr4-integration")
        self.assertEqual(call.outcomes, self.reg.select(call.adapter)[:8])

    def test_families(self):
        c, = plan(self.reg, families=["mr10-kit", "numbered-native"])
        self.assertEqual(len(c.requested), 230)
        self.assertEqual(len(set(c.requested)), 230)
        self.assertEqual(sum(len(x.outcomes) for x in c.invocations), 235)

    def test_shared_units(self):
        for no, count in (("011", 9), ("013", 5), ("014", 12)):
            c, = plan(self.reg, tests=[no + "-0001"])
            call, = c.invocations
            self.assertEqual(len(call.outcomes), count)
        c, = plan(self.reg, suites=["015"])
        self.assertEqual({x.unit for x in c.invocations}, {"CBR8RDC", "CBR5OBJ"})

    def test_rejections(self):
        for args in (dict(suites=["001", "mr10"]), dict(suites=["000"]),
                     dict(suites=["001", "001"]), dict(tests=["160", "007-0002"]),
                     dict(tests=["001-0000"]), dict(tests=["01-echo-test"]),
                     dict(families=["unknown"]), dict(suites=["004"], tests=["160"]),
                     dict(tests=["160"], families=["numbered-native"])):
            with self.subTest(args=args), self.assertRaises(ValueError):
                plan(self.reg, **args)

    def test_incomplete_unit(self):
        reg = deepcopy(self.reg)
        reg.selections["native-runtime-candidate"].remove("009-0014")
        with self.assertRaisesRegex(ValueError, "incomplete"):
            plan(reg, tests=["009-0014"])

    def test_compact_drift(self):
        rows = compact_rows()
        footer = "PROJECT SUITE CHECK: PASS"
        for altered in (rows[::-1], rows[:-1], rows + rows[:1]):
            with self.assertRaises(ValueError):
                compare_output("\n".join([*altered, footer, "TOTAL REGRESSION EXECUTION TIME: 0m 00s"]),
                               rows, footer)
