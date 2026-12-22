"""Offline guards for the private NCC.2 overflow panel."""
from pathlib import Path
import re
import runpy
import unittest
from unittest.mock import patch
from ncc2_compare import Section, Relocation

R = runpy.run_path(str(Path(__file__).with_name("run-ncc2-overflow")))


class Overflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs = R["tasks"](R["N"]["CORE"]["load_config"](), "Z\n")

    def test_plans(self):
        self.assertEqual(list(self.jobs), ["NC2OVC", "NC2OVCK"])
        for (deck, plan), mode in zip(self.jobs.values(), ("C", "CK")):
            self.assertEqual(len(plan["steps"]), 69)
            self.assertEqual(plan["steps"].count("ASWATCH"), 1)
            self.assertEqual(deck.count(" ENTRY NC2WATCH\n"), 4)
            self.assertEqual(deck.count(" NAME NC2LIMIT(R)\n"), 4)
            self.assertEqual(deck.count("PGM=*.LAPP"), 4)
            self.assertEqual(deck.count('SECTION "NC2LIMIT"'), 4)
            self.assertEqual(deck.count("//INTIN    DD DSN=&&INNEW,"), 14)
            self.assertNotIn("(RSTCOMP)", deck)
            actual = re.findall(r"^//GEN([IN][TD]) +EXEC .*\n// +PARM='([^']+)'", deck, re.M)
            self.assertEqual(actual, [(k, "/"+mode+("LN/" if k[1]=="T" else "/"))
                                      for k in ("IT", "ID", "NT", "ND")])
            links = deck.split(" INCLUDE OBJ(BCPLMEM)")
            self.assertEqual(len(links), 6)
            self.assertNotIn("DSN=&&WATCH,DISP=", links[0])
            for link in links[1:5]:
                self.assertEqual(link.count("DSN=&&WATCH,DISP="), 1)

    def test_caller(self):
        for mode, frame in (("C", 60), ("CK", 64)):
            asm = R["caller"](mode)
            self.assertNotIn("@", asm)
            self.assertIn(f"MVC   {frame}(4,15),=X'40000000'", asm)
            before, after = asm.split("         BALR  14,15", 1)
            self.assertEqual("CLC   60(4,15),=F'0'" in before, mode == "CK")
            self.assertEqual("CLC   60(4,3),=F'1'" in after, mode == "CK")
            self.assertIn("L     15,=A(IOSEL)\n         BALR  14,15\n         C     15,=F'8'", after)

    @patch("builtins.print")
    def test_original_words(self, _):
        for mode, bal in (("C", "45EB003C"), ("CK", "45EB005000000000")):
            data = bytes(44)+bytes([7])+"REFUSED".encode("cp037")
            data += bytes.fromhex("9046F000"+bal+"00000028")
            sec = Section("NC2LIMIT", len(data), dict(enumerate(data)), ())
            R["check_entry"](sec, mode)
            for offset in (44, 52, 59, 60, len(data)-1):
                sec.data[offset] ^= 1
                with self.assertRaises(ValueError):
                    R["check_entry"](sec, mode)
                sec.data[offset] ^= 1
            sec.relocations = (Relocation(60, sec.name, 4, 1),)
            with self.assertRaises(ValueError):
                R["check_entry"](sec, mode)

    def test_overflow_required_once(self):
        for opt, mark in (("C", "NC2 C ARMED"), ("CK", "NC2 CK ARMED ZERO")):
            good = mark+"\nSTACK OVERFLOW\n"
            R["output"](good, opt)
            for bad in (mark, "STACK OVERFLOW", good+good, "STACK OVERFLOW\n"+mark,
                        good+"NC2 BODY ENTERED", good+"NC2 CALL RETURNED", good+"STACK OVERFLOW"):
                with self.assertRaises(ValueError):
                    R["output"](bad, opt)

    def test_order_guard(self):
        read = R["N"]["read"]

        def changed(path, *args):
            return read(path, *args).replace("STKCIMP  L", "STKCIMP  B")

        with patch.dict(R["N"], {"read": changed}), self.assertRaisesRegex(ValueError, "order"):
            R["tasks"](R["N"]["CORE"]["load_config"](), "Z\n")
