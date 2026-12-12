"""Offline checks of the CBR.9 restored-compiler build tool: no MVS job is submitted."""
from pathlib import Path
import os
import re
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
TOOL = runpy.run_path(str(ROOT / "tools/bootstrap/build-restored-compiler"))
CORE = TOOL["COMPILER"].core
CORE.batch_password = lambda config: "OFFLINE"


def build_deck():
    config = CORE.load_config()
    with tempfile.TemporaryDirectory(dir=ROOT / "workarea") as work:
        paths = TOOL["CANDIDATE"]["candidate_sources"](Path(work), TOOL["PROFILE"])
        return TOOL["build_deck"](CORE, config, paths)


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
        self.assertIn("//SVBLIBI ", self.deck)
        for section in TOOL["CANDIDATE"]["PROFILES"][TOOL["PROFILE"]]:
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

    def test_blib_is_compiled_from_boot_source(self):
        self.assertIn("DSN=HERC02.BCPL.BOOT.SOURCE(BLIB),DISP=SHR", self.deck)
        self.assertEqual(self.deck.count("&&OC12,"), 2)  # OCODE out, CG in
        self.assertIn("//INTCODE  DD  DSN=&&BLIBI,", self.deck)

    def test_records_fit(self):
        for line in self.deck.splitlines():
            self.assertLessEqual(len(line), 71 if line.startswith("//") else 80, line)


class HostStage(unittest.TestCase):
    def test_assemble_rejects_a_failed_step(self):
        codes = dict.fromkeys(TOOL["expected_steps"](), "0000")
        codes["C12CG"] = "0008"
        receipt = "\n".join(f"  {k} PGM RC={v}" for k, v in codes.items())
        with self.assertRaises(ValueError):
            TOOL["assemble"]("", receipt)

    def test_assemble_rejects_a_missing_step(self):
        codes = dict.fromkeys(TOOL["expected_steps"](), "0000")
        del codes["SVBLIBI"]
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


if __name__ == "__main__":
    unittest.main()
