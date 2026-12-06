"""Check the CBR.4 member probe deck with the real offline JCL builder."""
from pathlib import Path
import runpy
import unittest

import test_dr5_debugint_verification as dr5

PROBE = runpy.run_path(str(Path(__file__).with_name("run-cbr4-member")))


class CBR4MemberTests(unittest.TestCase):
    def test_private_csect_and_job_local_member_fixtures(self):
        builder = dr5.DebugintPrivateDeckTests()
        builder.setUp()
        self.addCleanup(builder.doCleanups)
        source = PROBE["candidate"](PROBE["IO_ASM"].read_text("ascii"))
        template = builder.folder / "template.jcl"
        builder.build(["prepare", builder.generated, template, "--test-number",
                       "942"])
        deck = PROBE["native_deck"](template.read_text("ascii"), source)
        self.assertNotIn(" INCLUDE OBJ(BCPLIO)", deck)
        self.assertIn(" INCLUDE OBJ(BCPLMAIN)", deck)
        self.assertIn("//         DD DSN=&&IOOBJ,DISP=(OLD,DELETE)", deck)
        self.assertIn("DSN=&&MEMLIB(FIRST)", deck)
        self.assertIn("DSN=&&MEMLIB(SECOND)", deck)
        self.assertIn("//MEMLIB   DD DSN=&&MEMLIB,DISP=(OLD,DELETE),", deck)
        self.assertIn("PARM='NCAL,LIST,XREF,MAP'", deck)
        self.assertTrue(all(len(row) <= 71 for row in deck.splitlines()))
        previous = -1
        for name, _ in PROBE["STEPS"]:
            index = deck.index(f"//{name} ")
            self.assertGreater(index, previous)
            previous = index

    def test_failed_go_prints_jes_and_allocation_messages(self):
        report = """  IEF142I RG942R MEM1 - STEP WAS EXECUTED - COND CODE 0000
  09.13.27 JOB 2424 IEF212I RG942R GO MEMLIB - DATA SET NOT FOUND
  IEF272I RG942R GO - STEP WAS NOT EXECUTED.
  PSW AT TIME OF ERROR  070C0000 00001234
  09.13.27 JOB 2424 CBR4MB LOOKUP FAILED BLDL
  2530           WTO 'CBR4MB LOOKUP FAILED BLDL'
  2532  IFO216      ILLEGAL OPERAND FORMAT NEAR OPERAND COLUMN 6
  IEF404I RG942R - ENDED - TIME=09.13.27
"""
        self.assertEqual(list(PROBE["failure_diagnostics"](report)), [
            "09.13.27 JOB 2424 IEF212I RG942R GO MEMLIB - DATA SET NOT FOUND",
            "IEF272I RG942R GO - STEP WAS NOT EXECUTED.",
            "PSW AT TIME OF ERROR  070C0000 00001234",
            "09.13.27 JOB 2424 CBR4MB LOOKUP FAILED BLDL",
            "2532  IFO216      ILLEGAL OPERAND FORMAT NEAR OPERAND COLUMN 6",
        ])

    def test_cannot_overlay_a_deck_twice(self):
        builder = dr5.DebugintPrivateDeckTests()
        builder.setUp()
        self.addCleanup(builder.doCleanups)
        source = PROBE["candidate"](PROBE["IO_ASM"].read_text("ascii"))
        deck = PROBE["native_deck"](builder.ordinary(), source)
        with self.assertRaisesRegex(ValueError, "expected ordinary BCPLIO link"):
            PROBE["native_deck"](deck, source)


if __name__ == "__main__":
    unittest.main()
