import importlib.machinery
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
loader = importlib.machinery.SourceFileLoader("run_bsl0_spike", str(ROOT / "tools/checks/run-bsl0-spike"))
spec = importlib.util.spec_from_loader("run_bsl0_spike", loader)
S = importlib.util.module_from_spec(spec)
loader.exec_module(S)


def tasks():
    return S.prepare(S.N["CORE"]["load_config"]())


def summary(plan, bad=None, dup=False):
    rows = []
    for s in plan["steps"]:
        rc = 8 if s == bad else (16 if dup and s == "RD" else 0)
        rows.append(f"{s:<8} PGM      RC={rc:04d}")
    return "\n".join(rows) + "\n"


def report(lines):
    return "".join(f"@@STEP {k}@@\n{v}\n" for k, v in lines.items())


class DeckTests(unittest.TestCase):
    def test_two_jobs_under_step_limit_with_no_bootstrap(self):
        t = tasks()
        self.assertEqual(list(t), ["BSL0A", "BSL0B"])
        for name, (deck, plan) in t.items():
            self.assertLessEqual(len(plan["steps"]), 255)
            for word in S.FORBIDDEN:
                self.assertNotRegex(deck, rf"PGM={word}\b")

    def test_job_a_covers_both_paths_orders_and_selective(self):
        deck, plan = tasks()["BSL0A"]
        for step in ("CMD", "CMT", "HMT", "LA", "LB", "LC", "LS", "RA", "RB", "RC", "RS"):
            self.assertIn(step, plan["steps"])
        self.assertIn("INCLUDE OBJ(NCCTEMPT)", deck)          # selective link uses the empty table
        self.assertIn("DC    A(BSLSPKA)", deck)

    def test_job_b_lists_both_sections(self):
        deck, plan = tasks()["BSL0B"]
        self.assertIn("EXTRN BSLSPKA,BSLSPKX", deck)
        self.assertEqual(plan["oracle"][0], 16)

    def test_sources_use_no_site_names(self):
        for path in (ROOT / "bcpl-standard-library").rglob("*"):
            if path.is_file() and path.suffix in (".bcpl", ".yaml", ".h"):
                self.assertNotIn("HERC02", path.read_text("ascii"), path)

    def test_expected_values_match_independent_arithmetic(self):
        app = (S.SPIKE / "bslapp.bcpl").read_text("ascii")
        self.assertIn("BSLSPK1(20,3)=26", app)       # 20 + 2*3
        self.assertIn("BSLSPIKETWO(7)=49", app)      # 7*7
        self.assertIn("BSLSPIKETHR(7)=343", app)     # 7*7*7
        self.assertEqual((20 + 2 * 3, 7 * 7, 7 ** 3), (26, 49, 343))


class JudgeTests(unittest.TestCase):
    def good_a(self):
        return report({"RA": S.PASS_LINE, "EA": "", "RB": S.PASS_LINE, "EB": "", "RC": S.PASS_LINE,
                       "EC": "", "RS": S.SEL_LINE, "ES": ""})

    def test_pass(self):
        _, plan = tasks()["BSL0A"]
        S.judge("BSL0A", plan, self.good_a(), summary(plan), None)

    def test_missing_pass_line_fails(self):
        _, plan = tasks()["BSL0A"]
        bad = self.good_a().replace(S.PASS_LINE, "", 1)
        with self.assertRaises(Exception):
            S.judge("BSL0A", plan, bad, summary(plan), None)

    def test_step_failure_fails(self):
        _, plan = tasks()["BSL0A"]
        with self.assertRaises(Exception):
            S.judge("BSL0A", plan, self.good_a(), summary(plan, bad="LB"), None)

    def test_unresolved_link_fails(self):
        _, plan = tasks()["BSL0A"]
        with self.assertRaises(Exception):
            S.judge("BSL0A", plan, self.good_a() + "IEW0461 X\n", summary(plan), None)

    def test_duplicate_rejection(self):
        _, plan = tasks()["BSL0B"]
        S.judge("BSL0B", plan, report({"RD": "STARTUP REJECTED"}), summary(plan, dup=True), None)
        with self.assertRaises(Exception):
            S.judge("BSL0B", plan, report({"RD": S.PASS_LINE}), summary(plan, dup=True), None)
        with self.assertRaises(Exception):      # RC 0 means the duplicate was not rejected
            S.judge("BSL0B", plan, report({"RD": ""}), summary(plan), None)


if __name__ == "__main__":
    unittest.main()
