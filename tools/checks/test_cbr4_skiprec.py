"""Verify the job-private native SKIPREC deck using the offline JCL builder."""
from pathlib import Path
import runpy
import unittest

import test_dr5_debugint_verification as dr5

PROBE = runpy.run_path(str(Path(__file__).with_name("run-cbr4-skiprec")))


class CBR4SkiprecTests(unittest.TestCase):
    def test_both_runtime_objects_and_all_fixtures_are_job_private(self):
        builder = dr5.DebugintPrivateDeckTests()
        builder.setUp()
        self.addCleanup(builder.doCleanups)
        io = PROBE["io_candidate"](PROBE["MEMBER"]["IO_ASM"].read_text("ascii"))
        main = PROBE["main_candidate"](PROBE["DEBUGINT"]["ASM"].read_text("ascii"))
        deck = PROBE["native_deck"](builder.ordinary(), io, main)
        self.assertNotIn(" INCLUDE OBJ(BCPLMAIN)", deck)
        self.assertNotIn(" INCLUDE OBJ(BCPLIO)", deck)
        for obj in ("IOOBJ", "NATOBJ"):
            self.assertIn(f"//         DD DSN=&&{obj},DISP=(OLD,DELETE)", deck)
        self.assertIn(" ST    1,104(12)", deck)
        self.assertIn(" OI    26(8),X'04'", deck)
        self.assertIn("PARM='XYZ'", deck)
        for dd in ("BCPIN", "BCPINB", "DYNIN"):
            self.assertIn(f"//{dd:<8} DD DATA,DLM=", deck)
        self.assertIn("DSN=&&MEMLIB(FIRST)", deck)
        steps = [deck.index(f"//{name} ") for name, _ in PROBE["STEPS"]]
        self.assertEqual(steps, sorted(steps))
