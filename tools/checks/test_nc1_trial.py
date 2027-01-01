"""Offline checks for the NC.1 trial (native coroutines): decks, oracles, verdict rules, hand-built section."""
from pathlib import Path
import re
import runpy
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
T = runpy.run_path(str(HERE / "run-nc1-trial"))
ROOT = T["ROOT"]


def fake_config():
    return {}


class DeckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = T["sources"]()
        cls.decks = {n: f(cls.src) for n, f in T["JOBS"].items()}

    def test_lint(self):
        for name, deck in self.decks.items():
            T["lint"](name, "//J JOB PASSWORD=REDACTED\n" + deck)

    def test_checked_compiles_and_no_permanent_write(self):
        for deck in self.decks.values():
            self.assertEqual(deck.count("PARM='/C/'"), deck.count("EXEC PGM=CBRCOMP"))
            self.assertNotIn("DISP=(NEW,CATLG)", deck)
            self.assertNotIn("DISP=MOD", deck)

    def test_library_source_is_the_repository_file_plus_section_line(self):
        original = (ROOT / "bootstrap-toolchain/library/coroutines.bcpl").read_text()
        self.assertEqual(self.src["LIB"][0], 'SECTION "NCCOROUT"\n' + original)

    def test_oracles_are_the_accepted_files(self):
        self.assertEqual(T["oracle"]("RL1")[-1], "CO3BCPL PASS")
        self.assertEqual(len(T["oracle"]("RL1")), 8)
        self.assertEqual(len(T["oracle"]("RL2")), 21)
        self.assertEqual(T["oracle"]("RQS"), ["BCPLQSAM Q4 QUERY CARRIAGE PASS"])

    def test_bcplco_only_where_expected_and_qsam_replaces_bcplreg(self):
        self.assertEqual(self.decks["NC1A"].count(" INCLUDE BOOT(BCPLCO)"), 2)
        self.assertEqual(self.decks["NC1B"].count(" INCLUDE BOOT(BCPLCO)"), 2)
        self.assertNotIn("BCPLCO", self.decks["NC1C"])
        self.assertEqual(self.decks["NC1D"].count(" INCLUDE BOOT(BCPLCO)"), 1)
        self.assertNotIn("INCLUDE BOOT(BCPLREG)", self.decks["NC1D"])
        self.assertNotIn("INCLUDE BOOT(BCPLREG)", self.decks["NC1C"])
        self.assertIn("INCLUDE BOOT(BCPLREG)", self.decks["NC1A"])
        self.assertIn("BCXSEL BCPLQSAM", self.decks["NC1C"])

    def test_assembler_steps_list_their_messages(self):
        for deck in self.decks.values():
            self.assertNotIn("NODECK,NOLIST", deck)

    def test_column_72_is_caught(self):
        """Round A's ABD step failed with a 72-column comment card; lint must refuse such a deck."""
        deck = "//J JOB PASSWORD=REDACTED\n" + self.decks["NC1B"]
        bad = deck.replace("* 40-byte prefix", "* " + "x" * 75 + " 40-byte prefix", 1)
        self.assertNotEqual(bad, deck)
        with self.assertRaises(ValueError):
            T["lint"]("NC1B", bad)

    def test_sources_fit_71_columns(self):
        for path in (ROOT / "packaging/milestones/native-coroutines/nc1").glob("*.asm"):
            self.assertTrue(all(len(r) <= 71 for r in path.read_text().splitlines()), path.name)

    def test_probe_b_is_only_in_job_b(self):
        self.assertNotIn("NCCOGLB", self.decks["NC1A"])
        self.assertIn("NCCOGLB", self.decks["NC1B"])

    def test_control_runs_before_predicted_abend(self):
        steps = T["STEP"].findall(self.decks["NC1A"])
        self.assertLess(steps.index("RCT"), steps.index("RL1"))
        self.assertEqual(steps[-1], "RL1")


class HandBuiltSection(unittest.TestCase):
    """The layout BCPLSECT imports (bcplsect.asm SCIMPORT), checked by arithmetic, not by assembling."""

    def test_layout(self):
        rows = [r for r in (ROOT / "packaging/milestones/native-coroutines/nc1/nc1bind.asm").read_text().splitlines()
                if not r.startswith("*")]
        size = 0
        marks = {}
        for r in rows:
            m = re.match(r"(\w*)\s+(DC|L|BR)\s+(.*)", r)
            if not m:
                continue
            label, op, arg = m.groups()
            if label:
                marks[label] = size
            if op == "L":
                size += 4
            elif op == "BR":
                size += 2
            elif arg.startswith("10X"):
                size += 10
            elif arg.startswith("28X"):
                size += 28
            elif arg.startswith("H'112'") or arg.startswith("H'0'"):
                size += 2
            elif arg.startswith("H'0,0'"):
                size += 4
            else:
                size += 4
        self.assertEqual(size, 112)
        self.assertEqual(size % 8, 0)
        self.assertTrue(48 <= size <= 16380)
        self.assertEqual((marks["S298"], marks["S299"], marks["S300"]), (40, 52, 64))
        self.assertTrue(all(marks[s] % 2 == 0 and 40 <= marks[s] < 80 for s in ("S298", "S299", "S300")))
        text = "\n".join(rows)
        for number in (298, 299, 300):
            self.assertIn(f"F'{number * 4}'", text)
        self.assertIn("F'1200'\n         DC    F'0'", text)          # sentinel: largest offset, address 0


def report(label_lines, rcs, extra=""):
    body = "".join(f"@@STEP {l}@@\n" + "".join(x + "\n" for x in lines) for l, lines in label_lines)
    receipt = "".join(f"  {s} PGM RC={rc:04d}\n" for s, rc in rcs)
    return body + extra, receipt


class Diagnostics(unittest.TestCase):
    def test_failed_job_prints_messages_and_xref(self):
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "jes.report").write_text(
                "IFO0123 some assembler error\nplain\n  IEW0461  CO2INIT\n 39F0 CO2INIT $UNRESOLVED\n"
                "PSW AT ENTRY TO ABEND  078D2000 000AD8B2\n")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                T["diagnose"](Path(d))
            text = (Path(d) / "diagnostics.txt").read_text()
        for needle in ("IFO0123", "IEW0461", "$UNRESOLVED", "PSW AT ENTRY", "CO2INIT"):
            self.assertIn(needle, text)
        self.assertIn("diagnostics", buf.getvalue())


class Verdicts(unittest.TestCase):
    def go(self, job, label, rep, rec):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "jes.report").write_text(rep)
            (Path(d) / "jes.summary").write_text(rec)
            steps = T["STEP"].findall(T["JOBS"][job](T["sources"]()))
            return T["classify"](Path(d), job, steps)

    def test_predicted_shipped_outcome(self):
        rep, rec = report([("RCT", ["NC1 CTL PASS"]), ("RL1", [])],
                          [("CLB", 0), ("CL1", 0), ("LCT", 0), ("RCT", 0), ("LL1", 0)],
                          "IEA995I SYMPTOM DUMP OUTPUT SYSTEM COMPLETION CODE=0C4\n")
        rows = self.go("NC1A", "RL1", rep, rec)
        self.assertEqual([r[2] for r in rows], ["WORKS", "DOES NOT WORK"])

    def test_probe_passes_with_exact_oracle(self):
        rcs = [(s, 0) for s in ("CLB", "CL1", "CL2", "ABD", "ATB", "LL1", "RL1", "LL2", "RL2")]
        rep, rec = report([("RL1", T["oracle"]("RL1")), ("RL2", T["oracle"]("RL2"))], rcs)
        self.assertEqual([r[2] for r in self.go("NC1B", "RL1", rep, rec)], ["WORKS", "WORKS"])

    def test_extra_or_missing_line_is_not_a_pass(self):
        rcs = [(s, 0) for s in ("CLB", "CL1", "CL2", "ABD", "ATB", "LL1", "RL1", "LL2", "RL2")]
        bad = T["oracle"]("RL1")[:-1]
        rep, rec = report([("RL1", bad), ("RL2", T["oracle"]("RL2"))], rcs)
        self.assertEqual([r[2] for r in self.go("NC1B", "RL1", rep, rec)], ["DOES NOT WORK", "WORKS"])

    def test_link_failure_and_blocked_compile(self):
        rep, rec = report([("RQS", [])], [("CQS", 0), ("ASEL", 0), ("LQS", 8)], "IEW0461 UNRESOLVED\n")
        self.assertEqual(self.go("NC1C", "RQS", rep, rec)[0][2], "DOES NOT WORK")
        rep, rec = report([("RQS", [])], [("CQS", 8)])
        self.assertEqual(self.go("NC1C", "RQS", rep, rec)[0][2], "BLOCKED")

    def test_no_report_is_not_run(self):
        with tempfile.TemporaryDirectory() as d:
            rows = T["classify"](Path(d), "NC1C", ["CQS"])
        self.assertEqual(rows[0][2], "NOT RUN")


if __name__ == "__main__":
    unittest.main()
