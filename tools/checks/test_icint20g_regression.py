"""Offline checks of the ICINT20G regression runner: no MVS job is submitted."""
from pathlib import Path
import os
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/tests/run-icint20g-regression"))
G = runpy.run_path(str(ROOT / "tools/checks/install-icint20g"))
CORE = G["COMPILER"].core


def deck():
    os.chdir(ROOT)
    CORE.batch_password = lambda config: "OFFLINE"
    config = CORE.load_config()
    with tempfile.TemporaryDirectory() as work:
        interpreter = Path(work) / "icint20.asm"
        G["interpreter_source"](interpreter)
        return (RUN["job_card"](G, interpreter, config)
                + RUN["build_deck"](G, interpreter, config, "TRIMINTCODE\nZ\n") + "//\n")


class ImageSelection(unittest.TestCase):
    def test_default_image_is_rstcomp(self):
        saved = os.environ.pop("CAMBRIDGE_ICINT20_IMAGE", None)
        try:
            other = runpy.run_path(str(ROOT / "tools/tests/run-icint20g-regression"))
        finally:
            if saved is not None:
                os.environ["CAMBRIDGE_ICINT20_IMAGE"] = saved
        self.assertEqual(other["IMAGE_NAME"], "RSTCOMP")

    def test_image_member_follows_environment(self):
        saved = os.environ.get("CAMBRIDGE_ICINT20_IMAGE")
        os.environ["CAMBRIDGE_ICINT20_IMAGE"] = "rstcomp"
        try:
            other = runpy.run_path(str(ROOT / "tools/tests/run-icint20g-regression"))
        finally:
            if saved is None:
                os.environ.pop("CAMBRIDGE_ICINT20_IMAGE")
            else:
                os.environ["CAMBRIDGE_ICINT20_IMAGE"] = saved
        self.assertEqual(other["IMAGE_NAME"], "RSTCOMP")
        os.chdir(ROOT)
        CORE.batch_password = lambda config: "OFFLINE"
        config = CORE.load_config()
        with tempfile.TemporaryDirectory() as work:
            interpreter = Path(work) / "icint20.asm"
            G["interpreter_source"](interpreter)
            text = other["build_deck"](G, interpreter, config, "TRIMINTCODE\nZ\n")
        self.assertEqual(text.count("(RSTCOMP),DISP=SHR"), 12)
        self.assertNotIn("CBR6COMP", text)


class Suite(unittest.TestCase):
    def test_manifest_check(self):
        self.assertEqual(RUN["checker"](), list(RUN["IDS"]))

    def test_deck_uses_installed_interpreter_only(self):
        text = deck()
        steps = [s for s in __import__("re").findall(r"(?m)^//(\w+) +EXEC (\S+)", text)]
        names = [s for s, _ in steps]
        for gone in ("ASM", "LKED"):
            self.assertNotIn(gone, names)
        runs = [s for s, program in steps if program.startswith("PGM=ICINT20G")]
        self.assertEqual(runs, ["GB0", "GF1", "GE4", "GE5", "GE1", "GE7", "GT8",
                                "GM1", "GN1", "GN2", "GN3", "GN4", "GN5"])
        self.assertNotIn("IEBCOMPR", text)  # SYSGO is not the code stream
        self.assertEqual(text.count("(RSTCOMP),DISP=SHR"), 12)
        self.assertEqual(text.count("DSN=HERC02.BCPL.CAMBRIDG.LOAD,DISP=SHR"), 13)
        self.assertNotIn("DISP=(NEW,KEEP)", text)
        self.assertEqual(text.count("SPACE=(TRK,(80,40))"), 12)
        self.assertNotIn("COND=((0,NE,ASM)", text)
        self.assertTrue(text.startswith("//ICIGREG "))
        for parm in ("'/LN/'", "'K/LN/'", "'F/LN/'", "'Q/LN/'"):
            self.assertIn(f"PARM={parm}", text)
        self.assertTrue(all(len(l) <= (71 if l.startswith("//") else 80) for l in text.splitlines()))

    def test_judge_passes_on_accepted_behavior(self):
        e1 = "Name not declared\nName not declared\nOCODE size = 15\nCOMPILATION FAILED\n"
        listing = 'Section "X"\nTree size 1\n' + "".join(f" DC X'{i:04d}'\n" for i in range(30)) + " CBR5APP CSECT\n"
        segs = {"GB0": "BCPL Parm = /LN/\n" + listing, "GF1": "ok",
                "GE4": "Unknown compilation option K ignored\nBCPL Parm = K/LN/\n" + listing,
                "GE5": "BCPL Parm = F/LN/\n" + listing,
                "GE1": e1, "GE7": e1.replace("OCODE size = 15\n", ""),
                "GT8": RUN["TRIM_COMPLETION"] + "\n",
                "GM1": "member not provided for GET\n",
                **{f"GN{n}": "Error in number\n" for n in range(1, 6)}}
        rcs = dict(RUN["EXPECTED_RC"])
        verdicts = RUN["judge"](segs, rcs)
        self.assertEqual({v[0] for v in verdicts.values()}, {"PASS"}, verdicts)
        segs["GF1"] = "Syntax error near line 5: Error in number"
        self.assertEqual(RUN["judge"](segs, rcs)["ig-float-literals"][0], "FAIL")
        segs["GF1"] = "ok"
        for step, cycles in (("GB0", 344407), ("GE4", 345647), ("GE5", 344476)):
            segs[step] += f" EXECUTION CYCLES = {cycles}, CODE = 0\n" + ("\n" if step == "GE4" else "")
        self.assertEqual({v[0] for v in RUN["judge"](segs, rcs).values()}, {"PASS"})
        segs["GE5"] = segs["GE5"].replace("0007", "9999")
        self.assertEqual(RUN["judge"](segs, rcs)["ig-option-f"][0], "FAIL")
        rcs = dict(RUN["EXPECTED_RC"]); segs["GT8"] = "RESULT=27"
        self.assertEqual(RUN["judge"](segs, rcs)["ig-trailing-blanks"][0], "FAIL")
        segs["GT8"] = RUN["TRIM_COMPLETION"]
        segs["GM1"] = "no such message"
        self.assertEqual(RUN["judge"](segs, rcs)["ig-missing-get"][0], "FAIL")
        segs["GM1"] = "not provided for GET"
        segs["GN3"] = "silent"
        self.assertEqual(RUN["judge"](segs, rcs)["ig-float-malformed"][0], "FAIL")
        segs["GN3"] = "Error in number"
        rcs["GN2"] = 0
        self.assertEqual(RUN["judge"](segs, rcs)["ig-float-malformed"][0], "FAIL")


class Coordinator(unittest.TestCase):
    COORD = runpy.run_path(str(ROOT / "tools/tests/run-project-regressions"))

    def test_suite_registered_last_with_matching_identities(self):
        self.assertIn("icint20g", self.COORD["SUITES"])
        suites = self.COORD["SUITES"]
        # the five original promoted suites follow it directly (later NCC and BSL suites come after them)
        self.assertEqual(suites[suites.index("icint20g") + 1], "icint20-interp")
        self.assertEqual(list(self.COORD["ICINT20G_CASES"]), list(RUN["IDS"]))
        self.assertEqual(self.COORD["suite_command"]("icint20g", {}, None, False)[-2:],
                         [str(ROOT / "tools/tests/run-icint20g-regression"), "--run"])

    def test_parse_reads_summary_and_fails_closed(self):
        import json
        root = ROOT / "workarea/icint20g-regression"
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root) as work:
            cases = [{"id": i, "status": "PASS"} for i in RUN["IDS"]]
            payload = {"schema": 1, "suite": "icint20g", "job": 1, "status": "PASS",
                       "counts": {"PASS": 9, "FAIL": 0}, "cases": cases}
            (Path(work) / "summary.json").write_text(json.dumps(payload))
            log = f"ICINT20G REGRESSION EVIDENCE: {work}\n"
            parse = self.COORD["parse_icint20g"]
            self.assertEqual(parse(log, list(RUN["IDS"]), 0)["status"], "PASS")
            with self.assertRaises(ValueError):
                parse(log, list(RUN["IDS"]), 1)
            with self.assertRaises(ValueError):
                parse(log, list(reversed(RUN["IDS"])), 0)


if __name__ == "__main__":
    unittest.main()
