"""Check live versus fixed date deck preparation and the packed-word oracle."""
from pathlib import Path
import runpy
import unittest

import test_dr5_debugint_verification as dr5

PROBE = runpy.run_path(str(Path(__file__).with_name("run-cbr4-date")))


class CBR4DateTests(unittest.TestCase):
    def test_expected_native_date_checks_the_counted_string_bytes(self):
        self.assertEqual(PROBE["date_records"]("  29 FEB 00"), [
            "CBR4 DATE >  29 FEB 00<",
            "CBR4 DATE WORDS 0B4040F2 F940C6C5 C240F0F0",
        ])
        self.assertEqual(PROBE["date_records"](None), ["CBR4 DATE UNAVAILABLE"])
        self.assertEqual(PROBE["live_date"]("JOB 937\n6 DEC 26   10:00\n"), "   6 DEC 26")

    def test_fixed_word_changes_the_clock_instruction_only(self):
        live = PROBE["candidate"](None)
        fixed = PROBE["candidate"]("0100060F")
        self.assertEqual(live.replace("         TIME  DEC\n", "         L     1,=X'0100060F'\n"),
                         fixed)
        self.assertIn("ST    1,116(12)", live)
        with self.assertRaises(ValueError):
            PROBE["candidate"]("0100060G")

    def test_live_deck_assembles_the_private_runtime(self):
        historical = dr5.DebugintPrivateDeckTests()
        historical.setUp()
        self.addCleanup(historical.doCleanups)
        deck = PROBE["native_deck"](historical.ordinary(), None)
        self.assertIn("         TIME  DEC", deck)
        self.assertIn("PARM='NCAL,LIST,XREF,MAP'", deck)
        self.assertNotIn(" INCLUDE OBJ(BCPLMAIN)", deck)


if __name__ == "__main__":
    unittest.main()
