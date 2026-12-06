"""Check private BCPLAPT deck generation and overflow-check order off-target."""
from pathlib import Path
import runpy
import unittest

import test_dr5_debugint_verification as dr5

PROBE = runpy.run_path(str(Path(__file__).with_name("run-cbr4-aptovec")))


class CBR4AptovecTests(unittest.TestCase):
    def test_active_bound_precedes_frame_writes_and_scaled_offset(self):
        source = "\n".join(PROBE["candidate"]())
        frame_write = source.index("STM   4,6,0(15)")
        compare = source.index("CLR   8,14")
        self.assertLess(source.index("L     14,APLIMIT"), compare)
        self.assertLess(source.index("SL    14,=F'36'"), compare)
        self.assertLess(compare, frame_write)
        self.assertLess(frame_write, source.index("SLL   14,2"))
        self.assertNotIn("APMAXN", source)

    def test_coroutine_binding_reuses_installed_library_and_adds_private_witness(self):
        generated = (
            "         CSECT\n         EXTRN BCPLMAIN\n"
            "         DC F'4'\n         DC F'0'\n         DC F'4'\n"
            "         DC A(L1)\nL998 EQU *\n         END\n"
        )
        listing = PROBE["bind_coroutines"](generated)
        self.assertEqual(PROBE["LIBRARY"]["exports"](listing),
                         [1, *range(289, 295), 298, 299, 300, 301])
        self.assertIn("         EXTRN C4APGET", listing)
        self.assertIn("         DC A(C4APGET)", listing)

        historical = dr5.DebugintPrivateDeckTests()
        historical.setUp()
        self.addCleanup(historical.doCleanups)
        deck = PROBE["native_deck"](historical.ordinary(), 128, "O", True)
        self.assertIn(" INCLUDE OBJ(BCPLCO)", deck)
        self.assertIn(" INCLUDE OBJ(COROUTIN)", deck)
        self.assertIn("         ENTRY C4APGET", deck)
        self.assertNotIn(" INCLUDE OBJ(BCPLAPT)", deck)
        self.assertIn("PARM='$128S$O'", deck)

    def test_private_module_is_assembled_and_linked_in_every_case(self):
        historical = dr5.DebugintPrivateDeckTests()
        historical.setUp()
        self.addCleanup(historical.doCleanups)
        template = historical.ordinary()
        for _, stack, mode, _, _ in PROBE["CASES"]:
            with self.subTest(stack=stack, mode=mode):
                deck = PROBE["native_deck"](template, stack, mode)
                parm = mode if stack is None else f"${stack}S${mode}"
                self.assertIn(f"PARM='{parm}',", deck)
                self.assertIn("EXEC PGM=IFOX00", deck)
                self.assertIn("DSN=&&APTOBJ,DISP=(OLD,DELETE)", deck)
                self.assertIn("(0,NE,ASMAPT),(0,NE,LKED)", deck)
                self.assertNotIn(" INCLUDE OBJ(BCPLAPT)", deck)
                self.assertNotIn(" INCLUDE OBJ(BCPLMAIN)", deck)
                self.assertTrue(all(len(row) <= 71 for row in deck.splitlines()))


if __name__ == "__main__":
    unittest.main()
