"""Offline tests for controlled native compiler handler selection."""
from pathlib import Path
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-handlers")))


class Handlers(unittest.TestCase):
    def test_private_build(self):
        config = R["I"]["N"]["CORE"]["load_config"]()
        deck, plan = R["prepare"](config)["NC1HAND"]
        self.assertEqual(len(plan["steps"]), 38)
        self.assertEqual(deck.count("ABORT(37,0,0,0)"), 1)
        self.assertEqual(deck.count("CASE 'F': ABORT      := STANDARDABORT"), 1)
        self.assertIn("PARM='/LN/',COND=(0,NE)", deck)
        self.assertIn("PARM='F/LN/',COND=(16,NE,RCOMP)", deck)
        self.assertNotIn("NCC1 ENTRY", R["I"]["prepare"](config)["NC1IFACE"][0])
        with self.assertRaises((ValueError, RuntimeError)):
            R["instrument"]("LET OLDWRAP = FALSE\n")

    def test_dispatch(self):
        for key, (parm, _, message) in R["CASES"].items():
            selected = 20 if key == "STD" else 10
            output = f"""NCC1 ENTRY 10 20 30
BCPL 5th Mar 81  Stacksize = 16448  Parm = {parm}
11682 unused words of workspace(workspace size = 13448)
COMPILATION SUCCESSFUL
NCC1 FINAL {selected} 20
NCC1 HWM 14200
{message}
"""
            if key == "STD":
                output += "MAP AND COUNTS FROM 987 TO 1234\n"
            R["check"](key, output)
            for old, new in [("10 20 30", "20 20 30"), ("10 20 30", "10 20 0"),
                             (f"FINAL {selected}", f"FINAL {30-selected}"),
                             ("14200", "16384"), ("14200", "1"), (message, ""),
                             ("11682", "0"), ("SUCCESSFUL", "FAILED")]:
                with self.subTest(key=key, old=old), self.assertRaises((ValueError, RuntimeError)):
                    R["check"](key, output.replace(old, new))
