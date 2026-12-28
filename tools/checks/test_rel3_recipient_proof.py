"""Offline tests for tools/checks/run-rel3-recipient-proof. No JES, no MVS."""
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/distribution"))
import render_bsl_sample  # noqa: E402
import tape_jcl  # noqa: E402

M = runpy.run_path(str(ROOT / "tools/checks/run-rel3-recipient-proof"))
CONFIG = M["NCC"]["CORE"]["load_config"]()
VOL = "BC0006"
PREFIX = "HERC02.BCPL.R0006NT"


def installed(member, ns="NT"):
    """The installed form of a shipped member: the tape copy, tailored for the namespace."""
    if member == "SAMPJCL":
        text = render_bsl_sample.sample_job()
    else:
        src = (ROOT / f"native-cambridge-compiler/jcl/{member.lower()}.jcl").read_text()
        text = tape_jcl.to_tape_copy(src, member)
    return tape_jcl.tailor(text, "HERC02", f"R0006{ns}")


class Proof(unittest.TestCase):
    def test_installed_bodies_are_closed_in_their_namespace(self):
        for member in ("NCCRT", "NCCAPP", "NCCREB", "SAMPJCL"):
            M["check_body"](member, installed(member), PREFIX)

    def test_static_check_refuses_leaks(self):
        good = installed("NCCRT")
        for name, bad in (("placeholder", good + "//X DD DSN=@HLQ@.BCPL.X,DISP=SHR\n"),
                          ("bench name", good + "//X DD DSN=HERC02.BCPL.CAMBRIDG.LOAD,DISP=SHR\n"),
                          ("other namespace", good.replace(PREFIX, "HERC02.BCPL.R0006CB", 1)),
                          ("foreign dsn", good + "//X DD DSN=USER.STUFF,DISP=SHR\n")):
            with self.subTest(name), self.assertRaises(ValueError):
                M["check_body"](name, bad, PREFIX)

    def test_report_scan(self):
        ok = (f"IEF285I   {PREFIX}.CAMBRIDG.LOAD   KEPT\nIEF285I   SYS1.MACLIB   KEPT\n"
              "IEF285I   SYS26362.T210531.RA000.JOB.R0000023   PASSED\nIEF285I   SYSOUT\n")
        self.assertEqual(M["foreign_datasets"](ok, PREFIX), [])
        self.assertEqual(M["foreign_datasets"](ok + "IEF285I   HERC02.BCPL.CAMBRIDG.LOAD   KEPT\n", PREFIX),
                         ["HERC02.BCPL.CAMBRIDG.LOAD"])

    def test_sample_judge(self):
        expected = [x.rstrip() for x in M["EXPECTED"].read_text().splitlines() if x.strip()]
        plan = {"steps": ["HDR0", "RUN"]}
        summary = "JOB RESULT: SUCCESS\n  HDR0     IEBGENER    RC=0000\n  RUN      PROGRAM     RC=0000\n"
        judge = M["sample_judge"](PREFIX, "")
        with tempfile.TemporaryDirectory() as tmp:
            judge("S", plan, "noise\n" + "\n".join(expected) + "\nmore\n", summary, Path(tmp))
            for report, why in (("noise\n", "absent"), ("\n".join(expected + ["x"] + expected), "twice")):
                with self.subTest(why), self.assertRaises(ValueError):
                    judge("S", plan, report, summary, Path(tmp))
            with self.assertRaises(ValueError):
                judge("S", plan, "\n".join(expected), summary.replace("RC=0000", "RC=0008", 1), Path(tmp))

    def test_read_deck_and_namespaces(self):
        reads = M["read_jobs"](CONFIG, VOL)
        self.assertEqual(sorted(reads), ["R3PCBR", "R3PNTR"])
        self.assertEqual(len(reads["R3PNTR"][1]["keys"]), 4)
        self.assertEqual(len(reads["R3PCBR"][1]["keys"]), 3)
        self.assertIn(f"DSN={PREFIX}.CAMBRIDG.JCL(NCCREB)", reads["R3PNTR"][0])
        self.assertEqual(M["site_of"](VOL, "CB"), "R0006CB")
        with self.assertRaises(ValueError):
            M["site_of"]("X0006", "NT")

    def stub(self, name, plan):
        if name.endswith("R"):
            ns = name[3:5]
            report = "".join(f"@@R31 {label}@@\n\n" + installed(member, ns) for _, member, label in plan["keys"]) + "@@R31 END@@\n"
        else:
            report = ""
        summary = "JOB RESULT: SUCCESS\n" + "".join(f"  {s:<8} IEBGENER    RC=0000\n" for s in plan["steps"])
        return report, summary

    def test_run_end_to_end_with_stubbed_bench(self):
        calls = []

        def collect(name, deck, plan, config, folder, judge=None, limit=8):
            calls.append(name)
            folder.mkdir()
            report, summary = self.stub(name, plan)
            (folder / "jes.report").write_text(report)
            (folder / "jes.summary").write_text(summary)
            judge(name, plan, report, summary, folder)

        quiet = lambda prefix, member, body: (lambda *a: None)  # noqa: E731 - the NCC.5 judge needs a real report
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(M["main"].__globals__, {"COLLECT": collect, "run_judge": quiet, "A": {**M["A"], "gate": lambda: None}}), \
                 patch("sys.argv", ["run-rel3-recipient-proof", "--volser", VOL, "--run", "--yes", "--out", tmp]):
                self.assertEqual(0, M["main"]())
            self.assertEqual(["R3PNTR", "R3PCBR", "R3PNTA", "R3PNTB", "R3PNTC", "R3PNTD", "R3PCBA", "R3PCBB", "R3PCBC"], calls)

    def test_a_leaky_installed_body_stops_that_namespace_before_any_run(self):
        calls = []

        def collect(name, deck, plan, config, folder, judge=None, limit=8):
            calls.append(name)
            folder.mkdir()
            report, summary = self.stub(name, plan)
            report = report.replace(PREFIX, "HERC02.BCPL", 1)        # a bench name survives in the installed body
            judge(name, plan, report, summary, folder)

        with tempfile.TemporaryDirectory() as tmp:
            quiet = lambda prefix, member, body: (lambda *a: None)  # noqa: E731
            with patch.dict(M["main"].__globals__, {"COLLECT": collect, "run_judge": quiet, "A": {**M["A"], "gate": lambda: None}}), \
                 patch("sys.argv", ["run-rel3-recipient-proof", "--volser", VOL, "--run", "--yes", "--out", tmp]):
                self.assertEqual(1, M["main"]())
        # The native-only namespace leaks, so none of its bodies run; the combined namespace is judged on its own.
        self.assertEqual(["R3PNTR", "R3PCBR", "R3PCBA", "R3PCBB", "R3PCBC"], calls)

    def test_declined_stage_one(self):
        with patch.dict(M["main"].__globals__, {"COLLECT": self.fail, "A": {**M["A"], "gate": lambda: None}}), \
             patch("sys.argv", ["run-rel3-recipient-proof", "--volser", VOL, "--run", "--out", tempfile.mkdtemp()]), \
             patch("builtins.input", return_value="y"):
            self.assertEqual(1, M["main"]())


if __name__ == "__main__":
    unittest.main()
