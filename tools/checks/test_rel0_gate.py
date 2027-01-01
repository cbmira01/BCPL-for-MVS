"""Offline checks of the REL.0 rebuild-gate bench script. Nothing is run on MVS."""
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]
GATE = ROOT / "tools/checks/run-rel0-rebuild-gate"
BSL4 = ROOT / "tools/checks/run-bsl4-closing-gate"


def words(path, name):
    return re.search(rf'(?m)^{name}="([^"]+)"', path.read_text()).group(1).split()


class Rel0Gate(unittest.TestCase):
    def test_syntax_no_fail_fast_no_top_level_exit(self):
        self.assertEqual(subprocess.run(["bash", "-n", str(GATE)]).returncode, 0)
        text = GATE.read_text()
        for bad in ("set -e", "set -u", "pipefail"):
            self.assertNotIn(bad, text)
        self.assertNotRegex(text, r"(?m)^\s*exit\b")
        self.assertTrue(GATE.stat().st_mode & 0o111)

    def test_selections_match_the_accepted_bsl4_gate_and_cover_every_registered_suite(self):
        for name in ("PRODUCTION", "PROMOTED"):
            # NC.2 added suite 026 after the accepted BSL.4 gate; nothing else differs
            added = ["native-coroutines"] if name == "PROMOTED" else []
            self.assertEqual(words(GATE, name), words(BSL4, name) + added)
        listed = subprocess.run(["python3", "-B", str(ROOT / "tools/tests/run-project-regressions"), "--list"],
                                capture_output=True, text=True, cwd=ROOT).stdout
        suites = {line.split("\t")[0] for line in listed.splitlines() if "\t" in line}
        chosen = words(GATE, "PRODUCTION") + words(GATE, "PROMOTED")
        self.assertEqual(suites - set(chosen), {"mr10-coroutines", "mr10-probes"})
        self.assertEqual(set(chosen) - suites, set())

    def test_rebuild_needs_its_own_y_and_runs_nothing_before_it(self):
        text = GATE.read_text()
        self.assertLess(text.index("ask \"Run the clean rebuild now?\""), text.index("rebuild-from-source --unattended"))
        self.assertIn("--allow-device", text)


if __name__ == "__main__":
    unittest.main()
