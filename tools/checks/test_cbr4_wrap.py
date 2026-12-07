"""Check temporary output DDs and verifier linkage using the real JCL builder."""
from pathlib import Path
import runpy
import unittest

import test_dr5_debugint_verification as dr5

WRAP = runpy.run_path(str(Path(__file__).with_name("run-cbr4-wrap")))


class CBR4WrapTests(unittest.TestCase):
    def test_private_bcplio_and_separate_record_datasets(self):
        builder = dr5.DebugintPrivateDeckTests()
        builder.setUp()
        self.addCleanup(builder.doCleanups)
        template = builder.ordinary()
        source = WRAP["candidate"](WRAP["MEMBER"]["IO_ASM"].read_text("ascii"))
        expected = {"SYSPRINT": ["Z"], "BCPALT": ["A", "B"], "REPORT": ["Q" * 132]}
        deck = WRAP["native_deck"](template, source, expected)
        self.assertNotIn(" INCLUDE OBJ(BCPLIO)", deck)
        self.assertIn(" INCLUDE OBJ(BCPLMAIN)", deck)
        for index, dd in enumerate(expected, 1):
            self.assertIn(f"//{dd:<8} DD DSN=&&OUT{index},UNIT=SYSDA,", deck)
            self.assertIn(f"//{dd:<8} DD DSN=&&OUT{index},DISP=(OLD,DELETE)", deck)
            self.assertIn(f"DDNAME={dd},DSORG=PS,MACRF=GM,EODAD=EOD{index}", deck)
        self.assertIn("EXP6     DC    132C'Q'", deck)
        self.assertEqual(deck.count("CLC   BUF(132),EXP"), 4)
        self.assertEqual(deck.count("CLI   DONE,X'01'"), 3)
        self.assertLess(deck.index("//GO "), deck.index("//VASM "))
        self.assertLess(deck.index("//VLINK "), deck.index("//VCHK "))
        self.assertIn("COND=((0,NE,ASMAP),(0,NE,ASMFIO),\n"
                      "//             (0,NE,LKED))", deck)
        overflow = WRAP["native_deck"](template, source, None)
        self.assertNotIn("//VCHK ", overflow)
        self.assertIn("//SYSPRINT DD SYSOUT=*,", overflow)

    def test_verifier_preserves_return_code_during_register_restore(self):
        rows = WRAP["verifier"]({"SYSPRINT": ["Z"]})
        failure_exit = rows.index("BAD      L     13,OLDSAVE+4")
        self.assertEqual(rows[failure_exit - 1], "         SR    8,8")
        self.assertEqual(rows[failure_exit + 1:failure_exit + 5], [
            "         LR    15,8",
            "         L     14,12(13)",
            "         LM    0,12,20(13)",
            "         BR    14",
        ])

    def test_mixed_width_datasets_and_full_record_oracles(self):
        builder = dr5.DebugintPrivateDeckTests()
        builder.setUp()
        self.addCleanup(builder.doCleanups)
        source = WRAP["candidate"](WRAP["MEMBER"]["IO_ASM"].read_text("ascii"))
        deck = WRAP["native_deck"](builder.ordinary(), source, WRAP["FB80_TEXT"],
                                   WRAP["FB80_DD"])
        go = deck.split("//GO ", 1)[1].split("//VASM ", 1)[0]
        self.assertIn("//SYSGO    DD DSN=&&OUT2,UNIT=SYSDA,", go)
        self.assertIn("DCB=(RECFM=FB,LRECL=80,BLKSIZE=800)", go)
        self.assertEqual(go.count("DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)"), 2)
        vasm = deck.split("//VASM ", 1)[1].split("//VLINK ", 1)[0]
        self.assertEqual(vasm.count("CLC   BUF(80),EXP"), 2)
        self.assertEqual(vasm.count("CLC   BUF(132),EXP"), 3)
        self.assertIn("DC    80C'A'", vasm)
        self.assertIn("DC    C' NAME PROBE(R)'\n         DC    66C' '", vasm)
