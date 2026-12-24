import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
I = runpy.run_path(str(ROOT / "tools/checks/run-ncc5-install"))
V = runpy.run_path(str(ROOT / "tools/reconstruction/verify.py"))
P = runpy.run_path(str(ROOT / "tools/checks/prepare-ncc5.py"))


class InstallPlan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = I["N"]["CORE"]["load_config"]()
        cls.deck, cls.plan = I["prepare"](config, "Z\n")["NCCINST"]

    def test_only_cbrcomp_is_written_permanently(self):
        rows = [r for r in self.deck.splitlines() if r.startswith("//") and "DSN=" in r
                and "&&" not in r and "DISP=SHR" not in r]
        self.assertEqual(rows, [])
        sysl = [r for r in self.deck.splitlines() if r.startswith("//SYSLMOD")]
        self.assertEqual(len(sysl), 1)
        self.assertIn("BCPL.CAMBRIDG.LOAD(CBRCOMP),DISP=SHR", sysl[0])

    def test_inventory_and_limits(self):
        self.assertEqual(len(self.plan["steps"]), 35)
        self.assertLessEqual(len(self.plan["steps"]), 255)
        self.assertEqual(self.deck.count("PGM=IEWL"), 1)
        self.assertNotIn("(RSTCOMP)", self.deck)

    def test_guard_requires_icint20g_and_no_cbrcomp(self):
        g = I["guard"]
        for found, ok in (({"ICINT20G"}, True), ({"ICINT20G", "CBRCOMP"}, False), (set(), False)):
            g.__globals__["members"] = lambda config, found=found: found
            if ok:
                g()
            else:
                with self.assertRaises((RuntimeError, ValueError)):
                    g()


class Inventory(unittest.TestCase):
    def test_step_six_inventory_unchanged(self):
        V["required_inventory"]("CAMB_LOAD_RESTORED", frozenset(("ICINT20G",)))
        with self.assertRaises(V["VerificationError"]):
            V["required_inventory"]("CAMB_LOAD_RESTORED", frozenset(("ICINT20G", "CBRCOMP")))

    def test_native_inventory_after_restore(self):
        V["required_inventory"]("CAMB_LOAD_NATIVE", frozenset(("ICINT20G", "CBRCOMP")))
        V["required_inventory"]("CAMB_OBJ_NATIVE", V["NATIVE_OBJ_MEMBERS"])
        with self.assertRaises(V["VerificationError"]):
            V["required_inventory"]("CAMB_LOAD_NATIVE", frozenset(("ICINT20G",)))

    def test_object_inventory_matches_the_jobs(self):
        names = {m for m, _ in P["RUNTIME"]} | {"NCCLIB"}
        self.assertEqual(names, set(V["NATIVE_OBJ_MEMBERS"]))


if __name__ == "__main__":
    unittest.main()
