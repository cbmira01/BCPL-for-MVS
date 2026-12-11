"""Offline checks that X46 (FLTOP) is in the repository ICINT20 source once.

The CBR.6 runners used to patch it in; after CBR.8 the source carries it and
their patch step must be a no-op.  No assembler runs here: the helper text is
the CBR.6 fragment that jobs 2494 and 3049 assembled.
"""
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "cambridge-compiler/asm/icintv20.asm"
FRAGMENT = ROOT / "cambridge-compiler/tests/cbr6/float-helper.asmfrag"
LIT = runpy.run_path(str(Path(__file__).with_name("run-cbr6-literals")))


class X46InSource(unittest.TestCase):
    def test_source_carries_the_helper_once(self):
        text = SOURCE.read_text("ascii")
        self.assertEqual(text.count(FRAGMENT.read_text("ascii")), 1)
        self.assertEqual(text.count("FLTGO    L     R8,=A(FLTREC)"), 1)
        self.assertEqual(text.count("         BE    FLTGO\n"), 1)
        self.assertEqual(text.count("FLTREC   DS    0H"), 1)
        self.assertLess(text.index("         BE    FLTGO\n"), text.index("FLTGO    L "))

    def test_dispatch_keeps_the_cbr3_anchors(self):
        text = SOURCE.read_text("ascii")
        for anchor in ("         C     R2,=F'40'\n         BE    X40",
                       "         BE    X43\n         B     INTERROR",
                       "X1       L     R2,A"):
            self.assertEqual(text.count(anchor), 1, anchor)

    def test_cbr6_patch_step_is_a_no_op_on_the_merged_source(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "icint20.asm"
            LIT["prepare_interpreter"](path)
            text = path.read_text("ascii")
        self.assertEqual(text.count("FLTREC   DS    0H"), 1)
        self.assertEqual(text.count("FLTGO    L     R8"), 1)
        self.assertEqual(text.count("=H'46'"), 0)
        self.assertEqual(text.count("CBRGO    L     R8"), 1)  # CBR.3 candidate still applies


if __name__ == "__main__":
    unittest.main()
