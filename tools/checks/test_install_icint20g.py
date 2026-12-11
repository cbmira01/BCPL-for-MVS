"""Offline checks of the ICINT20G installer: no MVS job is submitted."""
from pathlib import Path
import os
import runpy
import tempfile
import unittest

RUN = runpy.run_path(str(Path(__file__).with_name("install-icint20g")))
CORE = RUN["COMPILER"].core
ROOT = Path(__file__).resolve().parents[2]


class Installer(unittest.TestCase):
    def deck(self):
        os.chdir(ROOT)
        CORE.batch_password = lambda config: "OFFLINE"
        config = CORE.load_config()
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "icint20.asm"
            RUN["interpreter_source"](path)
            return RUN["build_deck"](path, config)

    def test_deck_writes_only_the_new_member(self):
        deck = self.deck()
        self.assertEqual(deck.count("NAME ICINT20G(R)"), 1)
        self.assertEqual(deck.count("DSN=HERC02.BCPL.CAMBRIDG.LOAD,DISP=SHR"), 2)  # SYSLMOD, STEPLIB
        self.assertNotIn("ICINT20F", deck)
        self.assertNotIn("DISP=(NEW,KEEP)", deck)
        self.assertIn("(CBR6COMP),DISP=SHR", deck)
        self.assertIn("PGM=ICINT20G", deck)
        self.assertTrue(all(len(l) <= (71 if l.startswith("//") else 80) for l in deck.splitlines()))

    def test_interpreter_has_x46_trim_and_progvec(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "icint20.asm"
            RUN["interpreter_source"](path)
            text = path.read_text("ascii")
        self.assertEqual(text.count("FLTREC   DS    0H"), 1)
        self.assertIn("CBR.8 D8", text)
        self.assertRegex(text, r"(?m)^PROGCNT +EQU +60001")


if __name__ == "__main__":
    unittest.main()
