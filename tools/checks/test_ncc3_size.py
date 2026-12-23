from pathlib import Path
import re
import runpy
import unittest

HERE = Path(__file__).resolve().parent
S = runpy.run_path(str(HERE / "run-ncc3-size"))
L = runpy.run_path(str(HERE / "run-cbr5-limits"))


class SectionSize(unittest.TestCase):
    def test_literal_budget(self):
        for target in S["TARGETS"]:
            program = S["source"](target, L["size_source"])
            strings = re.findall(r'WRITES\("([^"]+)"\)', program)
            base = 4018 if target == 4018 else 4202
            self.assertEqual(base - sum(16 - (len(s) + 4) // 4 for s in strings), target)
            self.assertIn(f'SECTION "NC3S{target}"', program)

    def test_receipts(self):
        for n in S["TARGETS"]:
            report = f"Length = {n} words\n"
            receipt = f"JOB 777 NC3S{n}\nJOB RESULT: SUCCESS\n"
            if n > 4095:
                report += "CG error 317 at address 15: Code exceeds 4K words\n"
                receipt += "COMP ICINT20G RC=0008\n"
            else:
                receipt += "COMP ICINT20G RC=0000\nASAPP IFOX00 RC=0000\n"
            S["verify"](n, 777, report, receipt)
            for bad in (report * 2, report.replace(str(n), "4000"),
                        report + "CG error 311 at address 12: unexpected\n"):
                with self.assertRaises(ValueError):
                    S["verify"](n, 777, bad, receipt)
            for bad in (receipt.replace("777", "778"), receipt.replace("RC=0", "RC=1"),
                        receipt.replace("SUCCESS", "FAIL")):
                with self.assertRaises(ValueError):
                    S["verify"](n, 777, report, bad)
            if n > 4095:
                with self.assertRaises(ValueError):
                    S["verify"](n, 777, report.replace("317", "318"), receipt)
