"""CPU-only tests of the NCC.4 round B job plan. No MVS or JES."""
from pathlib import Path
import re
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc4-fixtures")))
B, N = R["B"], R["N"]


class Plan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deck, cls.plan = R["tasks"](N["CORE"]["load_config"](), "Z\n")["NC4FIX"]

    def test_markers_in_deck_order(self):
        self.assertEqual(re.findall(r"^@@STEP (\w+)@@$", self.deck, re.M), self.plan["marks"])

    def test_steps_and_cards(self):
        steps = B["STEP"].findall(self.deck)
        self.assertEqual(steps, self.plan["steps"])
        self.assertEqual(len(steps), len(set(steps)))
        self.assertLessEqual(len(steps), 255)
        for row in self.deck.splitlines():
            self.assertLessEqual(len(row), 71 if row.startswith("//") else 80, row)

    def test_applications_use_cbrcomp1_and_library(self):
        progs = re.findall(r"^//\w+ +EXEC PGM=([^,\n]+)", self.deck, re.M)
        self.assertEqual(len(self.plan["apps"]), 12)
        self.assertEqual(sum(p.startswith(("*.LA", "*.LB")) for p in progs), 12)
        self.assertEqual(progs.count("*.L2T.SYSLMOD"), 6)
        for label in R["labels"]():
            block = self.deck.split(f"//L{label} ", 1)[1].split("//SYSPRINT", 1)[0]
            self.assertIn("TEMPTY", block)
            self.assertIn("DSN=&&LIB", block)

    def test_cbrcomp2_linked_from_g2_and_compared(self):
        link = self.deck.split("//L2T ", 1)[1].split("//SYSPRINT", 1)[0]
        objs = re.findall(r"DD DSN=&&(\w+),DISP=\(OLD,PASS\)", link)
        self.assertTrue(all(o.startswith("H2T") for o in objs[:11]), objs)
        self.assertLess(self.deck.index("//L2T "), self.deck.index("PGM=*.L2T.SYSLMOD"))
        cmp_pos = self.deck.index("@@STEP LOAD@@")
        self.assertGreater(cmp_pos, self.deck.index("//L2T "))
        self.assertEqual(self.deck.count("COMPARE TYPORG=PO"), 3)
        for pair in (("LCOMP", "L1T"), ("L1T", "L2T"), ("L1T", "L1D")):
            self.assertRegex(self.deck, rf"SYSUT1   DD DSN=&&{pair[0]},DISP=\(OLD,PASS\)\n"
                                         rf"//SYSUT2   DD DSN=&&{pair[1]},DISP=\(OLD,PASS\)\n//SYSIN    DD \*\n COMPARE TYPORG=PO")

    def test_both_generations_run_same_oracles(self):
        a = [(x["section"], x["marker"]) for x in self.plan["apps"] if x["by"] == "L1T"]
        b = [(x["section"], x["marker"]) for x in self.plan["apps"] if x["by"] == "L2T"]
        self.assertEqual(a, b)

    def test_compare_utility_name(self):
        self.assertNotRegex(self.deck, r"PGM=IEBCOMP\b")

    def test_oracles_are_fixed_literals(self):
        self.assertEqual([a["marker"] for a in self.plan["apps"]][::2],
                         ["NCC1 EMPTY TABLE PASS", "NC2 WORDS AB3ZD", "NC2 FLOAT PASS"] * 2)


if __name__ == "__main__":
    unittest.main()
