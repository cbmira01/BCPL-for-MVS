"""Offline checks of the CBR.8 round C runner: no MVS job is submitted."""
from pathlib import Path
import os
import re
import tempfile
import runpy
import unittest

RUN = runpy.run_path(str(Path(__file__).with_name("run-cbr8-round-c")))
A = RUN["A"]
CORE = RUN["COMPILER"].core
ROOT = Path(__file__).resolve().parents[2]
IMAGE = "G1L10 G2L20\nZ\nG13L1 G15L4 G26L5 G29L1 G33L2 G39L3 G40L1 G41L1 G42L1 G43L1\nZ\nG50L6\nZ\n"

MAP = """
 CROSS REFERENCE TABLE
  CONTROL SECTION                       ENTRY

    NAME    ORIGIN  LENGTH                NAME   LOCATION
  BCPL          00    1B30
  BCPLMAIN    1B30     200
  SYN         1D30    2970
  LEX         46A0    1A00

  LOCATION  REFERS TO SYMBOL  IN CONTROL SECTION
       10            BCPLMAIN       BCPLMAIN
 ENTRY ADDRESS       00

 TOTAL LENGTH      60A0
"""


def deck():
    os.chdir(ROOT)
    CORE.batch_password = lambda config: "OFFLINE"
    config = CORE.load_config()
    with tempfile.TemporaryDirectory() as work:
        interpreter = Path(work) / "icint20.asm"
        A["CBR3"]["prepare_interpreter"](interpreter)
        image = IMAGE + "\n".join(A["CBR3"]["WRAPPERS"]) + "\nZ\n"
        return RUN["campaign"](config, interpreter, image)


class RoundC(unittest.TestCase):
    def test_deck_shape(self):
        text, expected = deck()
        RUN["B"]["check_deck"](text, expected)
        self.assertEqual(text.count("/LN/"), 11)
        self.assertEqual(len(re.findall(r"PARM='/'", text)), 5)
        self.assertEqual(text.count("PGM=IEWL,REGION=1024K"), 2)
        self.assertEqual(text.count("GLOBAL $( ABORT:112 $)"), 2)  # blib on both paths only
        self.assertEqual(expected["LNKT"], A["OBSERVE"])
        self.assertEqual(expected["LNKD"], A["OBSERVE"])

    def test_decisions_applied(self):
        text, _ = deck()
        self.assertNotIn('NEEDS "$LOAD$"', text)          # D12
        self.assertNotIn("INCLUDE OBJ(BLIB)", text)       # D13: installed BLIB excluded
        for name in RUN["RUNTIME_OBJECTS"]:
            self.assertEqual(text.count(f" INCLUDE OBJ({name})"), 2)
        self.assertEqual(text.count(" ENTRY BCPL\n NAME CBRCOMP(R)"), 2)  # D14
        self.assertIn("PARM='NCAL,LIST,XREF,MAP'", text)
        self.assertEqual(text.count("DISP=(NEW,DELETE)"), 2)  # two job-private modules
        self.assertNotIn("NEW,KEEP", text)
        self.assertNotIn("PGM=CBRCOMP", text)

    def test_d12_requires_exactly_one_line(self):
        self.assertEqual(RUN["d12"]('SECTION "BCPL"\nNEEDS "$LOAD$"\nGET "X"\n'),
                         'SECTION "BCPL"\nGET "X"\n')
        with self.assertRaises(ValueError):
            RUN["d12"]('SECTION "BCPL"\n')

    def test_link_evaluation(self):
        segments = {"LNKT": MAP, "LNKD": MAP}
        receipt = "LNKT  X RC=0000\nLNKD  X RC=0000\n"
        ok, lines = RUN["evaluate"](segments, receipt)
        self.assertFalse(ok)  # most expected sections absent in this sample
        self.assertTrue(any("expected sections not in the module" in l for l in lines))
        self.assertTrue(any("entry address equals it" in l for l in lines))  # 00 == 00
        bad = MAP.replace("BCPLMAIN       BCPLMAIN", "BCPLMAIN       $UNRESOLVED")
        ok, lines = RUN["evaluate"]({"LNKT": bad, "LNKD": MAP}, receipt)
        self.assertTrue(any("unresolved" in l for l in lines))


if __name__ == "__main__":
    unittest.main()
