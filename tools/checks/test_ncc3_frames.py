from pathlib import Path
import re
import runpy
import unittest

HERE = Path(__file__).resolve().parent
F = runpy.run_path(str(HERE / "run-ncc3-frames"))
B = runpy.run_path(str(HERE / "run-cbr7-round-b"))


class Frames(unittest.TestCase):
    def test_plans(self):
        for name, count in (("NC3FRMD", 61), ("NC3FRMT", 79)):
            plan = F["plan"](B, name)
            self.assertEqual(len(plan), count)
            self.assertEqual([k for k, v in plan.items() if v != "0000"],
                             [f"RF{i}" for i in range(1, 7)])
            self.assertEqual(list(plan.values())[-6:], ["0036"] * 6)

    def test_reports(self):
        report, _ = B["synthetic"]()
        # The older synthetic generator used the same huge word for both inputs.
        report = re.sub(r"(B2\.\w+\.40000000 .* FRAME )7FFFFFF0", r"\g<1>40000000", report)
        for name in F["JOBS"]:
            receipt = f"JOB 123 {name}\nJOB RESULT: SUCCESS\n" + "".join(
                f"{k} TEST RC={v}\n" for k, v in F["plan"](B, name).items())
            F["verify"](B, name, 123, report, receipt)
            for old, new in (("B3.C.0 ACCEPTED", "B3.C.0 NOENTRY"),
                             ("FRAME 40000000", "FRAME 7FFFFFF0"),
                             ("80000001", "80000000"), ("WRAPA:1", "WRAPA:2")):
                with self.assertRaises(ValueError):
                    F["verify"](B, name, 123, report.replace(old, new), receipt)
            for bad in (receipt.replace("0036", "0000", 1), receipt + "ABEND: detected\n",
                        receipt.replace("0000", "0036", 1)):
                with self.assertRaises(ValueError):
                    F["verify"](B, name, 123, report, bad)
