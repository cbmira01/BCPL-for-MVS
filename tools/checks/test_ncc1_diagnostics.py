"""Offline DATE and controlled ABORT checks. No target submission."""
from pathlib import Path
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-diagnostics")))
N = R["N"]


class DiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = R["prepare"](N["CORE"]["load_config"]())

    def test_sources(self):
        main = N["read"](N["ASM"] / "bcplmain.asm")
        self.assertIn("L     1,=A(RTDATE)\n         ST    1,116(12)\n         OI    29(8),X'04'", main)
        self.assertEqual(main.count("         TIME  DEC\n"), 1)
        for name, (deck, plan) in self.tasks.items():
            self.assertIn("DD DSN=&&IO,DISP=(OLD,PASS)", deck)
            self.assertNotIn("INCLUDE OBJ(BCPLIO)", deck)
            self.assertEqual(deck.count("GLOBAL $( ABORT:112 $)"), int(plan["entry"] == "NCCDIAG"))
            self.assertEqual("LET ABORT(CODE) BE" in deck, plan["entry"] == "NCCDIAG")
            if plan["word"]:
                self.assertNotIn("         TIME  DEC\n", deck)
                self.assertIn(main.replace("         TIME  DEC\n",
                                           f"         L     1,=X'{plan['word']}'\n"), deck)
            else:
                self.assertIn(main, deck)

    def test_receipts(self):
        wanted = {
            "NC1DAT0": ["CBR4 DATE >  20 DEC 26<", "CBR4 DATE WORDS 0B4040F2 F040C4C5 C340F2F6"],
            "NC1DAT1": ["CBR4 DATE >   1 MAR 00<", "CBR4 DATE WORDS 0B404040 F140D4C1 D940F0F0"],
            "NC1DAT2": ["CBR4 DATE >  29 FEB 00<", "CBR4 DATE WORDS 0B4040F2 F940C6C5 C240F0F0"],
            "NC1DAT3": ["CBR4 DATE >  31 DEC 00<", "CBR4 DATE WORDS 0B4040F3 F140C4C5 C340F0F0"],
            "NC1DAT4": ["CBR4 DATE UNAVAILABLE"],
            "NC1ABRTC": ["NCC1 HANDLERS DISTINCT", "BCPL compiler abort, user completion code 37 - COMPILER ERROR"],
            "NC1ABRTF": ["NCC1 HANDLERS DISTINCT", "NCC1 STANDARD SELECTED", "STEP ABEND USER CODE 37"],
            "NC1ABRTB": ["CBR4 BLIB FORMAT 42", "STEP ABEND USER CODE 37"],
        }
        self.assertEqual(set(self.tasks), set(wanted))
        for job, (_, plan) in self.tasks.items():
            rc = {"NC1ABRTC": 16, "NC1ABRTF": 100, "NC1ABRTB": 100}.get(job, 0)
            receipt = "20 DEC 26  00.16.46\nJOB RESULT: SUCCESS\n" + "".join(
                f"{s} PGM RC={rc if s == 'RTEST' else 0:04d}\n" for s in plan["steps"])
            names = [plan["entry"], "BCPLMAIN", "BCPLAPT", "BCPLSTB", "BCPLSECT",
                     "BCPLLEV", "BLIB", *R["B"]["RUNTIME_SECTIONS"]]
            report = (" EXECUTION CYCLES = 1, CODE = 0\n" * 2 +
                      "@@STEP LINK@@\n CONTROL SECTION ENTRY\n" +
                      "".join(f"  {n} {i:06X} 000050\n" for i, n in enumerate(names)) +
                      " LOCATION REFERS TO SYMBOL\n ENTRY ADDRESS 000000\n@@STEP RUN@@\n" +
                      "\n".join(wanted[job]))
            R["judge"](job, plan, report, receipt, None)
            for bad in (report[:-1], report.replace("BCPLMAIN", "NOENTRY"), report + "\nSTACK OVERFLOW"):
                with self.assertRaises(ValueError):
                    R["judge"](job, plan, bad, receipt, None)
            with self.assertRaises(ValueError):
                R["judge"](job, plan, report, receipt.replace(f"RTEST PGM RC={rc:04d}", "RTEST PGM RC=0008"), None)
