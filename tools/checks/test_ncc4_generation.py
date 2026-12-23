"""CPU-only tests of the NCC.4 round A job plan. No MVS or JES."""
from pathlib import Path
import re
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc4-generation")))
B, N = R["B"], R["N"]


class Plan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deck, cls.plan = R["tasks"](N["CORE"]["load_config"](), "Z\n")[R["JOB"]]

    def test_step_inventory(self):
        steps = B["STEP"].findall(self.deck)
        self.assertEqual(len(steps), len(set(steps)))
        self.assertLessEqual(len(steps), 255)
        self.assertEqual(steps, self.plan["steps"])

    def test_cards_and_secrets(self):
        self.assertTrue(self.deck.isascii())
        self.assertEqual(self.deck.count("PASSWORD=REDACTED"), 1)
        for row in self.deck.splitlines():
            self.assertLessEqual(len(row), 71 if row.startswith("//") else 80, row)

    def test_private_only(self):
        for row in self.deck.splitlines():
            if row.startswith("//") and "DSN=" in row:
                self.assertTrue("&&" in row or "DISP=SHR" in row, row)
        self.assertNotIn("DISP=(NEW,CATLG", self.deck)

    def test_stage_programs(self):
        progs = re.findall(r"^//\w+ +EXEC PGM=([^,\n]+)", self.deck, re.M)
        self.assertEqual(progs.count("*.LCOMP.SYSLMOD"), 22)
        self.assertEqual(progs.count("*.L1T.SYSLMOD"), 22)
        self.assertEqual(progs.count("IEBCOMPR"), 33)

    def test_g2_runs_only_after_g1_link(self):
        self.assertLess(self.deck.index("//L1T "), self.deck.index("PGM=*.L1T.SYSLMOD"))
        self.assertLess(self.deck.index("PGM=*.LCOMP.SYSLMOD"), self.deck.index("//L1T "))

    def test_both_links_use_g1_objects_in_seed_order(self):
        for name, prefix in (("L1T", "H1T"), ("L1D", "G1D")):
            block = self.deck.split(f"//{name} ", 1)[1].split("//SYSPRINT", 1)[0]
            objs = re.findall(r"DD DSN=&&(\w+),DISP=\(OLD,PASS\)", block)
            self.assertTrue(all(o.startswith(prefix) for o in objs[:11]), objs)
            self.assertEqual([o[3:5] for o in objs[:11]],
                             [R["KEY"][u] for u in R["UNITS"]])

    def test_compare_program_name(self):
        # S806 in JOB 691: IEBCOMP does not exist. The utility is IEBCOMPR.
        self.assertNotRegex(self.deck, r"PGM=IEBCOMP\b")
        self.assertIn("EXEC PGM=IEBCOMPR\n", self.deck)

    def test_dump_arms_fit(self):
        self.assertEqual(len(self.plan["dumps"]), 22)
        self.assertLessEqual(len(self.plan["dumps"]), len(B["ARMS"]))


if __name__ == "__main__":
    unittest.main()
