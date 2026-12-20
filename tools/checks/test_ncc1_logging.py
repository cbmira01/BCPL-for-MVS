"""Offline tests for the private SYSPRINT and batch logging panel."""
from pathlib import Path
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-logging")))
N = R["N"]


class LoggingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = R["prepare"](N["CORE"]["load_config"]())

    def test_private_dds(self):
        self.assertEqual(len(self.tasks), 5)
        for name, (deck, plan) in self.tasks.items():
            head, step = deck.split("//RTEST    EXEC ")
            self.assertIn("//SYSPRINT ", head)
            self.assertEqual("//SYSPRINT " in step, name == "NC1LOGP")
            self.assertEqual("//BCPALT " in step, name == "NC1LOGA")
            self.assertEqual("//REPORT " in step, name == "NC1LOGA")
            self.assertIn("DD DSN=&&IO,DISP=(OLD,PASS)", head)
            self.assertNotIn("INCLUDE OBJ(BCPLIO)", head)
            self.assertEqual(len(plan["steps"]), 12)

    def test_bindings(self):
        main = N["read"](N["ASM"] / "bcplmain.asm")
        io = N["read"](N["ASM"] / "bcplio.asm")
        for slot, label in [(36, "IOFLOG"), (37, "IOWLOG")]:
            self.assertIn(f"L     1,=A({label})\n         ST    1,{4*slot}(12)\n"
                          f"         OI    {slot}(8),X'04'", main)
        self.assertLess(io.index("BNZ   IONOPRT"), io.index("OPEN  (IODCB"))
        self.assertIn("BNE   IOFALT2", io)

    def test_receipts(self):
        names = ["NCCDIAG", "BCPLMAIN", "BCPLAPT", "BCPLSTB", "BCPLSECT",
                 "BCPLLEV", "BLIB", *R["D"]["B"]["RUNTIME_SECTIONS"]]
        for job, (_, plan) in self.tasks.items():
            rc = {"M": 8, "C": 16, "F": 100}.get(job[-1], 0)
            receipt = "JOB RESULT: SUCCESS\n" + "".join(
                f"{s} PGM RC={rc if s == 'RTEST' else 0:04d}\n" for s in plan["steps"])
            _, message, lines = R["CASES"][job[-1]]
            report = (" EXECUTION CYCLES = 1, CODE = 0\n" * 2 +
                      "@@STEP LINK@@\n CONTROL SECTION ENTRY\n" +
                      "".join(f"  {n} {i:06X} 000050\n" for i, n in enumerate(names)) +
                      " LOCATION REFERS TO SYMBOL\n ENTRY ADDRESS 000000\n@@STEP RUN@@\n" +
                      "\n".join(lines))
            wto = f"00.01.02 JOB 123 {message}\n" if message else ""
            R["judge"](job, plan, wto + report, receipt, None)
            for bad in (f'WRITETOLOG("{message}")\n' + report[:-1], wto + wto + report[:-1],
                        wto + report + "\nSTACK OVERFLOW"):
                with self.assertRaises(ValueError):
                    R["judge"](job, plan, bad, receipt, None)
