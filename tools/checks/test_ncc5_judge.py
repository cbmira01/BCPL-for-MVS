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
    return "\n".join(f"{s:<8} PGM      RC={'0008' if s == bad else '0000'}" for s in J.STEP.findall(body(job))) + "\n"


def report(job, probe="COMPILATION SUCCESSFUL", twice=False):
    text = ""
    if job == "NCCAPP":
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
            rep = "" if job == "NCCRT" else report(job, probe)
            self.assertTrue(J.judge(job, summary(job), rep, body(job)).startswith("PASS"), job)

    def test_failures_are_caught(self):
        with self.assertRaises(J.Fail):
            J.judge("NCCRT", summary("NCCRT", bad="CLIB"), "", body("NCCRT"))
        with self.assertRaises(J.Fail):
            J.judge("NCCRT", summary("NCCRT")[:-30], "", body("NCCRT"))
        with self.assertRaises(J.Fail):
            J.judge("NCCAPP", summary("NCCAPP"), report("NCCAPP", twice=True), body("NCCAPP"))
        with self.assertRaises(J.Fail):
            J.judge("NCCMOD", summary("NCCMOD"), report("NCCMOD", "COMPILATION SUCCESSFUL"), body("NCCMOD"))
        with self.assertRaises(J.Fail):
            J.judge("NCCREB", summary("NCCREB"), report("NCCREB", "COMPILATION SUCCESSFUL NCC5MOD"), body("NCCREB"))
        with self.assertRaises(J.Fail):
            J.judge("NCCREB", summary("NCCREB"), "", body("NCCREB"))


if __name__ == "__main__":
    unittest.main()
