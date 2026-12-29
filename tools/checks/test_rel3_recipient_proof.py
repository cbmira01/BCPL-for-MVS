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
sys.path.insert(0, str(ROOT / "tools/checks"))
import render_bsl_sample  # noqa: E402
import tape_jcl  # noqa: E402
import test_ncc5_judge as T5  # noqa: E402 - realistic NCC.5 summaries and reports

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
            self.assertRegex(deck, rf"^//{name}\s+JOB\b")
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
            self.assertRegex(deck, rf"^//{name}\s+JOB\b")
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


def spool_285(job_no, first=106, last=125):
    """IEF285I SYSOUT lines as TK5 prints them: one spool data set per SYSOUT DD of the job."""
    return "".join(f"IEF285I   JES2.JOB{job_no:05d}.SO{n:04d}                         SYSOUT\n" for n in range(first, last + 1))


def realistic(member, job, job_no, ns="NT", extra=""):
    """A body, its summary (with the job header line) and a report that the NCC.5 judge accepts, plus IEF285I noise."""
    body = installed(member, ns)
    prefix = f"HERC02.BCPL.R0006{ns}"
    summary = f"JOB {job_no}  {job}\nNCC1 PRIVATE\n28 DEC 26  14.34.39 - 14.34.40\n\nSTEP       PROGRAM      RESULT\n" + T5.summary(member)
    report = (T5.report(member, "COMPILATION SUCCESSFUL" if member == "NCCREB" else "")
              + f"IEF285I   {prefix}.CAMBRIDG.LOAD                 KEPT\nIEF285I   SYS1.MACLIB   KEPT\n"
              + "IEF285I   SYS26362.T210531.RA000.JOB.R0000023   PASSED\n" + spool_285(job_no) + extra)
    return body, summary, report


class SpoolScan(unittest.TestCase):
    def test_own_spool_names_are_allowed_and_nothing_else_from_jes(self):
        report = spool_285(5819)
        self.assertEqual(M["foreign_datasets"](report, PREFIX, 5819), [])
        # another job's spool, a spool name with no known job number, and lookalikes stay foreign
        self.assertEqual(M["foreign_datasets"](report, PREFIX, 5820), sorted(f"JES2.JOB05819.SO{n:04d}" for n in range(106, 126)))
        self.assertEqual(len(M["foreign_datasets"](report, PREFIX, None)), 20)
        odd = ("IEF285I   JES2.JOB05819.SO0106.EXTRA     SYSOUT\nIEF285I   JES2.JOB05819            SYSOUT\n"
               "IEF285I   JES3.JOB05819.SO0106            SYSOUT\nIEF285I   JES2.JOB05819.XX0106            SYSOUT\n")
        self.assertEqual(len(M["foreign_datasets"](odd, PREFIX, 5819)), 4)

    def test_job_number_comes_from_the_summary_header_of_that_job(self):
        self.assertEqual(M["job_number"]("JOB 5819  R3PNTA\nNCC1 PRIVATE\n", "R3PNTA"), 5819)
        self.assertIsNone(M["job_number"]("JOB 5819  R3PNTB\n", "R3PNTA"))
        self.assertIsNone(M["job_number"]("no header\n", "R3PNTA"))


class RunJudges(unittest.TestCase):
    def judge(self, member, report=None, summary=None, job_no=5819, ns="NT", extra=""):
        body, good_summary, good_report = realistic(member, "R3PNTA", job_no, ns, extra)
        plan = {"steps": M["step_names"](body)}
        with tempfile.TemporaryDirectory() as tmp:
            M["run_judge"](f"HERC02.BCPL.R0006{ns}", member, body)("R3PNTA", plan, good_report if report is None else report,
                                                                   good_summary if summary is None else summary, Path(tmp))

    def test_the_three_native_bodies_pass_with_their_own_spool_names(self):
        for member in ("NCCRT", "NCCAPP", "NCCREB"):
            for ns in ("NT", "CB") if member != "NCCREB" else ("NT",):
                with self.subTest(member=member, ns=ns):
                    self.judge(member, ns=ns)

    def test_another_jobs_spool_or_a_bench_dataset_fails_and_both_faults_are_reported(self):
        body, summary, report = realistic("NCCRT", "R3PNTA", 5819, extra="IEF285I   HERC02.BCPL.CAMBRIDG.LOAD   KEPT\n")
        with self.assertRaises(RuntimeError) as caught:
            self.judge("NCCRT", report=report.replace("@@STEP CHKEND@@", ""), extra="")
        self.assertIn("marker CHKEND missing", str(caught.exception))
        with self.assertRaises(RuntimeError) as caught:
            self.judge("NCCRT", report=report + spool_285(5821, 1, 1))
        self.assertIn("JES2.JOB05821.SO0001", str(caught.exception))
        self.assertIn("HERC02.BCPL.CAMBRIDG.LOAD", str(caught.exception))
        with self.assertRaises(RuntimeError) as caught:      # a bad body AND a foreign name: both are named in one message
            self.judge("NCCRT", report=report.replace("@@STEP CHKEND@@", ""))
        self.assertIn("outside the installed namespace", str(caught.exception))
        self.assertIn("marker CHKEND missing", str(caught.exception))

    def test_missing_header_means_no_spool_name_is_trusted(self):
        with self.assertRaises(RuntimeError):
            self.judge("NCCRT", summary=realistic("NCCRT", "R3PNTA", 5819)[1].replace("JOB 5819  R3PNTA\n", ""))

    def test_sample_accepts_a_carriage_control_blank_and_keeps_a_near_miss(self):
        expected = [x.rstrip() for x in M["EXPECTED"].read_text().splitlines() if x.strip()]
        plan = {"steps": ["HDR0", "RUN"]}
        summary = "JOB RESULT: SUCCESS\n  HDR0     IEBGENER    RC=0000\n  RUN      PGM=*.LNK.SYSLMOD RC=0000\n"
        judge = M["sample_judge"](PREFIX, "")
        with tempfile.TemporaryDirectory() as tmp:
            judge("S", plan, "noise\n" + "\n".join(" " + x for x in expected) + "\nmore\n", summary, Path(tmp))
            broken = "noise\n" + "\n".join(expected[:3] + ["Hello?"] + expected[4:]) + "\nmore\n"
            with self.assertRaises(ValueError) as caught:
                judge("S", plan, broken, summary, Path(tmp))
            self.assertIn("sample-near-miss.txt", str(caught.exception))
            self.assertIn("Hello, World", (Path(tmp) / "sample-near-miss.txt").read_text())
            with self.assertRaises(ValueError) as caught:    # a bypassed step is named, not called a failure of "success"
                judge("S", {"steps": ["HDR0", "CMP", "RUN"]}, "\n".join(expected), summary.replace("SUCCESS", "FAILURE"), Path(tmp))
            self.assertIn("steps with no result ['CMP']", str(caught.exception))


class FailuresDoNotStopTheRest(unittest.TestCase):
    def test_one_failing_body_still_lets_the_others_run_and_the_run_fails(self):
        calls = []
        stubbed = Proof().stub

        def collect(name, deck, plan, config, folder, judge=None, limit=8):
            calls.append(name)
            self.assertRegex(deck, rf"^//{name}\s+JOB\b")
            folder.mkdir()
            report, summary = stubbed(name, plan)
            (folder / "jes.report").write_text(report)
            (folder / "jes.summary").write_text(summary)
            if name == "R3PNTA":
                raise RuntimeError("R3PNTA: pretend NCCRT failed")
            judge(name, plan, report, summary, folder)

        quiet = lambda prefix, member, body: (lambda *a: None)  # noqa: E731
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(M["main"].__globals__, {"COLLECT": collect, "run_judge": quiet, "A": {**M["A"], "gate": lambda: None}}), \
                 patch("sys.argv", ["run-rel3-recipient-proof", "--volser", VOL, "--run", "--yes", "--out", tmp]):
                self.assertEqual(1, M["main"]())
        self.assertEqual(["R3PNTR", "R3PCBR", "R3PNTA", "R3PNTB", "R3PNTC", "R3PNTD", "R3PCBA", "R3PCBB", "R3PCBC"], calls)


class Replay(unittest.TestCase):
    def test_replay_judges_only_the_saved_jobs_and_skips_the_rest(self):
        reads = M["read_jobs"](CONFIG, VOL)
        stubbed = Proof().stub
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for name in ("R3PNTR", "R3PCBR"):                 # stage 1 saved, as the bench wrote it
                report, summary = stubbed(name, reads[name][1])
                (base / name).mkdir()
                (base / name / "jes.report").write_text(report)
                (base / name / "jes.summary").write_text(summary)
                M["judge_read"](f"HERC02.BCPL.R0006{name[3:5]}")(name, reads[name][1], report, summary, base / name)
            for job, ns in (("R3PNTA", "NT"), ("R3PCBA", "CB")):   # only NCCRT of each namespace saved
                _, summary, report = realistic("NCCRT", job, 5819 if ns == "NT" else 5820, ns)
                (base / job).mkdir()
                (base / job / "jes.report").write_text(report)
                (base / job / "jes.summary").write_text(summary)
            with patch("sys.argv", ["run-rel3-recipient-proof", "--volser", VOL, "--replay", str(base)]):
                self.assertEqual(0, M["main"]())
            (base / "R3PNTA" / "jes.report").write_text((base / "R3PNTA" / "jes.report").read_text() + spool_285(5999, 1, 1))
            with patch("sys.argv", ["run-rel3-recipient-proof", "--volser", VOL, "--replay", str(base)]):
                self.assertEqual(1, M["main"]())
        with tempfile.TemporaryDirectory() as tmp, patch("sys.argv", ["run-rel3-recipient-proof", "--volser", VOL, "--replay", tmp]):
            self.assertEqual(1, M["main"]())                  # nothing saved: nothing judged, so no pass


if __name__ == "__main__":
    unittest.main()
