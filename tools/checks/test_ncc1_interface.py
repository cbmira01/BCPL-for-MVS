"""Host-only checks for native compiler diagnostics and private JCL."""
from pathlib import Path
import runpy
import unittest

R = runpy.run_path(str(Path(__file__).with_name("run-ncc1-interface")))


class Interface(unittest.TestCase):
    def test_deck(self):
        deck, plan = R["prepare"](R["N"]["CORE"]["load_config"]())["NC1IFACE"]
        self.assertEqual(len(plan["steps"]), 51)
        self.assertEqual(deck.count("PGM=*.LCOMP.SYSLMOD"), 8)
        self.assertEqual(deck.count("(8,LT)"), 10)
        self.assertIn("DSN=&&HDRLIB(NC1HDR)", deck)
        self.assertIn('GET "HEADERS(NC1HDR)"\nLET START()', deck)
        self.assertIn("WRITEN(PROBEVALUE)", deck)
        for old, new in [("&&HDRLIB(NC1HDR)", "USER.HDR(NC1HDR)"),
                         ("PARM='/Z/'", "PARM='/N/'"),
                         ("HEADERS(NOSUCH)", "HEADERS(NC1HDR)"),
                         ("//RDECK ", "//RINPUT ")]:
            with self.subTest(old=old), self.assertRaises((ValueError, RuntimeError)):
                R["audit"](deck.replace(old, new))

    def test_diagnostics(self):
        for key, (parm, _, rc, msgs) in R["CASES"].items():
            banner = f"BCPL 5th Mar 81  Stacksize = 16448  Parm = {parm}\n"
            output = banner + "\n".join(msgs)
            R["check_case"](key, output)
            for bad in [banner, output + "\nSTACK OVERFLOW", output + "\nCOMPILATION SUCCESSFUL",
                        output.replace(parm, "Q/N/", 1)]:
                with self.subTest(key=key), self.assertRaises((ValueError, RuntimeError)):
                    R["check_case"](key, bad)
