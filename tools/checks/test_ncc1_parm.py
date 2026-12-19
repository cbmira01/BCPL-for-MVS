"""Offline checks for the NCC.1 parameter and workspace panel."""
from pathlib import Path
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-parm")))
N = R["N"]


class ParmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = R["prepare"](N["CORE"]["load_config"]())

    def test_private_links(self):
        for deck, plan in self.tasks.values():
            self.assertIn("DD DSN=&&APT,DISP=(OLD,PASS)", deck)
            self.assertNotIn("INCLUDE OBJ(BCPLAPT)", deck)
            self.assertNotIn("CBRCOMP", deck)
            self.assertIn(" ENTRY " + plan["entry"] + "\n", deck)
            self.assertEqual(deck.count("COND=(0,NE)"), 12)

    def test_lengths_and_allocation(self):
        source = N["read"](N["ASM"] / "bcplmain.asm")
        # A BZ following CH 100 would skip copying exactly 100 bytes.
        self.assertIn("LH    3,0(2)\n         LTR   3,3\n         BM    PRMBAD\n"
                      "         BZ    PRMMAKE\n         CH    3,=H'100'\n"
                      "         BH    PRMBAD\n         LA    2,2(2)", source)
        self.assertLess(source.index("BAL   14,PRMDEC"), source.index("GETMAIN EC,"))
        self.assertIn("L     7,180(12)", source)
        apt = N["read"](N["ASM"] / "bcplapt.asm")
        self.assertLess(apt.index("CLR   8,14"), apt.index("STM   4,6,0(15)"))
        self.assertNotIn("APMAXN", apt)

    def test_contract(self):
        cases = {p: (region, rc, lines) for _, p, region, rc, lines in R["cases"]()}
        self.assertEqual(cases["$1024S$"], (192, 24, []))
        for p in ("$63S$", "$1025S$", "$256S", "$D", "$D$P3000/CK"):
            self.assertEqual(cases[p][1:], (88, []))
        self.assertEqual(cases["$128S$P3000/LN/"][2],
                         ["NCC1 START", "NCC1 PARM <P3000/LN/>", "NCC1 STACK KIB 128"])
        self.assertEqual(cases["$64S$L"][2][-1], "STACK OVERFLOW")
        self.assertEqual(cases["$128S$L"][2][-1], "NCC1 APTOVEC RESULT 42")

    def test_overflow_requires_diagnostic_and_no_callback(self):
        plan = self.tasks["NCC1P15"][1]
        receipt = "JOB RESULT: SUCCESS\n" + "".join(f"{s} PGM RC=0000\n" for s in plan["steps"])
        names = ["NCCAPT", "BCPLMAIN", "BCPLAPT", "BCPLSTB", "BCPLSECT",
                 "BCPLLEV", "BLIB", *R["B"]["RUNTIME_SECTIONS"]]
        report = (" EXECUTION CYCLES = 1, CODE = 0\n" * 2 +
                  "@@STEP LINK@@\n CONTROL SECTION ENTRY\n" +
                  "".join(f"  {name} {i:06X} 000050\n" for i, name in enumerate(names)) +
                  " LOCATION REFERS TO SYMBOL\n ENTRY ADDRESS 000000\n@@STEP RUN@@\n"
                  "NCC1 APTOVEC CALL 20000\n")
        R["judge"]("test", plan, report + "STACK OVERFLOW\n", receipt, None)
        for extra in ("", "NCC1 APTOVEC ENTER 20000\nSTACK OVERFLOW\n"):
            with self.assertRaises(ValueError):
                R["judge"]("test", plan, report + extra, receipt, None)
