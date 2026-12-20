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


class Direct(unittest.TestCase):
    def test_direct_path(self):
        runner = runpy.run_path(str(Path(__file__).with_name("run-ncc1-direct")))
        config = R["N"]["CORE"]["load_config"]()
        deck, plan = runner["prepare"](config)["NC1DIR"]
        old = R["prepare"](config)["NC1FIRST"][0]
        self.assertEqual(deck[deck.index("//ASAPT "):deck.index("//RCOMP ")],
                         old[old.index("//ASAPT "):old.index("//RCOMP ")])
        self.assertEqual(len(plan["steps"]), 45)
        self.assertNotIn("ATEST", plan["steps"])
        self.assertNotIn("&&TESTC", deck)
        self.assertIn("PARM='/',COND=(0,NE)", deck.split("//RCOMP ")[1])
        for old, new in [("//SYSGO    DD DSN=&&DIROBJ", "//CODE     DD DSN=&&DIROBJ"),
                         ("//SYSLIN   DD DSN=&&DIROBJ", "//SYSLIN   DD DSN=&&LIB"),
                         ("//CARDS    DD DSN=&&DIROBJ", "//CARDS    DD DSN=&&LIB"),
                         ("PARM='/'", "PARM='/LN/'")]:
            with self.subTest(old=old), self.assertRaises((ValueError, RuntimeError)):
                R["audit"](deck.replace(old, new), direct=True)

    def test_direct_banner(self):
        self.assertEqual(R["check_output"](BANNER.replace("/LN/", "/"), APP, "/"), ("100", "120"))
        with self.assertRaises((ValueError, RuntimeError)):
            R["check_output"](BANNER, APP, "/")
