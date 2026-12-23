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
            words = {4018: 4018, 4094: 4094, 4095: 4096, 4096: 4096, 4202: 4202}[n]
            report = f"Length = {words} words\n"
            receipt = f"JOB 777 NC3S{n}\nJOB RESULT: SUCCESS\n"
            if n >= 4095:
                report += f"CG error 317 at address {words}: Code exceeds 4K words - section must be split\n"
                receipt += "COMP ICINT20G RC=0008\n"
            else:
                receipt += "COMP ICINT20G RC=0000\nASAPP IFOX00 RC=0000\n"
            S["verify"](n, 777, report, receipt)
            for bad in (report * 2, report.replace(str(words), "4000"),
                        report + "CG error 311 at address 12: unexpected\n"):
                with self.assertRaises(ValueError):
                    S["verify"](n, 777, bad, receipt)
            for bad in (receipt.replace("777", "778"), receipt.replace("RC=0", "RC=1"),
                        receipt.replace("SUCCESS", "FAIL")):
                with self.assertRaises(ValueError):
                    S["verify"](n, 777, report, bad)
            if n >= 4095:
                with self.assertRaises(ValueError):
                    S["verify"](n, 777, report.replace("317", "318"), receipt)

    def test_alignment_and_bypass(self):
        receipt = "JOB 648  NC3S4095\nCOMP ICINT20G RC=0008\nJOB RESULT: SUCCESS\n"
        report = ("Length = 4096 words\n"
                  "CG error 317 at address 4096: Code exceeds 4K words - section must be split\n")
        for bad in (report.replace("Length = 4096", "Length = 4095"),
                    report.replace("address 4096", "address 4095"),
                    report.replace(" - section must be split", "")):
            with self.assertRaises(ValueError):
                S["verify"](4095, 648, bad, receipt)
        with self.assertRaises(ValueError):
            S["verify"](4095, 648, report, receipt.replace("SUCCESS", "FAILURE") + "BYPASSED\n")
