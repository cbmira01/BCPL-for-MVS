import re
import runpy
import unittest
from pathlib import Path

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-startup")))
N = R["N"]


class Execution(unittest.TestCase):
    def test_all_decks(self):
        config = N["CORE"]["load_config"]()
        blob = bytes(range(256))*5
        count = 0
        for name, (_, plan) in R["B"]["build_plans"](config).items():
            if name == "NCC1MISS":
                continue
            for step, entry, _ in plan["links"]:
                count += 1
                deck = R["render"](config, f"NCC1X{count:02d}", step, entry, blob)
                self.assertEqual(bytes.fromhex("".join(re.findall(
                    r"(?m)^ +DC +X'([A-F0-9]{40})'$", deck))), blob)
                self.assertEqual(deck.count("COND=(0,NE)"), 8)
                self.assertNotIn("ICINT20G", deck)
                self.assertNotIn("CBRCOMP", deck)
                self.assertIn("PASSWORD=REDACTED", deck)
                self.assertTrue(all("DISP=SHR" in line for line in deck.splitlines()
                                    if "DSN=" in line and "&&" not in line))
        self.assertEqual(count, 13)

    def test_bad_cards(self):
        for blob in (b"", bytes(79), bytes(81)):
            with self.assertRaises(ValueError):
                R["encode"](blob)

    def test_verdicts(self):
        report = ("@@STEP LINK@@\n CONTROL SECTION ENTRY\n  NCCFIRST 000000 000050\n"
                  " LOCATION REFERS TO SYMBOL\n ENTRY ADDRESS 000000\n@@STEP RUN@@\n")
        steps = "ASLOAD LKLOAD RESTORE VERIFY MKLINK LFIRST MKRUN RFIRST".split()
        summary = "JOB RESULT: SUCCESS\n" + "".join(f"{s} PGM RC=0000\n" for s in steps)
        plan = dict(step="LFIRST", source="test", entry="NCCFIRST",
                    sections={"NCCFIRST": ("000000", 80)}, oracle=[0, ["NCC1 CROSS SECTION PASS", "73"]])
        good = report + "NCC1 CROSS SECTION PASS\n73\n"
        judge = R["judge"]
        judge("test", plan, good, summary, None)
        for bad in (report, good.replace("000050", "000051"), good.replace("73", "72")):
            with self.assertRaises(ValueError):
                judge("test", plan, bad, summary, None)
        plan["oracle"] = [16, None]
        negative = summary.replace("RFIRST PGM RC=0000", "RFIRST PGM RC=0016")
        judge("test", plan, report, negative, None)
        for text, receipt in ((good, negative), (report, summary),
                              (report, negative.replace("VERIFY PGM RC=0000", "VERIFY PGM RC=0012"))):
            with self.assertRaises(ValueError):
                judge("test", plan, text, receipt, None)
