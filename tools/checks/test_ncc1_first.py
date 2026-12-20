"""Offline controls for the private native /LN/ campaign."""
from pathlib import Path
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-first")))
BANNER = """BCPL 5th Mar 81  Stacksize = 16448  Parm = /LN/
100 unused words of workspace(workspace size = 120)
COMPILATION SUCCESSFUL
"""
APP = "NCC1 EMPTY TABLE PASS\n"


class First(unittest.TestCase):
    def test_path(self):
        deck, plan = R["prepare"](R["N"]["CORE"]["load_config"]())[R["JOB"]]
        self.assertEqual(plan["steps"][-10:], ["RCOMP", "MKOUTPUT", "HEXASM", "HEXLINK",
                                               "HEXA", "ATEST", "HEXB", "MKAPP", "LEMPTY", "REMPTY"])
        self.assertIn("DD DSN=&&LCOMP(CBRCOMP)", deck)
        self.assertIn("//SYSIN    DD DSN=&&TESTC,DISP=(OLD,PASS)", deck)
        self.assertIn("//SYSLIN   DD DSN=&&ATESTO,DISP=(OLD,PASS)", deck)
        self.assertIn("         BCR   15,4\n", deck)
        for old, new in [("PARM='/LN/'", "PARM='/'"), ("&&TESTC", "USER.TESTC"),
                         ("*.LCOMP.SYSLMOD", "CBRCOMP"), ("//RCOMP ", "//RCOMPX "),
                         ("//CODE     DD DSN=&&TESTC", "//SYSGO    DD DSN=&&TESTC")]:
            with self.subTest(old=old), self.assertRaises((ValueError, RuntimeError)):
                R["audit"](deck.replace(old, new))

    def test_diagnostics(self):
        self.assertEqual(R["check_output"](BANNER, APP), ("100", "120"))
        for native, app in [(BANNER.replace("100", "0"), APP), (BANNER, APP * 2),
                            (BANNER.replace("SUCCESSFUL", "FAILED"), APP),
                            (BANNER.replace("/LN/", "/"), APP), (BANNER, "")]:
            with self.assertRaises((ValueError, RuntimeError)):
                R["check_output"](native, app)
