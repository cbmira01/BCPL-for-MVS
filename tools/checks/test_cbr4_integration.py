"""Check that both integration links use the same private runtime sources."""
from pathlib import Path
import runpy
import unittest

import test_dr5_debugint_verification as dr5

INTEGRATED = runpy.run_path(str(Path(__file__).with_name("run-cbr4-integration")))
LIBRARY = "         CSECT\n         END\n"


class CBR4IntegrationTests(unittest.TestCase):
    def test_normal_fb80_member_and_coroutine_jobs_share_private_inputs(self):
        builder = dr5.DebugintPrivateDeckTests()
        builder.setUp()
        self.addCleanup(builder.doCleanups)
        template = builder.ordinary()
        io, main, apt = INTEGRATED["core"]()
        base = INTEGRATED["SKIP"]["private_runtime_deck"](template, io, main)
        decks = (
            INTEGRATED["with_parm"](INTEGRATED["with_objects"](base, apt, LIBRARY), "$128S$XY"),
            INTEGRATED["with_objects"](INTEGRATED["FB80"]["native_deck"](
                template, io, main, "B"), apt, LIBRARY),
            INTEGRATED["with_objects"](INTEGRATED["SKIP"]["native_deck"](
                template, io, main), apt, LIBRARY),
            INTEGRATED["with_parm"](INTEGRATED["with_objects"](
                base, apt, LIBRARY, coroutine=True), "$128S$O"),
        )
        for deck in decks:
            for obj in ("BCPLMAIN", "BCPLIO", "BCPLAPT", "BLIB"):
                self.assertNotIn(f" INCLUDE OBJ({obj})", deck)
            for obj in ("IOOBJ", "NATOBJ", "APTOBJ", "LIBOBJ"):
                self.assertEqual(deck.count(f"DD DSN=&&{obj},DISP=(OLD,DELETE)"), 1)
            self.assertEqual(deck.count("BLIB     CSECT"), 1)
            self.assertIn(" INCLUDE OBJ(BCPLRGS)", deck)
            self.assertIn(" INCLUDE OBJ(BCPLREG)", deck)
            self.assertIn(" OI    310(8),X'04'", deck)
            self.assertIn(" OI    45(8),X'04'", deck)
            self.assertIn(" OI    29(8),X'04'", deck)
            self.assertIn(" OI    24(8),X'04'", deck)
            self.assertTrue(all(len(row) <= 80 for row in deck.splitlines()))
        self.assertNotIn(" INCLUDE OBJ(BCPLCO)", decks[0])
        self.assertIn(" INCLUDE OBJ(COROUTIN)\n INCLUDE OBJ(BCPLCO)\n", decks[3])

    def test_both_bcpl_applications_declare_the_same_core_services(self):
        for name in ("blib", "compblib"):
            original = (INTEGRATED["FIXTURES"] / f"{name}.bcpl").read_text("ascii")
            integrated = INTEGRATED["application"](original)
            self.assertEqual(integrated.count("STOP:30"), 1)
            self.assertEqual(integrated.count("DATE:29"), 1)
            self.assertEqual(integrated.count("$( CHECKCORE(ARG)"), 1)
            self.assertIn("APTOVEC(EXERCISE,20000)", integrated)

    def test_receipt_requires_the_registrar_csects(self):
        report = """CROSS REFERENCE TABLE
 BCRG0954  000000  000280
 BCPLMAIN  000280  000800
 BLIB      001080  000200
 BCPLREG   001280  000100
 BCPLIO    001380  004000
 BCPLAPT   005380  000300
 RGINIT    005680  000500
 RGFINI    005B80  000300
LOCATION  REFERS TO SYMBOL
AUTHORIZATION CODE IS
 CBR4 INTEGRATED PARMS STACK APTOVEC OK
"""
        expected = ["CBR4 INTEGRATED PARMS STACK APTOVEC OK"]
        self.assertEqual(INTEGRATED["markers"](report, 954, expected), expected)
        with self.assertRaisesRegex(ValueError, "expected one IEWL RGFINI"):
            INTEGRATED["markers"](report.replace("RGFINI", "OTHER"), 954, expected)
