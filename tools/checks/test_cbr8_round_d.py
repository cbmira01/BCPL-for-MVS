"""Offline checks of the CBR.8 round D runner: no MVS job is submitted."""
from pathlib import Path
import os
import runpy
import tempfile
import unittest

RUN = runpy.run_path(str(Path(__file__).with_name("run-cbr8-round-d")))
A = RUN["A"]
CORE = RUN["COMPILER"].core
ROOT = Path(__file__).resolve().parents[2]
IMAGE = "G1L10 G2L20\nZ\nG13L1 G15L4 G26L5 G29L1 G33L2 G39L3 G40L1 G41L1 G42L1 G43L1\nZ\nG50L6\nZ\n"


def deck():
    os.chdir(ROOT)
    CORE.batch_password = lambda config: "OFFLINE"
    config = CORE.load_config()
    with tempfile.TemporaryDirectory() as work:
        interpreter = Path(work) / "icint20.asm"
        A["CBR3"]["prepare_interpreter"](interpreter)
        image = IMAGE + "\n".join(A["CBR3"]["WRAPPERS"]) + "\nZ\n"
        return RUN["campaign"](config, interpreter, image)


class RoundD(unittest.TestCase):
    def test_float_services_patch_both_halves(self):
        os.chdir(ROOT)
        with tempfile.TemporaryDirectory() as work:
            interpreter = Path(work) / "icint20.asm"
            image = RUN["float_services"](interpreter, IMAGE)
            text = interpreter.read_text("ascii")
        self.assertEqual(text.count("         BE    FLTGO\n"), 1)  # X46 comes from the source
        self.assertEqual(text.count("FLTREC   DS    0H"), 1)
        self.assertIn("CBR.8 D8", text)  # the trim block is kept
        self.assertTrue(image.rstrip().endswith("\n311 LIP3 LIP2 X46 X4 G311L311\nZ"))
        with self.assertRaises(ValueError):
            RUN["float_services"](Path("/nonexistent/x.asm"), image)

    def test_deck_shape(self):
        text, expected = deck()
        RUN["B"]["check_deck"](text, expected)
        for name in ("DB0", "DE4", "DE5", "DR1", "CK4", "CK5"):
            self.assertEqual(expected[name], 0, name)
        for name in ("DE1", "DE2", "DE3", "DE6", "DE7", "DE8"):
            self.assertEqual(expected[name], A["OBSERVE"], name)
        for parm in ("'/LN/'", "'R1/LN/'", "'K/LN/'", "'F/LN/'", "'Q/LN/'", "'A/LN/'"):
            self.assertIn(f"PARM={parm}", text)
        self.assertEqual(text.count("PGM=IEBCOMPR"), 2)
        self.assertIn("GET \"NOSUCH\"", text)

    def test_findings_match_predictions(self):
        err = "ERROR line 5\nCOMPILATION FAILED\n"
        segs = {"DE1": err * 2 + "OCODE size = 15\n", "DE2": err, "DE3": "Input HEADERS(NOSUCH) not provided for GET\n",
                "DE4": "Unknown compilation option K ignored\n", "DE5": "", "DE6": err * 2,
                "DE7": err * 2 + "Section x\n", "DE8": "Warning, the A option\n"}
        receipt = ("DE1 X RC=0008\nDE2 X RC=0008\nDE3 X RC=0008\nDE6 X RC=0008\nDE7 X RC=0008\n")
        lines = RUN["findings"](segs, receipt)
        self.assertEqual([l for l in lines if "FINDING" in l], [])
        segs["DE5"] = "Unknown compilation option F ignored\n"
        lines = RUN["findings"](segs, receipt)
        self.assertTrue(any(l.startswith("E5") and "FINDING" in l for l in lines))


if __name__ == "__main__":
    unittest.main()
