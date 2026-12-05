"""Exercise the job-private BLIB build and link inputs without contacting MVS."""
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

import test_dr5_debugint_verification as dr5

PROBE = runpy.run_path(str(Path(__file__).with_name("run-cbr4-compblib")))


class CBR4CompblibTests(unittest.TestCase):
    def test_header_concatenation_preserves_the_read_only_input(self):
        base = "//LIBHDR   DD DSN=TEST.BCPL.BOOT.SOURCE(LIBHDR),DISP=SHR\n"
        self.assertEqual(PROBE["library_compile_deck"](base),
                         base + "//         DD DATA,DLM=Z9\nGLOBAL $( ABORT:112 $)\nZ9\n")

    def test_real_application_builder_links_exactly_one_private_library(self):
        historical = dr5.DebugintPrivateDeckTests()
        historical.setUp()
        self.addCleanup(historical.doCleanups)
        template = historical.ordinary()
        library = "         CSECT\n         DC F'-./,),(-*,('\n         END\n"
        deck = PROBE["private_deck"](template, (library,))
        self.assertEqual(deck.count(" DSN=&&LIBOBJ,"), 2)
        self.assertEqual(deck.count("BLIB     CSECT"), 1)
        self.assertIn("         DC X'80000000'", deck)
        self.assertIn("PARM='NCAL,LIST,XREF,MAP'", deck)
        self.assertNotIn(" INCLUDE OBJ(BLIB)", deck)
        self.assertNotIn(" INCLUDE OBJ(BCPLMAIN)", deck)
        self.assertIn("(0,NE,ASMLIB),(0,NE,LKED)", deck)

    def test_negative_jobs_are_link_only_and_apply_explicit_library_counts(self):
        historical = dr5.DebugintPrivateDeckTests()
        historical.setUp()
        self.addCleanup(historical.doCleanups)
        template = historical.ordinary()
        library = "         CSECT\n         END\n"
        for libraries, count in (((), 0), ((library, library), 2)):
            with self.subTest(count=count):
                with self.assertRaisesRegex(ValueError, "exactly one library"):
                    PROBE["private_deck"](template, libraries)
                deck = PROBE["negative_deck"](template, libraries)
                self.assertEqual(deck.count("BLIB     CSECT"), count)
                self.assertEqual(deck.count("DISP=(OLD,DELETE)\n//         DD *"), 1)
                self.assertNotIn("//GO       EXEC", deck)
                self.assertNotIn(" INCLUDE OBJ(BLIB)", deck)
                self.assertIn("PARM='NCAL,LIST,XREF,MAP'", deck)
                self.assertIn("//LKED     EXEC PGM=IEWL", deck)
        with self.assertRaises(ValueError):
            PROBE["negative_deck"](template, (library,))

    def test_missing_library_matches_the_two_lines_from_job_2380(self):
        severity = "HIGHEST SEVERITY WAS 0\n" * 2
        symbol = "IEW0461  BLIB"
        followup = ("IEW0461 WARNING - SYMBOL PRINTED IS AN UNRESOLVED "
                    "EXTERNAL REFERENCE; NCAL WAS SPECIFIED, OR THE REFERENCE WAS")
        report = severity + symbol + "\n" + followup
        self.assertEqual(PROBE["verify_negative"](report, False), f"{symbol} | {followup}")
        for invalid in (severity + symbol, report.replace("BLIB", "OTHER"),
                        report.replace("UNRESOLVED EXTERNAL", "DUPLICATE")):
            with self.assertRaises(ValueError):
                PROBE["verify_negative"](invalid, False)

    def test_dual_library_link_has_no_required_iewl_diagnostic(self):
        report = "HIGHEST SEVERITY WAS 0\n" * 4
        self.assertIn("accepted both", PROBE["verify_negative"](report, True))
        with self.assertRaises(ValueError):
            PROBE["verify_negative"](report.rstrip().rsplit("\n", 1)[0], True)

    def test_expected_nonzero_go_keeps_preceding_steps_at_zero(self):
        receipt = PROBE["COMMON"]["receipt"]
        with tempfile.TemporaryDirectory() as folder:
            def summary(args, log, env):
                self.assertIn("100", args)
                return 0, (
                    "JOB 2374 RG909R\nJOB RESULT: SUCCESS\nHIGHEST RC: 0100\n"
                    f"LKED IEWL RC={self.link_rc}\nGO  RC=0100\n"
                )

            with patch.dict(receipt.__globals__,
                            {"command": summary, "run": lambda *args: "REPORT"}):
                self.link_rc = "0000"
                steps = [("LKED", "IEWL"), ("GO", None)]
                self.assertEqual(receipt(Path(folder), "2374", "RG909R", steps, {},
                                         last_rc=100), "REPORT")
                self.link_rc = "0004"
                with self.assertRaises(ValueError):
                    receipt(Path(folder), "2374", "RG909R", steps, {}, last_rc=100)


if __name__ == "__main__":
    unittest.main()
