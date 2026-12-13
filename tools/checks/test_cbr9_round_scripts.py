"""Offline checks of the CBR.9 operator scripts: syntax and operator-policy rules only."""
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ("tools/checks/run-cbr9-round-a", "tools/checks/run-cbr9-round-c")


class OperatorScripts(unittest.TestCase):
    def test_syntax_and_policy(self):
        for name in SCRIPTS:
            path = ROOT / name
            self.assertEqual(subprocess.run(["bash", "-n", str(path)]).returncode, 0, name)
            text = path.read_text()
            self.assertIsNone(re.search(r"^\s*set\s+-", text, re.M), name)
            self.assertIsNone(re.search(r"^\s*exit\b", text, re.M), name)
            self.assertTrue(all(len(l) <= 100 for l in text.splitlines()), name)

    def test_round_c_covers_the_baseline_and_the_rebuilt_image(self):
        text = (ROOT / "tools/checks/run-cbr9-round-c").read_text()
        for suite in ("mr10", "mr10-probes", "mr10-coroutines-supported", "coroutine-contract",
                      "icint20g", "bootstrap", "runtime-extensions", "bcpltime", "bcplqsam", "coroutines"):
            self.assertIn(f"|{suite}|", text, suite)
        self.assertIn("CAMBRIDGE_ICINT20_IMAGE=RSTCOMP", text)
        self.assertIn("CAMBRIDGE_HOST=icint20g", text)
        self.assertNotIn("--allow-device", text)
        # expected baseline return codes
        self.assertIn('"mr10-probes|mr10-probes||none|1"', text)
        self.assertIn('"bcplqsam|bcplqsam||production|2"', text)


if __name__ == "__main__":
    unittest.main()
