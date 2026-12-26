"""Offline BSL.3 suite 023 dispatch and verdict tests. No MVS access."""
from pathlib import Path
import runpy
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ncc3_registry as nc3                      # noqa: E402
import test_bsl3 as T                            # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/tests/run-promoted-suite"))


def config():
    return runpy.run_path(str(ROOT / "tools/checks/prepare-ncc1-startup.py"))["CORE"]["load_config"]()


class Registration(unittest.TestCase):
    def test_two_identities_one_job_each(self):
        ids = RUN["IDS"][nc3.BSL3]
        self.assertEqual(ids, ("bsl3-direct", "bsl3-text"))
        self.assertEqual(nc3.expected_jobs(ids), list(nc3.BSL3_JOBS))
        self.assertEqual(RUN["selection"](nc3.BSL3, ["bsl3-text"]), ("bsl3-text",))

    def test_fixture_scripts_exist(self):
        for script in RUN["FIXTURE_SCRIPTS"][nc3.BSL3]:
            self.assertTrue((ROOT / script).is_file(), script)

    def test_decks_pass_the_promoted_jcl_check_and_have_a_redacted_card(self):
        out = Path(tempfile.mkdtemp(dir=ROOT / "tools/checks"))
        try:
            got = list(nc3.decks(config(), out, nc3.IDS[nc3.BSL3]))
        finally:
            out.rmdir()
        self.assertEqual([g[0] for g in got], list(nc3.BSL3_JOBS))
        for name, deck, plan, limit in got:
            self.assertEqual(deck.count("PASSWORD="), 1)
            self.assertEqual(limit, 0)
            red = deck.replace(deck[deck.index("PASSWORD="):].split(",")[0], "PASSWORD=REDACTED", 1)
            RUN["check_jcl"](red, plan["steps"])

    def test_no_site_name_in_the_library_data_of_the_decks(self):
        # HERC02 appears only in the job's own dataset names, never in a library source or header
        for path in (ROOT / "bcpl-standard-library").rglob("*"):
            if path.is_file() and path.name != "README.md":
                self.assertNotIn("HERC02", path.read_text("ascii"), path)


class Verdicts(unittest.TestCase):
    def judge(self, job, bad=None, extra=None):
        deck, plan = T.tasks()[job]
        plan = dict(plan)
        out = dict(plan["oracle"][1])
        out.update(extra or {})
        receipt = f"JOB   750 {job}\nJOB RESULT: SUCCESS\n" + T.summary(plan, bad)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "job.txt").write_text("750\n")
            return nc3.judge(job, plan, T.report(out), receipt, Path(tmp))

    def test_predicted_results_pass(self):
        self.assertEqual(self.judge("BSL3A"), {"bsl3-direct": ("PASS", "")})
        self.assertEqual(self.judge("BSL3B"), {"bsl3-text": ("PASS", "")})

    def test_failures_are_reported_per_identity(self):
        self.assertEqual(self.judge("BSL3A", bad="CM2")["bsl3-direct"][0], "FAIL")
        got = self.judge("BSL3B", extra={"RN1": "BSL3 SORT1 FAIL 30\nBSL3 FAIL 7"})
        self.assertEqual(got["bsl3-text"][0], "FAIL")


if __name__ == "__main__":
    unittest.main()
