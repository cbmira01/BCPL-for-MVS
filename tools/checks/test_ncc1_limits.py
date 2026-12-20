"""Offline tests for the NCC.1 limits decks and result checks."""
from pathlib import Path
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-limits")))


class LimitsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = R["prepare"](R["N"]["CORE"]["load_config"]())

    def test_parameter_cards(self):
        run = self.tasks["NC1P100"][0].split("//RTEST ")[1].splitlines()
        self.assertEqual(run[1], "//         PARM=('01234567890123456789012345678901234567890123456',")
        self.assertEqual(run[2], "//         '987654321098765432109876543210987654321098ENDOFVALUE'),")
        self.assertEqual(run[3], "//             COND=(0,NE)")
        parm = ",".join(card.split("'")[1] for card in run[1:3])
        self.assertEqual(len(parm.encode("cp037")), 100)
        self.assertEqual(parm, R["PARM"])

    def test_clocks(self):
        for job, (start, end, ticks) in R["FIXED"].items():
            deck = self.tasks[job][0]
            self.assertNotIn(" STCK  ", deck)
            self.assertEqual(ticks, (end-start)*38400//4096000000)
            self.assertIn(f"=X'{end:016X}'", deck)
        self.assertEqual(self.tasks["NC1LIVE"][0].count(" STCK  "), 2)
        for delta in (0, 106666, 106667, 3200000, 4096000000, 2**32+15, 2**47):
            q, r = divmod(delta, 3200000)
            self.assertEqual(q*30 + r*30//3200000, delta*38400//4096000000)

    def test_private_links(self):
        self.assertEqual(len(self.tasks), 6)
        for name, (deck, plan) in self.tasks.items():
            self.assertNotIn("CBRCOMP", deck)
            self.assertNotIn("C4APGET", deck)
            self.assertNotIn("CHECKLIMIT", deck)
            self.assertEqual(len(plan["steps"]), 13 if name.startswith("NC1CO") else 12)
            self.assertEqual(" INCLUDE OBJ(BCPLCO)" in deck, name.startswith("NC1CO"))
            if name.startswith("NC1CO"):
                self.assertIn("PARM='/C/'", deck)
                for slot in (*range(289, 295), 298, 299, 300):
                    self.assertIn(f"DC    F'{slot*4}',A(B{slot})", deck)

    def test_judgment(self):
        for job, lines in {
            "NC1LIVE": ["NCC1 TICKS 2 17", "NCC1 HWM 18 2100"],
            "NC1ROLL": ["NCC1 FIXED 1"],
            "NC1COX": ["CBR4 COROUTINE ROOT LIMIT 32768",
                       "CBR4 COROUTINE WORKER LIMIT 1024", "STACK OVERFLOW"],
        }.items():
            plan = self.tasks[job][1]
            receipt = "JOB RESULT: SUCCESS\n" + "".join(f"{s} PGM RC=0000\n" for s in plan["steps"])
            names = [plan["entry"], "BCPLMAIN", "BCPLAPT", "BCPLSTB", "BCPLSECT",
                     "BCPLLEV", "BLIB", *R["B"]["RUNTIME_SECTIONS"], "CO3LIB", "BCPLCO", "NCCCOB"]
            report = (" EXECUTION CYCLES = 1, CODE = 0\n"*2 +
                      "@@STEP LINK@@\n CONTROL SECTION ENTRY\n" +
                      "".join(f"  {n} {i:06X} 000050\n" for i, n in enumerate(names)) +
                      " LOCATION REFERS TO SYMBOL\n ENTRY ADDRESS 000000\n@@STEP RUN@@\n" +
                      "\n".join(lines))
            R["judge"](job, plan, report, receipt, None)
            for bad in (report[:-1], report + "\nCBR4 COROUTINE CALLBACK 20000"):
                with self.assertRaises(ValueError):
                    R["judge"](job, plan, bad, receipt, None)
