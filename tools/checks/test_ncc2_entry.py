"""Offline checks of the restored CGB listing repair and private selection."""
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

R = runpy.run_path(str(Path(__file__).with_name("run-ncc2-entry")))
C, D = R["C"], R["D"]


def saved(index, data):
    begin, end = D["MR10"]["save_markers"]("intcode", index)
    return begin + "\n" + data + end + "\n"


OLD = "1 G622L1\nZ\n"
NEW = "2 G622L2\nZ\n"
TAIL = D["LIT"]["WRAPPER"] + "\nZ\n"
REPORT = saved(7, NEW) + saved(27, OLD + TAIL)


class Repair(unittest.TestCase):
    def test_only_listing_changed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = C["candidate_sources"](root, "cbr8")["CGB"].read_text()
            new = C["candidate_sources"](root, D["PROFILE"])["CGB"].read_text()
            self.assertEqual(new.count("WRCH(HOSTNAMECHAR(V!I))"), 1)
            body, helpers = old.split("AND OBJCHAR(CH) = VALOF")
            helpers = "AND OBJCHAR(CH) = VALOF" + helpers
            self.assertLess(new.index("AND CGENTRY"), new.index(helpers))
            self.assertLess(new.index(helpers), new.index("LET CGSTRING"))
            restored = new.replace(helpers + "\n", "").replace("WRCH(HOSTNAMECHAR(V!I))", "WRCH(V!I)")
            self.assertEqual(restored.rstrip(), body.rstrip())
            self.assertIn('GENLAB(M, " ENTRY TO ")', new)

    def test_private_decks(self):
        config = R["N"]["CORE"]["load_config"]()
        with tempfile.TemporaryDirectory() as tmp:
            deck, spec = R["build"](config, Path(tmp))
            self.assertEqual(len(spec["steps"]), 6)
            self.assertIn("(RSTCOMP),DISP=SHR", deck)
            self.assertIn("DSN=&&CGB,UNIT=SYSDA", deck)
            self.assertNotIn("DISP=MOD", deck)
        trial, spec = R["trial"](config, R["image_from"](REPORT))
        self.assertEqual(len(spec["steps"]), 68)
        self.assertEqual(trial.count("//INTIN    DD DSN=&&INNEW,DISP=(OLD,PASS)"), 14)
        self.assertNotIn("(RSTCOMP)", trial)
        self.assertIn(NEW + TAIL, trial)
        self.assertNotIn(OLD, trial)

    def test_replace_one_module(self):
        self.assertEqual(R["image_from"](REPORT), NEW + TAIL)

    def test_already_rebuilt(self):
        report = saved(7, NEW) + saved(27, NEW + TAIL)
        with self.assertRaisesRegex(ValueError, "unchanged"):
            R["image_from"](report)
        self.assertEqual(R["image_from"](report, allow_current=True), NEW + TAIL)

    def test_reject_bad_candidate(self):
        for text in (NEW.replace("622", "620"), OLD, NEW + NEW):
            with self.subTest(text=text), self.assertRaises(ValueError):
                R["image_from"](saved(7, text) + saved(27, OLD + TAIL))

    def test_require_correct_comment(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(R["E"], {"judge": lambda *a, **kw: None}):
            path = Path(tmp) / "SRCIT"
            for name in ("STARP", "START"):
                code = [""] * 41
                code[18] = "L1 EQU * ENTRY TO " + name
                path.write_bytes("".join(line.ljust(80) for line in code).encode("cp037"))
                if name == "START":
                    with patch("builtins.print"):
                        R["check_trial"](R["TEST"], {}, "", "", Path(tmp))
                else:
                    with self.assertRaisesRegex(ValueError, "START"):
                        R["check_trial"](R["TEST"], {}, "", "", Path(tmp))

    def test_job605_internal_failure_blocks_candidate(self):
        steps = ["C07CMP", "C07CG", "SVCGB", "SBCGB", "SUCGB", "SECGB"]
        receipt = "JOB RESULT: SUCCESS\n" + "".join(f"{s} TEST RC=0000\n" for s in steps)
        report = (" INTCODE SYSTEM ENTERED\n REPORT:   NAME NOT DECLARED\n HOSTNAMECHAR\n"
                  " EXECUTION CYCLES = 5557806, CODE = 8\n INTCODE SYSTEM ENTERED\n"
                  " EXECUTION CYCLES = 1639290, CODE = 0\n" + REPORT)
        with tempfile.TemporaryDirectory() as tmp, patch("builtins.print") as output:
            with self.assertRaisesRegex(ValueError, r"C07CMP/C07CG codes \[8, 0\]"):
                R["check_build"](R["BUILD"], {"steps": steps}, report, receipt, Path(tmp))
            self.assertIn("HOSTNAMECHAR", output.call_args.args[0])
            self.assertFalse((Path(tmp) / "candidate.intcode").exists())
