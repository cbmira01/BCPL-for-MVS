"""Offline checks of the CBR.9 restored-compiler build tool: no MVS job is submitted."""
from pathlib import Path
import os
import re
import runpy
import tempfile
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
TOOL = runpy.run_path(str(ROOT / "tools/bootstrap/build-restored-compiler"))
CORE = TOOL["COMPILER"].core
CORE.batch_password = lambda config: "OFFLINE"


def build_deck():
    config = CORE.load_config()
    with tempfile.TemporaryDirectory(dir=ROOT / "workarea") as work:
        paths, blib_paths = TOOL["prepare_sources"](Path(work))
        return TOOL["build_deck"](CORE, config, paths, blib_paths)


class BuildJob(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT / "workarea").mkdir(exist_ok=True)
        cls.deck = build_deck()

    def test_steps_match_the_plan(self):
        steps = re.findall(r"^//(\w+) +EXEC ", self.deck, re.M)
        self.assertEqual(steps, TOOL["expected_steps"]())
        self.assertEqual(len(set(steps)), len(steps))

    def test_build_job_writes_no_permanent_dataset(self):
        self.assertNotIn("DISP=(NEW,KEEP)", self.deck)
        self.assertNotIn("DISP=(NEW,CATLG)", self.deck)
        self.assertNotRegex(self.deck, r"DSN=HERC02\.BCPL\.(BOOT|CAMBRIDG)\.[A-Z]+\([A-Z0-9]+\),DISP=(NEW|MOD|OLD)")
        # every BOOT_INTCODE member is only read
        for unit in TOOL["UNITS"]:
            self.assertIn(f"DSN=HERC02.BCPL.BOOT.INTCODE({unit}),DISP=SHR", self.deck)

    def test_all_ten_units_blib_and_profile_sections_are_saved(self):
        for unit in TOOL["UNITS"]:
            for prefix in ("SB", "SU", "SE"):
                self.assertEqual(len(re.findall(rf"^//{prefix}{unit} +EXEC", self.deck, re.M)), 1)
        self.assertIn("//SVBLA ", self.deck.replace("SVBLA   ", "SVBLA "))
        self.assertIn("//SVBLB ", self.deck.replace("SVBLB   ", "SVBLB "))
        for section in TOOL["CANDIDATE"]["PROFILES"][TOOL["IMAGE_PROFILE"]]:
            self.assertIn(f"//SV{section} ", self.deck)

    def test_unit_copy_never_concatenates_unlike_block_sizes(self):
        for unit in TOOL["UNITS"]:
            step = re.search(rf"(?ms)^//SU{unit} +EXEC.*?^//\*$", self.deck)[0]
            self.assertEqual(step.count("DD DSN="), 1)
            self.assertNotIn("DD *", step)
            self.assertIn(f"BOOT.INTCODE({unit}),DISP=SHR", step)

    def test_save_markers_are_unique(self):
        begins = re.findall(r"@@BCPL-INTCODE-(\d+)-BEGIN@@", self.deck)
        self.assertEqual(len(begins), len(set(begins)))

    def test_blib_variants_come_from_the_mr10_kit_source(self):
        self.assertNotIn("BOOT.SOURCE(BLIB)", self.deck)
        self.assertEqual(self.deck.count("&&OC12,"), 2)  # OCODE out, CG in
        self.assertEqual(self.deck.count("&&OC13,"), 2)
        self.assertIn("//INTCODE  DD  DSN=&&BLIBIA,", self.deck)
        self.assertIn("//INTCODE  DD  DSN=&&BLIBIB,", self.deck)
        self.assertIn("I = N/4", self.deck)
        self.assertIn("I = N/2", self.deck)

    def test_trnb_is_the_four_byte_icint20_derivative(self):
        self.assertIn("OCODE WRBYTE uses the four-byte ICINT20 word layout", self.deck)

    def test_records_fit(self):
        for line in self.deck.splitlines():
            self.assertLessEqual(len(line), 71 if line.startswith("//") else 80, line)


class HostStage(unittest.TestCase):
    def test_assemble_rejects_a_failed_step(self):
        codes = dict.fromkeys(TOOL["expected_steps"](), "0000")
        codes["C13CG"] = "0008"
        receipt = "\n".join(f"  {k} PGM RC={v}" for k, v in codes.items())
        with self.assertRaises(ValueError):
            TOOL["assemble"]("", receipt)

    def test_assemble_rejects_a_missing_step(self):
        codes = dict.fromkeys(TOOL["expected_steps"](), "0000")
        del codes["SVBLB"]
        receipt = "\n".join(f"  {k} PGM RC={v}" for k, v in codes.items())
        with self.assertRaises(ValueError):
            TOOL["assemble"]("", receipt)

    def test_install_deck_writes_only_the_two_camb_members(self):
        CORE.batch_password = lambda config: "OFFLINE"
        config = CORE.load_config()
        with tempfile.TemporaryDirectory() as work:
            interpreter = Path(work) / "icint20.asm"
            TOOL["INST"]["interpreter_source"](interpreter)
            deck = TOOL["install_deck"]("1 LIP2 X4 G1L1\nZ\n", interpreter, config)
        self.assertEqual(deck.count("NAME ICINT20G(R)"), 1)
        self.assertIn("DSN=HERC02.BCPL.CAMBRIDG.INTCODE(RSTCOMP),DISP=SHR", deck)
        self.assertNotIn("CBR6COMP", deck)
        self.assertNotIn("ICINT20F", deck)
        self.assertNotIn("BOOT.INTCODE", deck)
        self.assertEqual(tuple(re.findall(r"^//(\w+) +EXEC ", deck, re.M)), ("ASM", "LKED", "CPY", "V1"))

    def test_image_only_install_leaves_camb_load_alone(self):
        config = CORE.load_config()
        with tempfile.TemporaryDirectory() as work:
            interpreter = Path(work) / "icint20.asm"
            TOOL["INST"]["interpreter_source"](interpreter)
            deck = TOOL["install_deck"]("1 LIP2 X4 G1L1\nZ\n", interpreter, config, write_load=False)
        self.assertNotIn("CAMBRIDG.LOAD", deck)
        self.assertNotIn("NAME ICINT20G", deck)
        self.assertIn("PGM=*.LKED.SYSLMOD", deck)
        self.assertIn("INTCODE(RSTCOMP),DISP=SHR", deck)
        self.assertEqual(tuple(re.findall(r"^//(\w+) +EXEC ", deck, re.M)), ("ASM", "LKED", "CPY", "V1"))


class Hint(unittest.TestCase):
    def test_printed_install_command_is_image_only(self):
        source = (ROOT / "tools/bootstrap/build-restored-compiler").read_text()
        self.assertIn("--install --image-only --from", source)
        self.assertNotIn("--install --from {out}", source)


class RebuildFlags(unittest.TestCase):
    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "tools/bootstrap/build-restored-compiler"), *args],
                              capture_output=True, text=True)

    def test_rebuild_rejects_other_modes(self):
        for extra in ("--install", "--image-only", "--prepare-only", "--replace"):
            result = self.run_tool("--rebuild", extra)
            self.assertEqual(result.returncode, 2, extra)
            self.assertIn("--rebuild takes only --out", result.stderr)

    def test_out_needs_rebuild(self):
        result = self.run_tool("--out", "x")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--out is used with --rebuild", result.stderr)


class Oracle(unittest.TestCase):
    def test_variant_selected_by_installed_module(self):
        installed = "1 LIP2 X1 G60L60\nZ\n"
        good = "1 LIP2 X1 G60L60\nZ\n"
        bad = "1 LIP2 X2 G60L60\nZ\n"
        chosen, table = TOOL["select_blibi"]({"A": bad, "B": good}, installed)
        self.assertEqual(chosen, "B")
        self.assertIn("variant A", table)

    def test_wrapping_and_continuations_do_not_matter(self):
        self.assertEqual(TOOL["normalized"]("L1 SP3 LIG8/\n5 K7\nZ"), TOOL["normalized"]("L1  SP3 LIG85\nK7 Z"))

    def test_spool_noise_and_empty_modules_are_removed(self):
        raw = ("\nDATA SET UTILITY - GENERATE      PAGE 0001\n\nPROCESSING ENDED AT EOD\n"
               "JL2\n$ 1 L1 X4\nZ\n\n\nZ\n$ 2 L2 X4\nG60L1\nZ\n")
        out = TOOL["clean_intcode"](raw)
        self.assertEqual(out, "JL2\n$ 1 L1 X4\nZ\n$ 2 L2 X4\nG60L1\nZ\n")

    def test_label_renumbering_is_classified(self):
        installed = "$ 1 JL5 5 LIP2 TL5 X4 G60L1\nZ\n$ 2 L1 X4 G70L2\nZ\n"
        image = "$ 1 JL7 7 LIP2 TL7 X4 G60L1\nZ\n$ 2 L2 X4 G70L2\nZ\n"
        rows = TOOL["compare_installed"](image, installed)
        self.assertIn("identical except label numbers", rows)
        self.assertIn("differs (beyond label numbers)", rows)

    def test_four_byte_packstring_edit(self):
        src = (ROOT / "richards-bcpltape/mr10/bcplkit/blib").read_text("ascii")
        out = TOOL["four_byte_blib"](src)
        self.assertIn("I = N/4", out)
        self.assertNotIn("N/2", out)
        self.assertNotIn("(N&1)", out)
        self.assertEqual(out.count("PACKSTRING"), src.count("PACKSTRING"))
        self.assertIn("AND UNPACKSTRING", out)

    def test_no_variant_matches(self):
        chosen, _ = TOOL["select_blibi"]({"A": "1 LIP2 X2 G60L60\nZ\n"}, "1 LIP2 X1 G60L60\nZ\n")
        self.assertIsNone(chosen)

    def test_compare_installed_reports_identical_and_different(self):
        installed = "1 LIP2 X1 G60L60\nZ\n2 LIP2 X1 G70L70\nZ\n"
        image = "1 LIP2 X1 G60L60\nZ\n2 LIP2 X9 G70L70\nZ\n"
        rows = TOOL["compare_installed"](image, installed)
        self.assertIn("identical", rows)
        self.assertIn("differs", rows)


if __name__ == "__main__":
    unittest.main()
