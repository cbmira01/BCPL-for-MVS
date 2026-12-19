"""Host checks for the job-private NCC.1 stream panel."""
from pathlib import Path
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-io")))
N = R["N"]


class StreamTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = R["prepare"](N["CORE"]["load_config"]())

    def test_private_objects(self):
        self.assertEqual(len(self.tasks), 10)
        for deck, plan in self.tasks.values():
            self.assertEqual(deck.count("//ASIO "), 1)
            self.assertEqual(deck.count("DD DSN=&&IO,DISP=(OLD,PASS)"), len(plan["arms"]))
            self.assertNotIn("INCLUDE OBJ(BCPLIO)", deck)
            self.assertNotIn("CBRCOMP", deck)
        get = self.tasks["NC1IGET"][0]
        self.assertEqual(get.count("GLOBAL $( ABORT:112 $)"), 1)
        self.assertEqual(get.count("//HEADERS "), 2)
        self.assertIn("SELECTINPUT(H)", get)

    def test_output_paths(self):
        text = self.tasks["NC1ITEXT"][0].split("//RA ", 1)[1]
        binary = self.tasks["NC1IB"][0].split("//RA ", 1)[1]
        self.assertIn("//CODE ", text)
        self.assertNotIn("//SYSGO ", text.split("//VASM ")[0])
        self.assertIn("//VCHK ", text)
        self.assertIn("//SYSGO ", binary)
        self.assertNotIn("//CODE ", binary)
        self.assertIn("//VERIFY ", binary)

    def test_receipts(self):
        names = ["NCCIO", "BCPLMAIN", "BCPLAPT", "BCPLSTB", "BCPLSECT",
                 "BCPLLEV", "BLIB", *R["B"]["RUNTIME_SECTIONS"]]
        for job, (_, plan) in self.tasks.items():
            mode = plan["mode"]
            rc = plan["oracle"][0]
            receipt = "JOB RESULT: SUCCESS\n" + "".join(
                f"{s} PGM RC={rc if s == 'RA' else 0:04d}\n" for s in plan["steps"])
            report = " EXECUTION CYCLES = 1, CODE = 0\n" * (2 * len(plan["arms"]))
            for arm in plan["arms"]:
                report += (f"@@STEP LINK{arm}@@\n CONTROL SECTION ENTRY\n" +
                           "".join(f"  {n} {i:06X} 000050\n" for i, n in enumerate(names)) +
                           f" LOCATION REFERS TO SYMBOL\n ENTRY ADDRESS 000000\n@@STEP RUN{arm}@@\n")
                if mode == "GET":
                    report += "NCC1 STREAMS PASS\n"
                if mode == "SKIP":
                    report += "\n".join(R["S"]["EXPECTED"]) + "\n"
            for msg, count in R["F"]["EXPECTED"].get(mode, {}).items():
                report += (msg.replace("CBR4 WRITEREC", "BCPL WRITEREC")
                           .replace("CBR4 READREC", "BCPL READREC") + "\n") * count
            R["judge"](job, plan, report, receipt, None)
            for bad in (receipt.rsplit("\n", 2)[0], receipt.replace("RC=0000", "RC=0008", 1)):
                with self.assertRaises(ValueError):
                    R["judge"](job, plan, report, bad, None)
            with self.assertRaises(ValueError):
                R["judge"](job, plan, report.rsplit("\n", 2)[0], receipt, None)
