"""Offline tests for the D8 native-compiler restoration (Guide Step 10). No MVS access."""
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/reconstruction"))
import contract                                   # noqa: E402
import verify                                     # noqa: E402

RESTORE = ROOT / "tools/reconstruction/restore-native-compiler"


class Contract(unittest.TestCase):
    def test_step10_operations_follow_the_extensions_and_are_declared(self):
        ops = [op for op in contract.OPERATIONS if op.guide == "10"]
        self.assertEqual([op.check for op in ops],
                         ["native-restore", "native-load-members", "native-obj-members", "native-jcl-members"])
        self.assertTrue(ops[0].writes)
        self.assertEqual(contract.OPERATIONS[-4:], tuple(ops))

    def test_inventory_after_restoration(self):
        verify.required_inventory("CAMB_LOAD_NATIVE", frozenset(("ICINT20G", "CBRCOMP")))
        verify.required_inventory("CAMB_OBJ_NATIVE", verify.NATIVE_OBJ_MEMBERS)
        verify.required_inventory("CAMB_JCL_NATIVE", verify.NATIVE_JCL_MEMBERS)
        with self.assertRaises(verify.VerificationError):
            verify.required_inventory("CAMB_LOAD_NATIVE", frozenset(("ICINT20G",)))   # CBRCOMP missing
        with self.assertRaises(verify.VerificationError):
            verify.required_inventory("CAMB_OBJ_NATIVE", verify.NATIVE_OBJ_MEMBERS - {"NCCLIB"})

    def test_step6_still_expects_exactly_the_bootstrap_interpreter(self):
        verify.required_inventory("CAMB_LOAD_RESTORED", frozenset(("ICINT20G",)))
        with self.assertRaises(verify.VerificationError):
            verify.required_inventory("CAMB_LOAD_RESTORED", frozenset(("ICINT20G", "CBRCOMP")))

    def test_expected_members_match_what_the_jobs_write(self):
        text = (ROOT / "native-cambridge-compiler/jcl/nccrt.jcl").read_text("ascii")
        written = set(re.findall(r"^//SYS(?:GO|UT2) +DD DSN=HERC02\.BCPL\.CAMBRIDG\.OBJ\((\w+)\)", text, re.M))
        self.assertEqual(written, set(verify.NATIVE_OBJ_MEMBERS))
        procs = set(re.findall(r"(?m)^ +(NCC\w+): native-cambridge-compiler/jcl/\w+\.jcl$", (ROOT / "config/dspal.yaml").read_text()))
        self.assertEqual(procs, set(verify.NATIVE_JCL_MEMBERS))


class Script(unittest.TestCase):
    def test_syntax_and_no_fail_fast(self):
        self.assertEqual(subprocess.run(["bash", "-n", str(RESTORE)]).returncode, 0)
        text = RESTORE.read_text()
        for bad in ("set -e", "set -u", "pipefail"):
            self.assertNotIn(bad, text)
        self.assertNotRegex(text, r"(?m)^\s*exit\b")

    def test_refuses_without_the_seed_image_digest(self):
        text = RESTORE.read_text()
        self.assertIn("dd52dd2756102730a3f80f927e9f02d5fdc632933fc35b0ccb132865a2cf2a83", text)
        self.assertIn("tools/checks/run-ncc5-install --run", text)
        self.assertIn("tools/checks/judge-ncc5", text)
        self.assertTrue(RESTORE.stat().st_mode & 0o111)


if __name__ == "__main__":
    unittest.main()
