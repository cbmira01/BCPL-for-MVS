"""Offline checks of the NCC.5 closing-gate bench script. Nothing is run on MVS."""
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]
GATE = ROOT / "tools/checks/run-ncc5-closing-gate"


def words(name):
    return re.search(rf'(?m)^{name}="([^"]+)"', GATE.read_text()).group(1).split()


class ClosingGate(unittest.TestCase):
    def test_syntax_no_fail_fast_no_top_level_exit(self):
        self.assertEqual(subprocess.run(["bash", "-n", str(GATE)]).returncode, 0)
        text = GATE.read_text()
        for bad in ("set -e", "set -u", "pipefail"):
            self.assertNotIn(bad, text)
        self.assertNotRegex(text, r"(?m)^\s*exit\b")
        self.assertTrue(GATE.stat().st_mode & 0o111)

    def test_selections_cover_every_suite_except_the_two_historical_diagnostics(self):
        listed = subprocess.run(["python3", "-B", str(ROOT / "tools/tests/run-project-regressions"), "--list"],
                                capture_output=True, text=True, cwd=ROOT).stdout
        suites = {line.split("\t")[0] for line in listed.splitlines() if "\t" in line}
        chosen = words("PRODUCTION") + words("PROMOTED")
        self.assertEqual(len(chosen), len(set(chosen)))
        # The four BSL suites (022-025) postdate the closed NCC.5 gate and are covered
        # by run-bsl4-closing-gate; this test checks only what NCC.5 covered.
        later = {s for s in suites if s.startswith("bsl-") or s == "native-coroutines"}
        self.assertEqual(suites - set(chosen) - later, {"mr10-coroutines", "mr10-probes"})
        self.assertEqual(set(chosen) - suites, set())

    def test_ncc_only_selection_is_the_tail_of_the_promoted_list(self):
        tail = words("NCC_ONLY")
        self.assertEqual(words("PROMOTED")[-len(tail):], tail)
        self.assertEqual(tail[0], "native-compiler-equivalence")
        self.assertIn("--ncc-only", GATE.read_text())

    def test_build_only_selection_and_honest_summary(self):
        self.assertEqual(words("BUILD_ONLY"), ["native-build-cycle"])
        self.assertEqual(words("PROMOTED")[-1], "native-build-cycle")
        text = GATE.read_text()
        self.assertIn("--build-only", text)
        # a stage the option skipped is reported as skipped, never as a passing 0
        self.assertIn('rb="skipped ($why)"', text)
        self.assertIn('r2="skipped ($why)"', text)
        self.assertNotIn('rb=0; echo "Stages 1 and 2 skipped', text)

    def test_destructive_stages_are_gated_by_separate_upper_case_y(self):
        text = GATE.read_text()
        self.assertIn('ask "Run the clean rebuild now?"', text)
        self.assertIn("rebuild-from-source --unattended --batch-populate", text)
        self.assertIn('ask "Run the full regression now, WITH the device cases (--allow-device)?"', text)
        self.assertNotIn("WITHOUT the device cases?", text)
        self.assertIn("cannot pass the gate", text)
        self.assertLess(text.index("Run the clean rebuild now?"), text.index("rebuild-from-source --unattended"))
        self.assertLess(text.index("rebuild-from-source --unattended"), text.index("Run the full regression now"))
        self.assertIn('[ "$answer" = "Y" ]', text)
        self.assertIn("--allow-device", text)


if __name__ == "__main__":
    unittest.main()
