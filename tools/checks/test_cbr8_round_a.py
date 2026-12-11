"""Offline checks of the CBR.8 round A runner: no MVS job is submitted."""
from pathlib import Path
import os
import runpy
import tempfile
import unittest

RUN = runpy.run_path(str(Path(__file__).with_name("run-cbr8-round-a")))
CORE = RUN["COMPILER"].core
CANDIDATE = RUN["CANDIDATE"]
ROOT = Path(__file__).resolve().parents[2]

IMAGE = "G1L10 G2L20\nZ\nG15L4 G26L5 G29L1 G33L2 G39L3\nZ\nG50L6\nZ\n"


class RoundATests(unittest.TestCase):
    def test_shim_module_is_removed_and_only_it(self):
        self.assertEqual(RUN["drop_shim"](IMAGE), "G1L10 G2L20\nZ\nG50L6\nZ\n")

    def test_shim_removal_fails_loudly_when_ambiguous_or_absent(self):
        with self.assertRaises(ValueError):
            RUN["drop_shim"]("G1L1\nZ\n")
        with self.assertRaises(ValueError):
            RUN["drop_shim"](IMAGE + "G29L1 G33L2 G39L3\nZ\n")

    def test_verdicts_distinguish_pass_fail_observe_and_not_run(self):
        receipt = ("  ASM       ASM      RC=0000\n  SB        STEP     RC=0000\n"
                   "  E1        STEP     RC=0008\n  CMPB      STEP     RC=0008\n")
        expected = {"ASM": 0, "SB": 0, "E1": RUN["OBSERVE"], "CMPB": 0, "ASB": 0}
        ok, table = RUN["verdicts"](receipt, expected)
        self.assertFalse(ok)
        self.assertEqual([row[3] for row in table],
                         ["PASS", "PASS", "OBSERVE", "FAIL", "NOT RUN"])

    def test_profile_cbr8_removes_only_the_pk370_demotion_from_cbr7(self):
        with tempfile.TemporaryDirectory() as seed, tempfile.TemporaryDirectory() as reduced:
            CANDIDATE["candidate_sources"](Path(seed), "cbr7")
            CANDIDATE["candidate_sources"](Path(reduced), "cbr8")
            names = {path.name for path in Path(reduced).iterdir()}
            self.assertEqual(names, {"cga.bcpl", "cgb.bcpl", "cgd.bcpl", "cge.bcpl"})
            same = [n for n in ("cgb.bcpl", "cgd.bcpl", "cge.bcpl")
                    if (Path(seed) / n).read_bytes() == (Path(reduced) / n).read_bytes()]
            self.assertEqual(same, ["cgb.bcpl", "cgd.bcpl", "cge.bcpl"])
            self.assertIn("PK370", (Path(seed) / "cga.bcpl").read_text())
            cga = (Path(reduced) / "cga.bcpl").read_text()
            self.assertNotIn("PK370", cga)
            self.assertEqual(cga.count("PACKSTRING"), 2)

    def test_campaign_deck_has_expected_steps_and_valid_record_lengths(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(ROOT)
        CORE.batch_password = lambda config: "OFFLINE"
        config = CORE.load_config()
        with tempfile.TemporaryDirectory() as work:
            interpreter = Path(work) / "icint20.asm"
            RUN["CBR3"]["prepare_interpreter"](interpreter)
            image = IMAGE + "\n".join(RUN["CBR3"]["WRAPPERS"]) + "\nZ\n"
            deck, expected = RUN["campaign"](config, interpreter, image, image,
                                             RUN["drop_shim"](image))
        RUN["check_deck"](deck, expected)
        self.assertEqual(len(expected), len(set(expected)))
        for name in ("SB", "SS", "ST", "SC", "RB", "RS", "RT", "RC", "NB",
                     "CMPB", "CMPS", "CMPT", "CMPC", "CMPN", "ASB", "ASS", "AST", "ASC"):
            self.assertEqual(expected[name], 0, name)
        for name in ("E1", "E2", "E3"):
            self.assertEqual(expected[name], RUN["OBSERVE"])
        self.assertIn("//HEADERS  DD DSN=", deck)
        self.assertEqual(deck.count("PARM='F/LN/'"), 1)


if __name__ == "__main__":
    unittest.main()
