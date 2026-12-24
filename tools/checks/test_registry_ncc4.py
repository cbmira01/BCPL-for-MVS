"""Offline NCC.4 suite 020 dispatch and verdict tests. No MVS access."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
import ncc3_registry as nc3                      # noqa: E402
from test_ncc4_fixtures import R, KLSD, KLTD, Fake, planted, B, N   # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/tests/run-promoted-suite"))


class Registration(unittest.TestCase):
    def test_inventory_and_shared_job(self):
        ids = RUN["IDS"][nc3.SELFCOMP]
        self.assertEqual(ids, ("nc4-fixed-point", "nc4-applications"))
        self.assertEqual(nc3.expected_jobs(ids), ["NC4FIX"])
        self.assertEqual(RUN["selection"](nc3.SELFCOMP, ids), ids)
        with self.assertRaises(ValueError):
            RUN["selection"](nc3.SELFCOMP, ["nc4-applications"])   # one shared job: no partial runs

    def test_fixture_scripts_exist(self):
        for script in RUN["FIXTURE_SCRIPTS"][nc3.SELFCOMP]:
            self.assertTrue((ROOT / script).is_file(), script)


class Verdicts(unittest.TestCase):
    """The registry judge on a synthetic report shaped like JOB 694."""

    def judge(self, klsd=KLSD, app_ok=True):
        plan = R["tasks"](N["CORE"]["load_config"](), "Z\n")["NC4FIX"][1]
        G = R["G"]
        status = {s: "0008" if s in plan["loadcmp"] else "0000" for s in plan["steps"]}
        rows = "".join(f"  {s:<8} STEP RC={status[s]}\n" for s in plan["steps"])
        receipt = ("JOB    694 NC4FIX\nJOB RESULT: SUCCESS\nStatements flagged: 0\n"
                   "Highest severity: 0\n" + rows)
        decks = {arm: planted(d[2] == "D") for arm, _, d in plan["dumps"]}
        parts = {"LINK": "", "DUMPS": "", "LOAD": klsd + klsd + klsd + KLTD}
        for app in plan["apps"]:
            parts[app["label"]] = app["marker"] + "\n" if app_ok else "nothing\n"
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(nc3, "load", lambda script: R), \
                patch.dict(B, {"RC": Fake([(s, status[s]) for s in plan["steps"]]),
                               "MARK": Fake(plan["marks"]), "CODE": Fake(["0"] * plan["interp"])}), \
                patch.dict(R["E"]["A"], {"segments": lambda report: parts}), \
                patch.dict(G["R"], {"link_map": lambda *a: None}), \
                patch.dict(B["OBJ"], {"cards_from_report": lambda r, arm: [decks[arm][i:i + 80] for i in range(0, len(decks[arm]), 80)]}):
            (Path(tmp) / "job.txt").write_text("694\n")
            with redirect_stdout(StringIO()):
                return nc3.judge("NC4FIX", plan, "", receipt, Path(tmp))

    def test_both_verdicts_pass(self):
        self.assertEqual(self.judge(), {"nc4-fixed-point": ("PASS", ""), "nc4-applications": ("PASS", "")})

    def test_load_difference_fails_only_the_fixed_point(self):
        got = self.judge(klsd=KLSD.replace("0826357F0211109F", "0826357E0211109F"))
        self.assertEqual(got["nc4-fixed-point"][0], "FAIL")
        self.assertIn("IDR link time stamp", got["nc4-fixed-point"][1])
        self.assertEqual(got["nc4-applications"], ("PASS", ""))

    def test_wrong_application_output_fails_only_applications(self):
        got = self.judge(app_ok=False)
        self.assertEqual(got["nc4-fixed-point"], ("PASS", ""))
        self.assertEqual(got["nc4-applications"][0], "FAIL")


if __name__ == "__main__":
    unittest.main()
