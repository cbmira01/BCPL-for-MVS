"""Offline checks for the CK.1 measurement job: deck, lint, verdict rules, saved readings."""
from pathlib import Path
import runpy
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
T = runpy.run_path(str(HERE / "run-ck1-trial"))
K = runpy.run_path(str(HERE / "ck_clock.py"))
ROOT = T["ROOT"]
GOOD = "CK1 READ 0 1 2 0 3 4 5 6 0"


def report(lines, rcs, extra=""):
    body = "@@STEP RCK@@\n" + "".join(x + "\n" for x in lines) + extra
    return body, "".join(f"  {s} PGM RC={rc:04d}\n" for s, rc in rcs)


class DeckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deck = "//J JOB PASSWORD=REDACTED\n" + T["body_ck1a"]()

    def test_lint_passes_and_steps_are_ordered(self):
        steps = T["lint"](self.deck)
        self.assertEqual(steps[-3:], ["LCK", "MKRCK", "RCK"])

    def test_program_is_the_repository_file_plus_one_section_line(self):
        original = T["PROGRAM"].read_text()
        self.assertEqual(T["program_text"](), 'SECTION "CK1CLK"\n' + original)
        self.assertIn("\n" + original.rstrip() + "\nZ9\n", self.deck)

    def test_only_bcpltime_is_selected_and_bcpl_reg_is_replaced(self):
        self.assertEqual(self.deck.count("BCXSEL BCPLTIME"), 1)
        self.assertNotIn("BCXSEL BCPLQSAM", self.deck)
        self.assertNotIn("INCLUDE BOOT(BCPLREG)", self.deck)
        self.assertNotIn("BCPLCO", self.deck)

    def test_nothing_permanent_and_no_bootstrap_compiler(self):
        for bad in ("DISP=(NEW,CATLG)", "DISP=MOD", "PGM=RSTCOMP", "PGM=ICINT"):
            self.assertNotIn(bad, self.deck)
        self.assertEqual(self.deck.count("PGM=CBRCOMP"), 1)

    def test_lint_refuses_a_permanent_write(self):
        bad = self.deck.replace("DSN=&&OSEL", "DSN=HERC02.SOME.DATASET", 1)
        with self.assertRaises(ValueError):
            T["lint"](bad)

    def test_link_reads_the_object_deck_not_syspunch(self):
        """Round A (2 Jan 2027): OBJECT,NODECK never writes SYSPUNCH; reading it left BCPLTIME unresolved (LCK RC 4)."""
        self.assertNotIn("&&PUN", self.deck)
        self.assertIn("//SYSPUNCH DD DUMMY", self.deck)
        self.assertIn("//SYSLIN   DD DSN=&&OCK,DISP=(OLD,PASS)\n//         DD DSN=&&OSEL,DISP=(OLD,PASS)\n//         DD *", self.deck)
        bad = self.deck.replace("//SYSPUNCH DD DUMMY", "//SYSPUNCH DD DSN=&&PUN,UNIT=SYSDA,SPACE=(80,(1,1)),DISP=(NEW,PASS)")
        with self.assertRaises(ValueError):
            T["lint"](bad)

    def test_program_prints_what_the_reader_parses(self):
        source = T["PROGRAM"].read_text()
        self.assertIn('"CK1 READ "', source)
        self.assertIn('"CK1 DONE"', source)
        self.assertEqual(source.count("TIMESVC(1,"), 4)   # two per reading (before, after) + two in the waiter
        self.assertTrue(T["READ_LINE"].match(GOOD))
        self.assertEqual(len(K["readings"]([GOOD])), 1)


class VerdictTests(unittest.TestCase):
    STEPS = ["HDR0", "HDR1", "HDR2", "HDR3", "CCK", "ASEL", "LCK", "MKRCK", "RCK"]
    OK = [(s, 0) for s in ("CCK", "ASEL", "LCK", "RCK")]

    def go(self, rep, rec):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "jes.report").write_text(rep)
            (Path(d) / "jes.summary").write_text(rec)
            word = T["classify"](Path(d), "CK1A", self.STEPS)
            saved = (Path(d) / "readings.txt").read_text()
        return word, saved

    def test_works_and_readings_are_saved(self):
        lines = [f"CK1 READ {k} 1 2 0 3 4 5 6 0" for k in range(6)] + ["CK1 DONE"]
        (word, _), saved = self.go(*report(lines, self.OK))
        self.assertEqual(word, "WORKS")
        self.assertEqual(saved.count("CK1 READ"), 6)

    def test_fewer_than_six_readings_does_not_work(self):
        lines = [f"CK1 READ {k} 1 2 0 3 4 5 6 0" for k in range(5)] + ["CK1 DONE"]
        self.assertEqual(self.go(*report(lines, self.OK))[0][0], "DOES NOT WORK")

    def test_abend_in_the_run_does_not_work(self):
        rcs = [("CCK", 0), ("ASEL", 0), ("LCK", 0), ("RCK", 8)]
        self.assertEqual(self.go(*report([GOOD], rcs))[0][0], "DOES NOT WORK")

    def test_unresolved_link_does_not_work(self):
        rcs = [("CCK", 0), ("ASEL", 0), ("LCK", 8)]
        self.assertEqual(self.go(*report([], rcs, "IEW0461 UNRESOLVED\n"))[0][0], "DOES NOT WORK")

    def test_link_warning_rc4_is_not_a_pass(self):
        rcs = [("CCK", 0), ("ASEL", 0), ("LCK", 4)]
        word, why = self.go(*report([], rcs))[0]
        self.assertEqual(word, "DOES NOT WORK")
        self.assertIn("LCK RC=4", why)

    def test_failed_compile_is_blocked(self):
        self.assertEqual(self.go(*report([], [("CCK", 8)]))[0][0], "BLOCKED")

    def test_no_report_is_not_run(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(T["classify"](Path(d), "CK1A", self.STEPS)[0], "NOT RUN")


class ListingTests(unittest.TestCase):
    def go(self, body, rc):
        rep = "@@STEP PRT@@\n" + body
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "jes.report").write_text(rep)
            (Path(d) / "jes.summary").write_text(f"  PRT PGM RC={rc:04d}\n")
            word = T["classify"](Path(d), "CK2P", ["MKPRT", "PRT"])
            kept = (Path(d) / "parmlib.txt").read_text()
        return word, kept

    def test_listing_job_only_reads(self):
        deck = "//J JOB PASSWORD=REDACTED\n" + T["body_ck2p"]()
        T["lint_listing"](deck)
        self.assertNotIn("DISP=(NEW", deck)
        with self.assertRaises(ValueError):
            T["lint_listing"](deck.replace("DISP=SHR", "DISP=OLD"))

    def test_works_with_a_real_sized_listing_and_keeps_it(self):
        word, kept = self.go("".join(f"MEMBER LINE {i}\n" for i in range(30)), 0)
        self.assertEqual(word[0], "WORKS")
        self.assertIn("MEMBER LINE 29", kept)

    def test_empty_or_failed_listing_does_not_work(self):
        self.assertEqual(self.go("", 0)[0][0], "DOES NOT WORK")
        self.assertEqual(self.go("x\n" * 40, 8)[0][0], "DOES NOT WORK")


class RoundScript(unittest.TestCase):
    def test_no_failfast_and_no_top_level_exit(self):
        for name in ("run-ck1-round-a", "run-ck2-round-a"):
            text = (HERE / name).read_text()
            for bad in ("set -e", "set -u", "pipefail", "\nexit "):
                self.assertNotIn(bad, text, name)

    def test_ck2_pause_has_its_own_y_and_idle_check_and_always_unpauses(self):
        text = (HERE / "run-ck2-round-a").read_text()
        self.assertEqual(text.count('ask "Stage'), 3)
        self.assertIn("jes-idle --live", text)
        self.assertLess(text.index("docker pause"), text.index("docker unpause"))
        for bad in ("--allow-disruptive", "cleanup", "docker stop", "docker rm", "docker restart"):
            self.assertNotIn(bad, text)

    def test_every_submitting_or_container_stage_asks_for_y(self):
        text = (HERE / "run-ck1-round-a").read_text()
        self.assertEqual(text.count('ask "Stage'), 2)
        self.assertNotIn("--allow-disruptive", text)
        self.assertNotIn("cleanup", text)


if __name__ == "__main__":
    unittest.main()
