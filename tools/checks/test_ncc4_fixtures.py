"""CPU-only tests of the NCC.4 round B job plan. No MVS or JES."""
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from test_ncc4_generation import KLSD, KLTD, planted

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
        self.assertEqual(len(self.plan["apps"]), 18)
        self.assertEqual(sum(bool(re.fullmatch(r"\*\.L[ABCD](EM|WD|FL)[TD]\.SYSLMOD", p)) for p in progs), 18)
        for program, count in (("L1T", 6), ("L2T", 6), ("L1D", 3), ("L2D", 3)):
            self.assertEqual(sum(a["by"] == program for a in self.plan["apps"]), count)
        for label in R["labels"]():
            block = self.deck.split(f"//L{label} ", 1)[1].split("//SYSPRINT", 1)[0]
            self.assertIn("TEMPTY", block)
            self.assertIn("DSN=&&LIB", block)

    def test_cbrcomp2_linked_from_g2_and_compared(self):
        for name, prefix in (("L2T", "H2T"), ("L2D", "G2D")):
            link = self.deck.split(f"//{name} ", 1)[1].split("//SYSPRINT", 1)[0]
            objs = re.findall(r"DD DSN=&&(\w+),DISP=\(OLD,PASS\)", link)
            self.assertTrue(all(o.startswith(prefix) for o in objs[:11]), objs)
            self.assertLess(self.deck.index(f"//{name} "), self.deck.index(f"PGM=*.{name}.SYSLMOD"))
        # compares come last: nothing after them can be bypassed by an RC 8
        cmp_pos = self.deck.index("@@STEP LOAD@@")
        self.assertNotIn("EXEC PGM=*.", self.deck[cmp_pos:])
        self.assertEqual(self.deck.count("COMPARE TYPORG=PO"), 4)
        self.assertEqual(list(self.plan["loadcmp"]), ["KLSD", "KL12", "KLDD", "KLTD"])
        self.assertFalse(self.plan["loadcmp"]["KLTD"])
        self.assertEqual(self.plan["oracle"][0], 8)
        for pair in (("LCOMP", "L1T"), ("L1T", "L2T"), ("L1D", "L2D"), ("L1T", "L1D")):
            self.assertRegex(self.deck, rf"SYSUT1   DD DSN=&&{pair[0]},DISP=\(OLD,PASS\)\n"
                                         rf"//SYSUT2   DD DSN=&&{pair[1]},DISP=\(OLD,PASS\)\n//SYSIN    DD \*\n COMPARE TYPORG=PO")

    def test_both_generations_run_same_oracles(self):
        a = [(x["section"], x["marker"]) for x in self.plan["apps"] if x["by"] == "L1T"]
        b = [(x["section"], x["marker"]) for x in self.plan["apps"] if x["by"] == "L2T"]
        self.assertEqual(a, b)
        self.assertEqual([m for _, m in a][::2], ["NCC1 EMPTY TABLE PASS", "NC2 WORDS AB3ZD", "NC2 FLOAT PASS"])

    def test_compare_utility_name(self):
        self.assertNotRegex(self.deck, r"PGM=IEBCOMP\b")

    def test_oracles_are_fixed_literals(self):
        self.assertEqual({a["marker"] for a in self.plan["apps"]},
                         {"NCC1 EMPTY TABLE PASS", "NC2 WORDS AB3ZD", "NC2 FLOAT PASS"})


class Fake:
    def __init__(self, result):
        self.result = result

    def findall(self, text):
        return self.result


class Judge(unittest.TestCase):
    """The judge on a synthetic report shaped like JOB 693 plus working fixtures."""

    def run_judge(self, rc8_text=False, klsd=KLSD, app_ok=True):
        plan = R["tasks"](N["CORE"]["load_config"](), "Z\n")["NC4FIX"][1]
        G = R["G"]
        status = {s: "0000" for s in plan["steps"]}
        for step in plan["loadcmp"]:
            status[step] = "0008"
        receipt = ("JOB RESULT: FAILURE\nHIGHEST RC: 0008\nStatements flagged: 0\nHighest severity: 0\n")
        decks = {arm: planted(d[2] == "D") for arm, _, d in plan["dumps"]}
        parts = {"LINK": "", "DUMPS": "", "LOAD": klsd + klsd + klsd + KLTD}
        for app in plan["apps"]:
            parts[app["label"]] = app["marker"] + "\n" if app_ok else "nothing\n"
        with tempfile.TemporaryDirectory() as tmp, \
                patch.dict(B, {"RC": Fake([(s, status[s]) for s in plan["steps"]]),
                               "MARK": Fake(plan["marks"]), "CODE": Fake(["0"] * plan["interp"])}), \
                patch.dict(R["E"]["A"], {"segments": lambda report: parts}), \
                patch.dict(G["R"], {"link_map": lambda *a: None}), \
                patch.dict(B["OBJ"], {"cards_from_report": lambda r, arm: [decks[arm][i:i + 80] for i in range(0, len(decks[arm]), 80)]}):
            with redirect_stdout(StringIO()):
                R["judge"]("NC4FIX", plan, "", receipt, Path(tmp))

    def test_accepts_link_time_only_and_informational_text_difference(self):
        self.run_judge()

    def test_rejects_other_generation_difference(self):
        bad = KLSD.replace("0826357F0211109F", "0826357E0211109F")
        with self.assertRaisesRegex(ValueError, "beyond the IDR link time stamp"):
            self.run_judge(klsd=bad)

    def test_rejects_wrong_application_output(self):
        with self.assertRaisesRegex(ValueError, "expected output"):
            self.run_judge(app_ok=False)


if __name__ == "__main__":
    unittest.main()
