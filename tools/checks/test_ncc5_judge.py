import importlib.machinery
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
loader = importlib.machinery.SourceFileLoader("judge_ncc5", str(ROOT / "tools/checks/judge-ncc5"))
spec = importlib.util.spec_from_loader("judge_ncc5", loader)
J = importlib.util.module_from_spec(spec)
loader.exec_module(J)


def body(job):
    return (ROOT / f"native-cambridge-compiler/jcl/{job.lower()}.jcl").read_text("ascii")


def summary(job, bad=None):
    rows = []
    for s in J.STEP.findall(body(job)):
        rc = "0008" if s == bad else ("0004" if (job, s) == ("NCCRT", "LIBCHK") else "0000")
        rows.append(f"{s:<8} PGM      RC={rc}")
    return "\n".join(rows) + "\n"


def report(job, probe="COMPILATION SUCCESSFUL", twice=False, lib=True):
    text = ""
    if job == "NCCRT":
        text += "@@STEP LIBDMP@@\ndump\n@@STEP LIBCHK@@\n"
        text += ("    BLIB          00      4B0\n" if lib else "    NCCEMPTY      00       78\n")
        text += "IEW0461  BCPLMAIN\n@@STEP CHKEND@@\n"
    elif job == "NCCAPP":
        for member, out in J.FIX:
            for path in "TD":
                tag = member[-2:] + path
                text += f"@@STEP R{tag}@@\n{out}\n" + ("" if not twice else f"{out}\n") + f"@@STEP E{tag}@@\n"
    else:
        text += f"@@STEP PROBE@@\n{probe}\n@@STEP PRBEND@@\n"
    return text


class Judge(unittest.TestCase):
    def test_predicted_results_pass(self):
        for job, probe in (("NCCRT", ""), ("NCCAPP", ""), ("NCCREB", "COMPILATION SUCCESSFUL"),
                           ("NCCMOD", "COMPILATION SUCCESSFUL NCC5MOD")):
            rep = report(job, probe)
            self.assertTrue(J.judge(job, summary(job), rep, body(job)).startswith("PASS"), job)

    def test_failures_are_caught(self):
        with self.assertRaises(J.Fail):
            J.judge("NCCRT", summary("NCCRT", bad="CLIB"), report("NCCRT"), body("NCCRT"))
        with self.assertRaises(J.Fail):
            J.judge("NCCRT", summary("NCCRT")[:-30], report("NCCRT"), body("NCCRT"))
        with self.assertRaises(J.Fail):
            J.judge("NCCRT", summary("NCCRT"), report("NCCRT", lib=False), body("NCCRT"))
        with self.assertRaises(J.Fail):
            J.judge("NCCRT", summary("NCCRT"), report("NCCRT").replace("BCPLMAIN", "GETVEC"), body("NCCRT"))
        with self.assertRaises(J.Fail):
            J.judge("NCCAPP", summary("NCCAPP"), report("NCCAPP", twice=True), body("NCCAPP"))
        with self.assertRaises(J.Fail):
            J.judge("NCCMOD", summary("NCCMOD"), report("NCCMOD", "COMPILATION SUCCESSFUL"), body("NCCMOD"))
        with self.assertRaises(J.Fail):
            J.judge("NCCREB", summary("NCCREB"), report("NCCREB", "COMPILATION SUCCESSFUL NCC5MOD"), body("NCCREB"))
        with self.assertRaises(J.Fail):
            J.judge("NCCREB", summary("NCCREB"), "", body("NCCREB"))


class Robustness(unittest.TestCase):
    def test_non_utf8_report_is_judged_not_crashed(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir=ROOT / "tools/checks") as d:
            folder = Path(d)
            (folder / "NCCRT.summary").write_text(summary("NCCRT"))
            (folder / "NCCRT.report").write_bytes(report("NCCRT").encode() + b"\xbd\xc2raw object bytes\xff\n")
            self.assertEqual(J.main(["judge", str(folder), "NCCRT"]), 0)

    def test_job_742_layout_fails_cleanly(self):
        # JOB 742 ran 17 of 18 steps because MKCHKEND was bypassed on LIBCHK's RC 4.
        rows = summary("NCCRT").splitlines()
        short = "\n".join(r for r in rows if not r.startswith("MKCHKEND")) + "\n"
        with self.assertRaises(J.Fail) as caught:
            J.judge("NCCRT", short, report("NCCRT"), body("NCCRT"))
        self.assertIn("summary steps differ", str(caught.exception))

    def test_marker_after_an_expected_rc4_step_is_not_bypassed_by_it(self):
        text = body("NCCRT")
        self.assertIn("//MKCHKEND EXEC PGM=IEBGENER,COND=(4,LT)", text)
        for label in ("MKLIBDMP", "MKLIBCHK"):
            self.assertIn(f"//{label} EXEC PGM=IEBGENER,COND=(0,NE)", text)

    def test_only_libchk_may_end_rc4(self):
        self.assertEqual(J.ALLOWED, {("NCCRT", "LIBCHK"): {"0000", "0004"}})


if __name__ == "__main__":
    unittest.main()
