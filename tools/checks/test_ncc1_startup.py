"""Host-only source/deck invariants, not an assembler or runtime emulator."""
import importlib.util
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "ncc1", ROOT / "tools/checks/prepare-ncc1-startup.py")
NCC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(NCC)


class StartupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decks, cls.expected = NCC.check(NCC.CORE["load_config"]())

    def test_source_provenance(self):
        historical = ROOT / "richards-bcpltape/bcplib/bcpl"
        for name in ["bcpl", "syn", "trn", "cg"]:
            data = (historical / name).read_bytes()
            if name == "bcpl":
                self.assertEqual(data.count(b'NEEDS "$LOAD$"\n'), 1)
                data = data.replace(b'NEEDS "$LOAD$"\n', b"", 1)
            if name == "syn":
                # NCC.2 JOB 613 accepted these five source translations.
                # test_ncc2_chars independently checks all 256 input bytes.
                anchor = b"       CHBUF!(CHCOUNT&63) := CH  $)"
                self.assertEqual(data.count(anchor), 1)
                data = data.replace(anchor, b"""       CHBUF!(CHCOUNT&63) := CH

       // Keep the original byte above for listings and diagnostics.
       // Hercules source aliases to historical 370 codes, including
       // quoted characters and strings. Leave logical controls alone.
       IF CH=#X6A DO CH := #X4F  // vertical bar
       IF CH=#XE0 DO CH := #X62  // backslash
       IF CH=#XA1 DO CH := #X5F  // tilde
       IF CH=#XAD DO CH := #X42  // left bracket
       IF CH=#XBD DO CH := #X43  // right bracket
    $)""")
            self.assertEqual((ROOT / "native-cambridge-compiler/source" / name).read_bytes(), data)
        for name in ["synhdr", "trnhdr", "cghdr"]:
            self.assertEqual((ROOT / "native-cambridge-compiler/headers" / name).read_bytes(),
                             (historical / name).read_bytes())
        old = (historical / "blib").read_bytes()
        new = NCC.LIB.read_bytes()
        expected = old[:old.index(b"AND  PRINTWIDTH()")] + (
            b"// Native BCPLIO returns an opaque handle. Primary output is FB132.\n"
            b"// Keep the historical minimum when SYSPRINT is unavailable.\n"
            b'AND  PRINTWIDTH() = (FINDOUTPUT("SYSPRINT")=0) -> 72, 132\n\n\n'
        ) + old[old.index(b"AND  STACKHWM()"):]
        expected = expected.replace(
            b"MODULEWD1=#X5840F00C\n",
            b"MODULEWD1=#X5840F00C\n"
            b"               IFOXLOAD=#X584F000C  // L 4,12(15) USING R15 AS INDEX\n", 1)
        expected = expected.replace(
            b"IF  P!0=MODULEWD0 & P!1=MODULEWD1 &",
            b"IF  P!0=MODULEWD0 &\n                         (P!1=MODULEWD1 | P!1=IFOXLOAD) &", 1)
        self.assertEqual(new, expected)
        self.assertIn("IOMAX    DC    F'132'", (NCC.ASM / "bcplio.asm").read_text())
        self.assertEqual((ROOT / "core-runtime/headers/libhdr").read_bytes(),
                         (ROOT / "richards-bcpltape/sys3/bcpl/libhdr").read_bytes())

    def test_preserved_checked_entry_and_counter(self):
        baseline = (ROOT / "bootstrap-toolchain/asm/bcplmain.asm").read_text()
        candidate = (NCC.ASM / "bcplmain.asm").read_text()
        # Keep the system-vector implementation and static data comparison.
        # Only the allocation length now starts at zero and is set at entry.
        def body(text):
            return [row for row in text.split("CNTIMPL  ", 1)[1].splitlines()
                    if not row.startswith("*")]
        self.assertEqual(body(candidate), body(baseline.replace("TRAILER  DC    F'0'\n", "")
                                              .replace("DYNLEN   DC    F'68592'", "DYNLEN   DC    F'0'")))
        self.assertRegex(candidate, r"ST +1,1240\(12\)")
        self.assertNotRegex(candidate, r"OI +150\(8\),X'04'")
        self.assertIn("L     4,4(12)\n         BCR   15,4", candidate)

    def test_tables(self):
        compiler = (ROOT / "native-cambridge-compiler/jcl/bcplstb.asm").read_text()
        self.assertEqual(re.findall(r"DC +A\(([^)]+)\)", compiler),
                         ["SYN,LEX,TRNA,TRNB", "CGA,CGB,CGC,CGD,CGE"])
        empty = NCC.table(())
        self.assertRegex(empty, r"BSECBEG +DS +0F\nBSECEND +EQU +\*")
        self.assertIn("DC    A(NCCOTHER,NCCOTHER)", NCC.table(("NCCOTHER", "NCCOTHER")))

    def test_link_reuse_order_and_base_library(self):
        positive = self.decks["NCC1POS"]
        def objects(step):
            tail = positive.split(f"//{step:<8} EXEC", 1)[1].split("//         DD *", 1)[0]
            return re.findall(r"DSN=&&([A-Z]+)", tail)
        first, reverse = objects("LFIRST"), objects("LREVERSE")
        self.assertEqual(first[:2], ["FIRST", "OTHER"])
        self.assertEqual(reverse[:2], ["OTHER", "FIRST"])
        self.assertEqual(first[2:], reverse[2:])
        self.assertEqual(first[-3:], ["MAIN", "SEC", "LEV"])
        self.assertIn("LIB", objects("LBLIB"))
        self.assertNotIn("CLIB", objects("LBLIB"))
        self.assertIn("CLIB", objects("LCOMPLIB"))
        self.assertNotIn("LIB", objects("LCOMPLIB"))
        self.assertEqual(positive.count("GLOBAL $( ABORT:112 $)"), 1)

    def test_negative_cases_independent_oracles(self):
        self.assertEqual(len(self.decks), 9)
        for name, deck in self.decks.items():
            if name == "NCC1POS":
                self.assertEqual(len(self.expected[name]["runs"]), 6)
            elif name == "NCC1MISS":
                self.assertIn("EXTRN NCCMISS", deck)
                self.assertNotIn("//RBAD ", deck)
                self.assertEqual(self.expected[name]["link"]["LBAD"]["unresolved"], "NCCMISS")
            else:
                self.assertEqual(self.expected[name]["runs"], {"RBAD": [16, None]})
                self.assertIn("//RBAD ", deck)
                self.assertEqual(self.expected[name]["forbidden_output"], ["NCC1 CROSS SECTION PASS"])
            self.assertIn("PASSWORD=REDACTED", deck)
        self.assertNotIn("F'600',F'0'", NCC.malformed("sentinel"))
        self.assertIn("F'-4',A(BADSEC+40)", NCC.malformed("offset"))
        self.assertIn("F'601',A(BADSEC+40)", NCC.malformed("alignment"))
        self.assertIn("F'0',A(BADSEC+40)", NCC.malformed("zero"))
        self.assertIn("F'1240',A(BADSEC+40)", NCC.malformed("core"))


if __name__ == "__main__":
    unittest.main()
