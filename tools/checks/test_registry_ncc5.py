"""Offline NCC.5 suite 021 dispatch and verdict tests. No MVS access."""
from pathlib import Path
import re
import runpy
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ncc3_registry as nc3                      # noqa: E402
import test_ncc5_judge as T                      # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/tests/run-promoted-suite"))
JOBS = nc3.BUILD_JOBS


def config():
    return runpy.run_path(str(ROOT / "tools/checks/prepare-ncc1-startup.py"))["CORE"]["load_config"]()


class Registration(unittest.TestCase):
    def test_inventory_one_job_per_identity(self):
        ids = RUN["IDS"][nc3.BUILD]
        self.assertEqual(ids, ("nc5-library", "nc5-applications", "nc5-rebuild", "nc5-source-change"))
        self.assertEqual(nc3.expected_jobs(ids), list(JOBS))
        self.assertEqual(RUN["selection"](nc3.BUILD, ids), ids)
        self.assertEqual(RUN["selection"](nc3.BUILD, ["nc5-rebuild"]), ("nc5-rebuild",))

    def test_no_bootstrap_prerequisites(self):
        self.assertNotIn("rstcomp", nc3.BUILD_REQUIRES.split())
        self.assertNotIn("icint20g", nc3.BUILD_REQUIRES.split())

    def test_fixture_scripts_exist(self):
        for script in RUN["FIXTURE_SCRIPTS"][nc3.BUILD]:
            self.assertTrue((ROOT / script).is_file(), script)

    def test_decks_are_the_checked_in_jobs_with_a_redacted_card(self):
        out = Path(tempfile.mkdtemp(dir=ROOT / "tools/checks"))
        try:
            got = list(nc3.decks(config(), out, nc3.IDS[nc3.BUILD]))
        finally:
            out.rmdir()
        self.assertEqual([g[0] for g in got], list(JOBS))
        for name, deck, plan, limit in got:
            self.assertTrue(deck.startswith(f"//{name} "), name)
            self.assertEqual(deck.count("PASSWORD="), 1)
            self.assertEqual(limit, 4 if name == "NCCRT" else 0)
            self.assertEqual(plan["steps"], T.J.STEP.findall(T.body(name)))
            long = [l for l in deck.splitlines() if len(l) > (71 if l.startswith("//") else 80)]
            self.assertEqual([l[:20] for l in long if "PASSWORD=" not in l], [], name)  # the card is redacted by run()
            RUN["check_jcl"](re.sub(r"(?m)^(// +USER=[^,\n]+,PASSWORD=)[^,\n]+,", r"\g<1>REDACTED,", deck), plan["steps"])


class Verdicts(unittest.TestCase):
    def judge(self, job, probe="", **kw):
        plan = {"steps": T.J.STEP.findall(T.body(job)), "body": T.body(job)}
        receipt = f"JOB   750 {job}\nJOB RESULT: SUCCESS\n" + T.summary(job, kw.get("bad"))
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "job.txt").write_text("750\n")
            return nc3.judge(job, plan, T.report(job, probe, **{k: v for k, v in kw.items() if k != "bad"}),
                             receipt, Path(tmp))

    def test_predicted_results_pass(self):
        for job, probe in (("NCCRT", ""), ("NCCAPP", ""), ("NCCREB", "COMPILATION SUCCESSFUL"),
                           ("NCCMOD", "COMPILATION SUCCESSFUL NCC5MOD")):
            self.assertEqual(self.judge(job, probe), {nc3.GROUPS[job][0]: ("PASS", "")}, job)

    def test_failures_are_reported_per_identity(self):
        for job, probe, kw in (("NCCRT", "", {"lib": False}), ("NCCAPP", "", {"twice": True}),
                               ("NCCMOD", "COMPILATION SUCCESSFUL", {}), ("NCCREB", "", {"bad": "G2BC"})):
            (status, reason), = self.judge(job, probe, **kw).values()
            self.assertEqual(status, "FAIL", job)
            self.assertTrue(reason, job)


if __name__ == "__main__":
    unittest.main()
