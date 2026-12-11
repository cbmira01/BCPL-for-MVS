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

IMAGE = "G1L10 G2L20\nZ\nG13L1 G15L4 G26L5 G29L1 G33L2 G39L3 G40L1 G41L1 G42L1 G43L1\nZ\nG50L6\nZ\n"


class RoundATests(unittest.TestCase):
    def test_services_are_found_in_the_library_module(self):
        library = "G13L1 G15L2 G26L3 G29L4 G33L5 G39L6 G40L7 G41L8 G42L9 G43L10\nZ\n"
        lines = RUN["shim_services"]("G1L1\nZ\n" + library)
        self.assertEqual(len(lines), 5)
        self.assertIn("DATE G!29: module(s) [1]", "\n".join(lines))

    def test_a_missing_service_or_a_leftover_shim_module_fails_loudly(self):
        library = "G13L1 G15L2 G26L3 G29L4 G33L5 G40L7 G41L8 G42L9 G43L10 G44L1\nZ\n"
        with self.assertRaises(ValueError) as missing:
            RUN["shim_services"](library)
        self.assertIn("FINDPARM", str(missing.exception))
        shim = "G15L4 G26L5 G29L1 G33L2 G39L3\nZ\n"
        with self.assertRaises(ValueError) as leftover:
            RUN["shim_services"](shim)
        self.assertIn("BOOTHOST-like", str(leftover.exception))
        self.assertIn("module  0", str(leftover.exception))

    def test_segments_split_at_markers_and_drop_the_preamble(self):
        report = "noise\n@@STEP SB@@\nSyntax error near line 3\n@@STEP E1@@\nfine\n"
        parts = RUN["segments"](report)
        self.assertEqual(list(parts), ["SB", "E1"])
        self.assertIn("Syntax error", parts["SB"])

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

    def test_icint20_trims_and_the_control_arm_removes_the_trim(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(ROOT)
        with tempfile.TemporaryDirectory() as work:
            interpreter = Path(work) / "icint20.asm"
            RUN["CBR3"]["prepare_interpreter"](interpreter)
            source = interpreter.read_text("ascii")
            self.assertEqual(source.count("GRTRIM   LTR"), 1)
            padded = RUN["padded_interpreter"](source)
            self.assertNotIn("GRTRIM", padded)
            self.assertIn(RUN["TRIM_ANCHOR"], padded)
            removed = len(source.splitlines()) - len(padded.splitlines())
            self.assertEqual(removed, 19)
            start = source.index("* CBR.8 D8:")
            for line in source[start:].splitlines()[:removed]:
                self.assertLessEqual(len(line), 71, line)
            with self.assertRaises(ValueError):
                RUN["padded_interpreter"](padded)

    def test_second_interpreter_steps_are_renamed(self):
        head = ("//J JOB\n//ASM      EXEC PGM=IFOX00\n//SYSGO DD DSN=&&OBJSET,DISP=(MOD,PASS)\n"
                "//LKED     EXEC PGM=IEWL,COND=(4,LT,ASM)\n//SYSLIN DD DSN=&&OBJSET\n"
                "//SYSLMOD DD DSN=&&GOSET(RUNMOD)\n")
        renamed = RUN["renamed_head"](head, "T")
        self.assertNotIn("JOB", renamed)
        self.assertIn("//ASMT     EXEC", renamed)
        self.assertIn("//LKEDT    EXEC PGM=IEWL,COND=(4,LT,ASMT)", renamed)
        self.assertIn("&&TOBJ", renamed)
        self.assertIn("&&TLOAD(RUNMOD)", renamed)

    def test_campaign_deck_has_expected_steps_and_valid_record_lengths(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(ROOT)
        CORE.batch_password = lambda config: "OFFLINE"
        config = CORE.load_config()
        with tempfile.TemporaryDirectory() as work:
            interpreter = Path(work) / "icint20.asm"
            RUN["CBR3"]["prepare_interpreter"](interpreter)
            trimmed = Path(work) / "icint20-trim.asm"
            trimmed.write_text(interpreter.read_text("ascii"), encoding="ascii")
            image = IMAGE + "\n".join(RUN["CBR3"]["WRAPPERS"]) + "\nZ\n"
            deck, expected = RUN["campaign"](config, interpreter, trimmed, image, image)
        RUN["check_deck"](deck, expected)
        self.assertEqual(len(expected), len(set(expected)))
        self.assertEqual(deck.count("@@STEP "), 1 + 8 + 3 + 8 + 8 + 2 + 4)
        for name in ("ASM", "LKED", "ASMT", "LKEDT", "ST", "SC", "RT", "RC", "P1", "P6",
                     "TSB", "TSS", "TST", "TSC", "TRB", "TRS", "TRT", "TRC", "Q6", "Q7",
                     "CMPB", "CMPS", "CMPT", "CMPC", "ASB", "ASS", "AST", "ASC"):
            self.assertEqual(expected[name], 0, name)
        for name in ("SB", "SS", "RB", "RS", "P7", "E1", "E2", "E3"):
            self.assertEqual(expected[name], RUN["OBSERVE"], name)
        self.assertIn("//HEADERS  DD DSN=", deck)
        self.assertIn("//HEADERS  DD DSN=&&HDRLIB,DISP=(OLD,PASS)", deck)
        self.assertIn("DCB=(DSORG=PO,RECFM=FB,LRECL=80,BLKSIZE=80)", deck)
        for member in ("SYNHDR", "TRNHDR", "CGHDR"):
            self.assertIn(f"DSN=&&HDRLIB({member})", deck)
        self.assertEqual(deck.count("PGM=IFOX00,REGION=4000K"), 4)
        self.assertEqual(deck.count("PARM='OBJECT,NODECK,NOLIST,NOXREF'"), 4)
        self.assertNotIn("XREF(NO)", deck)
        self.assertEqual(deck.count("PARM='F/LN/'"), 1)
        self.assertEqual(deck.count("PGM=*.LKEDT.SYSLMOD"), 8 + 2)


if __name__ == "__main__":
    unittest.main()
