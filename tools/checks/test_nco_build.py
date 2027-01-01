"""Offline checks for the NC.2 native coroutine build (suite 026): decks, oracles, bridge layout, verdicts."""
from pathlib import Path
import re
import runpy
import unittest

HERE = Path(__file__).resolve().parent
N = runpy.run_path(str(HERE / "run-nco-build"))
ROOT = N["ROOT"]
COR = ROOT / "native-cambridge-compiler/coroutines"


def deck(name):
    text, expect = N["JOBS"][name](name)
    return text, expect


class BridgeTests(unittest.TestCase):
    def test_cards_fit_column_71(self):
        for path in COR.rglob("*.asm"):
            for n, row in enumerate(path.read_text("ascii").splitlines(), 1):
                self.assertLessEqual(len(row), 71, f"{path.name}:{n}")

    def test_layout_matches_the_proven_probe(self):
        src = (COR / "nccoglb.asm").read_text("ascii")
        self.assertIn("DC    H'112'", src)
        self.assertEqual([int(x) for x in re.findall(r"DC    F'(1\d\d\d)'", src)], [1200, 1192, 1196, 1200])
        self.assertEqual(re.findall(r"DC    A\((\w+)\)", src)[:3], ["CO2INIT", "CHANGECO", "CO3DROP"])
        probe = (ROOT / "packaging/milestones/native-coroutines/nc1/nc1bind.asm").read_text("ascii")
        code = lambda t: [r.split("*")[0].rstrip() for r in t.splitlines() if not r.startswith("*")]
        self.assertEqual([r for r in code(src) if "CSECT" not in r and "END" not in r],
                         [r for r in code(probe) if "CSECT" not in r and "END" not in r])


class DeckTests(unittest.TestCase):
    def test_all_decks_lint_and_use_checked_entries(self):
        for name in N["JOBS"]:
            text, _ = deck(name)
            N["lint"](name, "//J JOB PASSWORD=REDACTED\n" + text)
            self.assertEqual(text.count("PARM='/C/'"), text.count("EXEC PGM=CBRCOMP"), name)
            self.assertNotIn("DISP=(NEW,CATLG)", text)

    def test_oracles_are_the_accepted_files(self):
        _, a = deck("NCOA")
        self.assertEqual(len(a), 7)
        for label, (case, want) in a.items():
            self.assertTrue(want, case)
        _, c = deck("NCOC")
        self.assertEqual(len(c), 2)

    def test_qsam_links_bcplco_without_bcplreg(self):
        text, _ = deck("NCOC")
        self.assertIn("INCLUDE BOOT(BCPLCO)", text)
        self.assertNotIn("INCLUDE BOOT(BCPLREG)", text)
        self.assertIn("//EXTLIB   DD DSN=HERC02.BCPL.EXT.OBJ", text)
        self.assertIn("BCXSEL BCPLQSAM", text)
        self.assertIn("DD DSN=&&PUN1,DISP=(OLD,PASS)", text)

    def test_duplicate_job_expects_rc16_and_no_case_lines(self):
        _, d = deck("NCOD")
        (case, want), = d.values()
        self.assertIsNone(want)
        self.assertIn("NCOD", N["RC16"])

    def test_probe_leaves_one_object_out_each(self):
        text, _ = N["PROBE"]["NCOP"]("NCOP")
        self.assertGreaterEqual(len(re.findall(r"LEFT OUT", text)), 5)


class VerdictTests(unittest.TestCase):
    def plan(self, name):
        text, expect = deck(name)
        return {"steps": [], "oracle": [0, expect]}, expect

    def report(self, expect, lines):
        return "".join(f"@@STEP {label}@@\n" + "".join(l + "\n" for l in lines(label, case, want))
                       for label, (case, want) in expect.items())

    def test_good_report_passes_and_wrong_output_fails(self):
        plan, expect = self.plan("NCOA")
        rec = "".join(f"{l} RC={'0000'}\n" for l in expect)
        N["B"]["RC"] = re.compile(r"(\w+) RC=(\d+)")
        report = self.report(expect, lambda l, c, w: w)
        N["check"]("NCOA", plan, report, rec, None)
        bad = self.report(expect, lambda l, c, w: w[:-1])
        with self.assertRaises((RuntimeError, ValueError)):
            N["check"]("NCOA", plan, bad, rec, None)
        with self.assertRaises((RuntimeError, ValueError)):
            N["check"]("NCOA", plan, report + "IEW0461  CO2INIT\n", rec, None)


if __name__ == "__main__":
    unittest.main()
