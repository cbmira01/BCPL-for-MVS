"""NCC.2 C/K/CK normal procedure entry evidence."""
from pathlib import Path
import re
import runpy
import unittest
from unittest.mock import patch
from ncc2_compare import Relocation, Section

R = runpy.run_path(str(Path(__file__).with_name("run-ncc2-entries")))


def sample(mode):
    image = bytearray()
    for name, stm, frame in (("START", "9046f000", 64), ("ADVANCE", "9048f000", 28)):
        image += bytes([7]) + name.ljust(7).encode("cp037")
        image += bytes.fromhex(stm + {"C": "45eb003c", "K": "45eb0014", "CK": "45eb0050"}[mode])
        if "K" in mode:
            image += bytes(4)
        if "C" in mode:
            image += frame.to_bytes(4, "big")
    return Section("NC2CALLS", len(image), dict(enumerate(image)), ())


class Entries(unittest.TestCase):
    def test_decks(self):
        jobs = R["tasks"](R["N"]["CORE"]["load_config"](), "Z\n")
        self.assertEqual(list(jobs), ["NC2CHK", "NC2COUNT", "NC2BOTH"])
        for (deck, plan), opt in zip(jobs.values(), ("C", "K", "CK")):
            self.assertEqual(len(plan["steps"]), 68)
            self.assertEqual(deck.count('SECTION "NC2CALLS"'), 4)
            self.assertEqual(deck.count("PGM=*.LAPP"), 4)
            self.assertEqual(deck.count("//INTIN    DD DSN=&&INNEW,"), 14)
            self.assertNotIn("(RSTCOMP)", deck)
            actual = re.findall(r"^//GEN([IN][TD]) +EXEC .*\n// +PARM='([^']+)'", deck, re.M)
            self.assertEqual(actual, [(k, "/"+opt+("LN/" if k[1]=="T" else "/"))
                                      for k in ("IT", "ID", "NT", "ND")])

    @patch("builtins.print")
    def test_layout(self, _):
        for opt in ("C", "K", "CK"):
            self.assertEqual(R["layout"](sample(opt), opt), [] if opt == "K" else [64, 28])
        for offset in (9, 15, 19, 23):
            sec = sample("CK")
            sec.data[offset] ^= 1
            with self.assertRaises(ValueError):
                R["layout"](sec, "CK")
        sec = sample("CK")
        sec.relocations = (Relocation(20, sec.name, 4, 1),)
        with self.assertRaises(ValueError):
            R["layout"](sec, "CK")

    def test_listing(self):
        lines = ["L1 EQU * ENTRY TO START", " DC A(L4) STACK FRAME SIZE",
                 "L4 EQU 64 STACK FRAME SIZE", "L2 EQU * ENTRY TO ADVANCE",
                 " DC A(L5) STACK FRAME SIZE", "L5 EQU 28 STACK FRAME SIZE"]
        raw = b"".join(line.ljust(80).encode("cp037") for line in lines)
        R["listing"](raw, [64, 28])
        for wrong in ([], [28, 64], [64, 24]):
            with self.assertRaises(ValueError):
                R["listing"](raw, wrong)

    @patch("builtins.print")
    def test_observations(self, _):
        for opt in ("C", "K", "CK"):
            out = ("NC2 BEFORE 64 28\nNC2 AFTER 64 28\n" if opt == "C" else
                   "NC2 BEFORE 1 0\nNC2 AFTER 1 4\n")
            if opt == "CK":
                out += "NC2 FRAMES 64 28\n"
            out += "NC2 SUM 10 PASS\n"
            frames = [] if opt == "K" else [64, 28]
            R["observations"](out, opt, frames)
            for bad in (out+out, out.replace("AFTER ", "AFTER 0 "), out.replace("10 PASS", "9 PASS")):
                with self.assertRaises(ValueError):
                    R["observations"](bad, opt, frames)
