"""Check the native FB80 panel's local decks and receipt rules."""
from pathlib import Path
import runpy
import unittest

import test_dr5_debugint_verification as dr5

FB80 = runpy.run_path(str(Path(__file__).with_name("run-cbr4-fb80")))


class NativeFB80Tests(unittest.TestCase):
    def test_each_case_keeps_fixtures_and_runtime_job_private(self):
        builder = dr5.DebugintPrivateDeckTests()
        builder.setUp()
        self.addCleanup(builder.doCleanups)
        template = builder.ordinary()
        io = FB80["io_candidate"](FB80["MEMBER"]["IO_ASM"].read_text("ascii"))
        main = FB80["main_candidate"](FB80["DEBUGINT"]["ASM"].read_text("ascii"))
        for mode in FB80["EXPECTED"]:
            with self.subTest(mode=mode):
                deck = FB80["native_deck"](template, io, main, mode)
                self.assertIn(f"PARM='{mode}'", deck)
                self.assertNotIn(" INCLUDE OBJ(BCPLMAIN)", deck)
                self.assertNotIn(" INCLUDE OBJ(BCPLIO)", deck)
                self.assertIn("LRECL=81,BLKSIZE=810", deck)
                self.assertIn("LRECL=80,BLKSIZE=800", deck)
                steps = FB80["BASE_STEPS"] + (FB80["CHECK_STEPS"] if mode == "B" else ())
                indices = [deck.index(f"//{step} ") for step, _ in steps]
                self.assertEqual(indices, sorted(indices))
                self.assertEqual(dds_are_temporary(deck), True)

    def test_receipt_uses_application_map_and_runtime_diagnostics(self):
        report = """CROSS REFERENCE TABLE
 FB80DATA  000000  000280
LOCATION  REFERS TO SYMBOL
CROSS REFERENCE TABLE
 BCPLIO    000000  001200
 BCPLMAIN  001200  000800
 BLIB      002000  000100
 BCPLREG   002100  000100
LOCATION  REFERS TO SYMBOL
 2129           WTO   'CBR4 READREC PARTIAL TEXT RECORD'
 10.03.15 JOB 1234 CBR4 READREC PARTIAL TEXT RECORD
"""
        self.assertEqual(FB80["verify"](report, "P"),
                         ["CBR4 READREC PARTIAL TEXT RECORD"])
        with self.assertRaisesRegex(ValueError, "expected 1 instances"):
            FB80["verify"](report.rsplit("\n", 2)[0], "P")


def dds_are_temporary(deck):
    for line in deck.splitlines():
        if line.startswith("//") and not line.startswith("//*") and "DSN=" in line:
            if not line.split("DSN=", 1)[1].startswith("&&") and not line.endswith(",DISP=SHR"):
                return False
    return True
