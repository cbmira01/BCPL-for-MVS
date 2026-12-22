"""Check the source aliases against ICINT20 and the inverse Cambridge CODEA."""
from pathlib import Path
import re
import runpy
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NATIVE = ROOT / "native-cambridge-compiler"
R = runpy.run_path(str(HERE / "run-ncc2-chars"))
SOURCE = (NATIVE / "source/syn").read_text("ascii")
RCH = SOURCE.split("LET RCH() BE", 1)[1].split("AND WRCHBUF()", 1)[0]
FIXTURE = (NATIVE / "tests/ncc2/chars.bcpl").read_text("ascii")
ALIASES = [(int(x, 16), int(y, 16)) for x, y in re.findall(
    r"IF CH=#X([0-9A-F]{2}) DO CH := #X([0-9A-F]{2})", RCH)]


def mapped(value):
    for incoming, target in ALIASES:
        if value == incoming:
            value = target
    return value


class Characters(unittest.TestCase):
    def test_tables_and_literals(self):
        asm = (ROOT / "cambridge-compiler/asm/icintv20.asm").read_text("ascii")
        table = asm.split("ETOATAB  DC    F'-1'", 1)[1].split("         DS    0F", 1)[0]
        host = [int(x) for x in re.findall(r"F'([0-9]+)'", table)]
        master = (NATIVE / "source/bcpl").read_text("ascii")
        body = master.split("AND CODEA(CH) = CH!(TABLE", 1)[1].split(")", 1)[0]
        target = [int(x.strip().lstrip("#"), 8) for x in body.split(",")]
        self.assertEqual((len(host), len(target)), (256, 256))
        chars = r"|\~[]"
        incoming = bytes.fromhex("6A E0 A1 AD BD")
        self.assertEqual(bytes(host[i] for i in incoming), chars.encode("ascii"))
        expected = bytes(target.index(ord(ch)) for ch in chars)
        self.assertEqual(bytes(map(mapped, incoming)), expected)
        self.assertIn('LET S = "' + chars + '"', FIXTURE)
        for ch, code in zip(chars, expected):
            self.assertIn(f"'{ch}'=#X{code:02X}", FIXTURE)
        packed = bytes([len(expected)]) + expected + bytes(2)
        for i in range(2):
            self.assertIn(f"S!{i}=#X{packed[i*4:i*4+4].hex().upper()}", FIXTURE)

    def test_scope(self):
        self.assertEqual(len(ALIASES), 5)
        self.assertLess(RCH.index("WRCH(CH)"), RCH.index("IF CH=#X"))
        self.assertLess(RCH.index("CHBUF!(CHCOUNT&63) := CH"), RCH.index("IF CH=#X"))
        for value in range(-1, 256):
            if value not in (0x6A, 0xE0, 0xA1, 0xAD, 0xBD):
                self.assertEqual(mapped(value), value)
            self.assertEqual(mapped(mapped(value)), mapped(value))

    def test_job_612_sites(self):
        master = (NATIVE / "source/bcpl").read_text("ascii")
        positions = [n for n, line in enumerate(master.splitlines(), 1) for c in line if c == "|"]
        self.assertEqual(positions, [78, 190, 278, 359, 359, 420])
        self.assertEqual(mapped(0x6A), 0x4F)
        self.assertIn("||", FIXTURE)
        self.assertIn("|*", FIXTURE)
        self.assertIn("*|", FIXTURE)

    def test_private_build(self):
        config = R["N"]["CORE"]["load_config"]()
        jobs = R["tasks"](config, "Z\n")
        self.assertEqual(list(jobs), ["NC2CHARS"])
        text, plan = jobs["NC2CHARS"]
        self.assertEqual(len(plan["steps"]), 68)
        self.assertEqual(text.count(FIXTURE), 4)
        self.assertEqual(text.count(RCH), 1)
        self.assertLess(text.index(RCH), text.index("//LCOMP "))
        self.assertEqual(text.count("//INTIN    DD DSN=&&INNEW,"), 14)
        self.assertNotIn("(RSTCOMP)", text)
        self.assertIn(R["MARKER"]+"*N", FIXTURE)
