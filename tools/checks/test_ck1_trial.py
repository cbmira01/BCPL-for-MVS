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
        cls.deck = "//J JOB PASSWORD=REDACTED\n" + T["deck_body"]()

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
            word = T["classify"](Path(d), self.STEPS)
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

    def test_failed_compile_is_blocked(self):
        self.assertEqual(self.go(*report([], [("CCK", 8)]))[0][0], "BLOCKED")

    def test_no_report_is_not_run(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(T["classify"](Path(d), self.STEPS)[0], "NOT RUN")


class RoundScript(unittest.TestCase):
    def test_no_failfast_and_no_top_level_exit(self):
        text = (HERE / "run-ck1-round-a").read_text()
        for bad in ("set -e", "set -u", "pipefail", "\nexit "):
            self.assertNotIn(bad, text)

    def test_every_submitting_or_container_stage_asks_for_y(self):
        text = (HERE / "run-ck1-round-a").read_text()
        self.assertEqual(text.count('ask "Stage'), 2)
        self.assertNotIn("--allow-disruptive", text)
        self.assertNotIn("cleanup", text)


if __name__ == "__main__":
    unittest.main()
