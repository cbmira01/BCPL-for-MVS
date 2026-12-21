"""Offline checks for the native compiler workspace boundary."""
from pathlib import Path
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-workspace")))


class Workspace(unittest.TestCase):
    def test_deck(self):
        config = R["I"]["N"]["CORE"]["load_config"]()
        deck, plan = R["prepare"](config)["NC1WORK"]
        self.assertEqual(plan["oracle"][0], 8)
        self.assertEqual(deck.count("PGM=IEWL,"), 1)
        self.assertNotIn("NCC1 ENTRY", deck)
        for key, parm in zip(("ABOVE", "MIN", "BELOW"), (11447, 11448, 11449)):
            part = deck.split("//R" + key + " ", 1)[1].split("//MK", 1)[0]
            self.assertIn(f"PARM='P{parm}/LN/',COND=(0,NE)", part)
            self.assertIn(R["I"]["BASIC"], part)

    def test_reports(self):
        for key, (parm, bound, rc) in R["CASES"].items():
            banner = f"BCPL 5th Mar 81  Stacksize = 16448  Parm = {parm}\n"
            good = f"123 unused words of workspace(workspace size = {bound})\nCOMPILATION SUCCESSFUL"
            error = "INSUFFICIENT REGION SIZE"
            output = banner + (error if rc else good)
            self.assertEqual(R["check"](key, output), None if rc else 123)
            invalid = [banner, banner + (good if rc else error), output + error,
                       output + "STACK OVERFLOW", output.replace(parm, "/LN/"),
                       output.replace("16448", "16384")]
            if not rc:
                invalid.extend([output.replace("123", "0"), output.replace("123", "5002"),
                                output.replace(str(bound), "13448")])
            for text in invalid:
                with self.subTest(key=key, text=text), self.assertRaises((ValueError, RuntimeError)):
                    R["check"](key, text)
