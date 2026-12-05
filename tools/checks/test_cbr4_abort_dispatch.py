"""Exercise the private G!3 dispatch deck and probe modes without submitting jobs."""
from pathlib import Path
import runpy
import unittest

import test_dr5_debugint_verification as dr5

PROBE = runpy.run_path(str(Path(__file__).with_name("run-cbr4-abort-dispatch")))


class CBR4AbortDispatchTests(unittest.TestCase):
    def test_all_modes_link_the_same_private_runtime(self):
        historical = dr5.DebugintPrivateDeckTests()
        historical.setUp()
        self.addCleanup(historical.doCleanups)
        template = historical.ordinary()
        source = PROBE["candidate"]()
        for _, mode, _, _ in PROBE["CASES"]:
            with self.subTest(mode=mode):
                deck = PROBE["native_deck"](template, mode)
                self.assertEqual(deck.count(source.rstrip("\n")), 1)
                self.assertIn(f"//             PARM='{mode}',\n", deck)
                self.assertIn(" INCLUDE OBJ(BLIB)", deck)
                self.assertNotIn(" INCLUDE OBJ(BCPLMAIN)", deck)
                self.assertTrue(all(len(card) <= 71 for card in deck.splitlines()))
        with self.assertRaises(ValueError):
            PROBE["native_deck"](template, "X")

    def test_candidate_branches_through_live_g3_with_a_return_fallback(self):
        source = PROBE["candidate"]()
        begin = source.index("C4ABFLT  CLI")
        end = source.index("C4ABACT  DC", begin)
        dispatch = source[begin:end]
        self.assertIn("         L     4,12(12)\n", dispatch)
        self.assertIn("         LR    9,5\n", dispatch)
        self.assertIn("         BALR  6,4\n", dispatch)
        self.assertIn("C4ABEND  LA    7,100\n         B     STOPENT\n", dispatch)
        self.assertLess(dispatch.index("MVI   C4ABACT"), dispatch.index("BALR  6,4"))


if __name__ == "__main__":
    unittest.main()
