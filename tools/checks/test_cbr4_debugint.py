"""Exercise CBR.4 codegen guards and both private native decks off-target."""
import importlib.util
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
PROBE = runpy.run_path(str(HERE / "run-cbr4-debugint"))
SPEC = importlib.util.spec_from_file_location(
    "dr5_debugint_tests", HERE / "test_dr5_debugint_verification.py")
DR5 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DR5)


class CBR4DebugintTests(unittest.TestCase):
    def test_private_cards_use_only_temporary_runtime(self):
        historical = DR5.DebugintPrivateDeckTests()
        historical.setUp()
        self.addCleanup(historical.doCleanups)
        ordinary = historical.ordinary()
        for formtree in (True, False):
            source = PROBE["candidate"](historical.source, formtree)
            deck = PROBE["PRIVATE"]["private_cards"](ordinary, source)
            self.assertIn("         ST    1,1240(12)", deck)
            self.assertNotIn("         ST    1,600(12)", deck)
            self.assertIn("         CLI   310(8),X'04'", deck)
            expected_owner = "01" if formtree else "00"
            self.assertIn(f"         CLI   150(8),X'{expected_owner}'", deck)
            self.assertIn("C     1,CB4G150" if formtree else "C     1,=X'C7D3F258'", deck)
            self.assertNotIn(" INCLUDE OBJ(BCPLMAIN)", deck)
            self.assertEqual(deck.count(" INCLUDE OBJ(BLIB)"), 1)

    def test_generated_reference_and_export_are_checked_separately(self):
        generated = (
            "         L  4,1240(12)\n"
            "         L  4,600(12)\n"
            "         DC F'1240'\n         DC F'0'\n"
            "         DC F'4'\n         DC A(L1)\n"
            "         DC F'600'\n         DC A(L2)\nL998 EQU *\n"
        )
        PROBE["check_codegen"](generated, True)
        with self.assertRaises(ValueError):
            PROBE["check_codegen"](generated.replace("1240(12)", "600(12)"), True)
        vacant = generated.replace("         DC F'600'\n         DC A(L2)\n", "")
        with self.assertRaises(ValueError):
            PROBE["check_codegen"](vacant, False)
        PROBE["check_codegen"](vacant.replace("         L  4,600(12)\n", ""), False)

    def test_compile_recovery_uses_original_printer_bytes(self):
        report = (
            b"EXECUTION CYCLES = 99, CODE = 0\n"
            b"@@BCPL-CODE-BEGIN@@\n* ASSEMBLER COMMENT \xe9\n@@BCPL-CODE-END@@\n"
        )

        def receipt(folder, job, name, steps, env, cursor, *, last_rc):
            (folder / f"{name}-report.log").write_bytes(report)
            return report.decode("utf-8", errors="replace")

        def verify(text):
            self.assertEqual(PROBE["COMPILER"]["execution_code"](text), 0)
            code = PROBE["COMPILER"]["extract_code"](text)
            self.assertEqual(code.encode("latin-1"), b"* ASSEMBLER COMMENT \xe9\n")
            return ["CODE recovered"]

        with tempfile.TemporaryDirectory() as directory, patch.dict(
                PROBE["COMMON"], {"run": lambda *args: "JOB 2368\n",
                                  "receipt": receipt}):
            self.assertTrue(PROBE["run_job"](Path(directory), "CB4FORM",
                                             "//CB4FORM JOB TEST\n", [], {}, verify))

    def test_native_receipt_requires_map_and_exact_records(self):
        report = (
            "CROSS REFERENCE TABLE\n"
            "  BCRG0907  00   200\n  BCPLMAIN 200  500\n"
            "  BLIB      700  500\n  BCPLREG  C00  1C\n"
            "  LOCATION  REFERS TO SYMBOL  IN CONTROL SECTION\n"
            "AUTHORIZATION CODE IS\nCBR4 FORMTREE 73\n"
        )
        expected = ["CBR4 FORMTREE 73"]
        self.assertEqual(PROBE["check_receipt"](report, "BCRG0907", expected), expected)
        for invalid in (report.replace("  BLIB", "  COMPBLIB"),
                        report.replace("FORMTREE 73", "FORMTREE 74"),
                        report + "CBR4 FORMTREE 73\n"):
            with self.assertRaises(ValueError):
                PROBE["check_receipt"](invalid, "BCRG0907", expected)


if __name__ == "__main__":
    unittest.main()
