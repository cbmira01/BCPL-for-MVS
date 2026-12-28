"""Offline checks of the tape-copy JCL generator and the reference tailoring step (REL.2 E1, proposed)."""
from pathlib import Path
import sys
import unittest

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import tape_jcl as t  # noqa: E402

SAMPLE = """//HDR0     EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=*
//SYSUT1   DD DSN=HERC02.BCPL.CAMBRIDG.LIBRARY(LIBHDR),DISP=SHR
//SYSUT2   DD DSN=HERC02.BCPL.CAMBRIDG.LIBRARY(SYNHDR),UNIT=SYSDA,
//             DISP=SHR
//SYSIN    DD DATA,DLM=Z9
  THIS DATA MENTIONS NOTHING
Z9
//* SEE HERC02.BCPL.CAMBRIDG.OBJ
"""
SHIPPED = {"CAMB_JCL": ["NCCRT", "NCCAPP", "NCCREB", "NCCMOD", "NCCDBG"],
           "BOOT_JCL": ["BLDBMAIN", "BLDCORCO", "BLDCORLB", "BCPLDEMO", "BCPLTIME", "BCPLQSAM"],
           "MR10_JCL": ["IC19BLD", "MRLANGDM", "MRBCDEMO", "MRREGRES"]}


class TapeCopy(unittest.TestCase):
    def test_sample_round_trip_and_tailoring(self):
        tape = t.to_tape_copy(SAMPLE, "S")
        t.verify(SAMPLE, tape, "S")
        self.assertNotIn("HERC02.BCPL.CAMBRIDG.LIBRARY", "\n".join(tape.splitlines()[3:6]))
        self.assertIn("@HLQ@.BCPL.@SITE@.CAMBRIDG.LIBRARY(LIBHDR)", tape)
        out = t.tailor(tape, "TRYA", "ONE")
        # The 69-column statement exceeds the worst-case width, so the generator pre-wrapped it at the comma.
        self.assertIn("//SYSUT1   DD DSN=TRYA.BCPL.ONE.CAMBRIDG.LIBRARY(LIBHDR),\n//             DISP=SHR", out)
        self.assertNotIn("@HLQ@", out)
        self.assertNotIn("@SITE@", out)
        self.assertIn("  THIS DATA MENTIONS NOTHING", out)

    def test_worst_case_names_stay_inside_column_71(self):
        long_line = '//SYSUT2   DD DSN=HERC02.BCPL.CAMBRIDG.LIBRARY(SYNHDR),DISP=(NEW,PASS)'
        text = long_line + "\n"
        tape = t.to_tape_copy(text, "L")
        self.assertTrue(all(len(l) <= t.WIDTH for l in tape.splitlines()[len(t.HEADER):]))
        worst = t.tailor(tape, "ABCDEFGH", "ABCDEFGH")
        self.assertTrue(all(len(l) <= 71 for l in worst.splitlines()[len(t.HEADER):]))
        t.verify(text, tape, "L")

    def test_refusals(self):
        with self.assertRaisesRegex(t.TapeJclError, "cannot wrap"):
            t.to_tape_copy("//X DD DSN=HERC02.BCPL.CAMBRIDG.LIBRARY(" + "A" * 24 + ")\n")
        with self.assertRaisesRegex(t.TapeJclError, "inside in-stream data"):
            t.to_tape_copy("//S DD DATA,DLM=Z9\nHERC02.BCPL.X\nZ9\n")
        with self.assertRaisesRegex(t.TapeJclError, "JOB card"):
            t.to_tape_copy("//ABC JOB (1),'X'\n")
        with self.assertRaisesRegex(t.TapeJclError, "unterminated"):
            t.to_tape_copy("//S DD DATA,DLM=Z9\nabc\n")
        with self.assertRaisesRegex(t.TapeJclError, "outside the standard prefix"):
            t.to_tape_copy("//S DD DSN=HERC02.OTHER.X,DISP=SHR\n")
        with self.assertRaisesRegex(t.TapeJclError, "past column"):
            t.to_tape_copy("//S DD DSN=" + "A" * 70 + ",DISP=SHR\n")

    def test_tailor_validates_names_and_data(self):
        tape = t.to_tape_copy(SAMPLE)
        for bad in ("", "TOOLONGNAME", "1ABC", "a b"):
            with self.assertRaises(t.TapeJclError):
                t.tailor(tape, bad, "SITE")
        with self.assertRaises(t.TapeJclError):
            t.tailor("//S DD DATA,DLM=Z9\n@HLQ@\nZ9\n", "A", "B")

    def test_verify_catches_tampering(self):
        tape = t.to_tape_copy(SAMPLE, "S")
        for name, bad in (("token", tape.replace("@SITE@", "@SITX@", 1)),
                          ("leftover", tape.replace("@HLQ@.BCPL.@SITE@.", "HERC02.BCPL.", 1)),
                          ("data", tape.replace("NOTHING", "SOMETHING")),
                          ("dropped", "\n".join(l for l in tape.splitlines() if "SYSPRINT" not in l) + "\n"),
                          ("header", tape.replace("TAPE COPY", "COPY"))):
            with self.subTest(name), self.assertRaises(t.TapeJclError):
                t.verify(SAMPLE, bad, "S")

    def test_every_shipped_job_body_has_a_verified_tape_copy(self):
        dspal = yaml.safe_load((ROOT / "config/dspal.yaml").read_text())["datasets"]
        count = 0
        for key, members in SHIPPED.items():
            for m in members:
                src = (ROOT / dspal[key]["members"][m]).read_text()
                tape = t.to_tape_copy(src, m)
                t.verify(src, tape, m)
                self.assertNotIn("HERC02", "\n".join(l for l in tape.splitlines()
                                                     if not l.startswith("//*")))
                for site in ("A", "ABCDEFGH"):
                    t.tailor(tape, site, site)
                count += 1
        self.assertEqual(count, 15)


if __name__ == "__main__":
    unittest.main()
