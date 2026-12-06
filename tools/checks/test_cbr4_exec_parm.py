"""Verify safe deck construction and the private startup integration off-target."""
from pathlib import Path
import runpy
import unittest

import test_dr5_debugint_verification as dr5

PROBE = runpy.run_path(str(Path(__file__).with_name("run-cbr4-exec-parm")))


class CBR4ExecParmTests(unittest.TestCase):
    def test_candidate_decodes_before_getmain_and_shares_the_start_argument(self):
        source = PROBE["candidate"]()
        self.assertLess(source.index("BAL   14,C4PDEC"), source.index("GETMAIN EC,"))
        self.assertIn("ST    1,180(12)\n         OI    45(8),X'04'", source)
        self.assertIn("L     7,180(12)", source)
        self.assertIn("LA    1,C4PIOP\n         L     15,=A(IOINIT)", source)
        self.assertIn("C4PBAD   L", source)
        self.assertIn("LA    15,88", source)

    def test_stack_size_drives_allocation_limit_paint_and_release(self):
        source = PROBE["candidate"]()
        getmain = source.index("GETMAIN EC,")
        self.assertLess(source.index("ST    9,DYNLEN"), getmain)
        self.assertIn("LA    9,GVBYTES(9)\n         LA    9,256(9)", source)
        self.assertIn("A     1,C4STACK\n         ST    1,STKLIM", source)
        self.assertIn("L     0,C4STACK\n         SRL   0,3\nSTKPAINT", source)
        self.assertIn("L     10,DYNLEN\n         FREEMAIN R,LV=(10)", source)
        self.assertIn("CH    4,=H'1024'", source)
        self.assertIn("CH    4,=H'64'", source)

    def test_stack_cases_place_region_and_literal_parm_in_the_go_step(self):
        historical = dr5.DebugintPrivateDeckTests()
        historical.setUp()
        self.addCleanup(historical.doCleanups)
        template = historical.ordinary()
        for _, parm, _, _, _, region in PROBE["STACK_CASES"]:
            with self.subTest(parm=parm, region=region):
                deck = PROBE["native_deck"](template, parm, region)
                go = deck.split("//GO       EXEC", 1)[1]
                self.assertIn(f"REGION={region}K,", go.splitlines()[0])
                if parm is not None:
                    self.assertIn(f"PARM='{parm}',", go)
                self.assertTrue(all(len(row) <= 71 for row in deck.splitlines()))

    def test_real_builder_keeps_dollars_and_spaces_on_go_card(self):
        historical = dr5.DebugintPrivateDeckTests()
        historical.setUp()
        self.addCleanup(historical.doCleanups)
        template = historical.ordinary()
        for _, parm, _, _ in PROBE["CASES"]:
            with self.subTest(parm=parm):
                deck = PROBE["native_deck"](template, parm)
                go = deck.split("//GO       EXEC", 1)[1]
                if parm is None:
                    self.assertNotIn("PARM=", go)
                else:
                    self.assertIn(f"PARM='{parm}',", go)
                self.assertIn("//BCPIN    DD DATA,DLM=ZZ\nAB\nZZ\n", go)
                self.assertNotIn(" INCLUDE OBJ(BCPLMAIN)", deck)
                self.assertTrue(all(len(row) <= 71 for row in deck.splitlines()))
        with self.assertRaises(ValueError):
            PROBE["native_deck"](template, "bad\ncard")


if __name__ == "__main__":
    unittest.main()
