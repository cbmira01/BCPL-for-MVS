"""Offline rehearsal of tools/checks/run-cleanup-k2-regression.

The real script runs in a throwaway clone with the real coordinator argument
parser and dispatch validation (run-project-regressions, with only the final
job submission replaced), and fake idle, registry and dspal probes. Nothing
touches MVS, the repository checkout or workarea/.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/checks/run-cleanup-k2-regression"
REAL_RPR = ROOT / "tools/tests/run-project-regressions"

WRAPPER = '''#!/usr/bin/env python3
import importlib.machinery, importlib.util, os, sys
loader = importlib.machinery.SourceFileLoader("rpr_real", os.environ["K2_REAL_RPR"])
spec = importlib.util.spec_from_loader("rpr_real", loader)
mod = importlib.util.module_from_spec(spec)
sys.modules["rpr_real"] = mod
loader.exec_module(mod)

def fake_execute(args, cases, reg, campaigns):
    groups = mod.batches(reg, campaigns)
    selected, commands = mod.dispatch_commands(reg, args, groups, cases)
    for name, cmd in commands.items():
        print("FAKE-SUBMIT", name, " ".join(map(str, cmd[1:])))
    fail = os.environ.get("K2_FAIL", "").split(",")
    return 1 if any(n in fail for n in commands) else 0

mod.execute = fake_execute
# the real adapter inventory takes about 8 s per call; cache it so a rehearsal of 23 suites stays quick
import pickle
real_inventory = mod.inventory
def cached_inventory(reg=None):
    cache = os.environ["K2_INV_CACHE"]
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    value = real_inventory(reg)
    pickle.dump(value, open(cache, "wb"))
    return value
mod.inventory = cached_inventory
sys.exit(mod.main())
'''

IDLE = '''#!/usr/bin/env bash
case "$K2_IDLE_MODE" in
  clear) echo "JES2 \\$DA sample 1/2: CLEAR - fresh"; echo "JES2 \\$DA sample 2/2: CLEAR - fresh"
         echo "Two fresh idle responses observed"; exit 0;;
  busy)  echo "JES2 \\$DA sample 1/2: UNKNOWN - extra"; echo "  unrecognized console line: 16:00:00 IEF403I X"
         echo "BLOCKED: active/unknown JES2 state; no reconstruction actions performed." >&2; exit 2;;
  *)     echo "usage: jes-idle [-h] (--live | --parse-file PARSE_FILE)" >&2; exit 2;;
esac
'''


def run(cmd, cwd, **kw):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, **kw)


class Rehearsal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.shared.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        tmp = Path(self.tmp.name)
        origin = tmp / "origin.git"
        self.root = tmp / "clone"
        run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], tmp)
        run(["git", "clone", "-q", str(origin), str(self.root)], tmp)
        git = lambda *a: run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *a], self.root)
        for rel, body in {
            "tools/tests/check-registry": "#!/bin/sh\nexit 0\n",
            "tools/tests/run-project-regressions": WRAPPER,
            "tools/datasets/dspal": "#!/bin/sh\nexit 0\n",
            "tools/reconstruction/jes-idle": IDLE,
            "tools/checks/test_k2_log_cursor.py":
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n",
        }.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body)
            p.chmod(0o755)
        shutil.copy(SCRIPT, self.root / "tools/checks/run-cleanup-k2-regression")
        git("add", "-A")
        git("commit", "-q", "-m", "fake tree")
        git("push", "-q", "origin", "HEAD:main")
        git("branch", "-q", "--set-upstream-to=origin/main")

    def tearDown(self):
        self.tmp.cleanup()

    def go(self, answers, idle="clear", fail="", fetch_head=True, wait="0", short=True):
        if fetch_head:
            (self.root / "FETCH_HEAD").write_text("")
        env = dict(os.environ, K2_REAL_RPR=str(REAL_RPR), K2_IDLE_MODE=idle, K2_FAIL=fail,
                   K2_IDLE_WAIT=wait, K2_IDLE_TRIES="2",
                   K2_INV_CACHE=str(Path(self.shared.name) / "inventory.pickle"))
        if short:
            # three real suites per group keep the rehearsal fast; one test runs all 23
            env.update(K2_PRODUCTION="mr10 bootstrap bcplqsam", K2_PROMOTED="icint20g native-float bsl-integration")
        cp = subprocess.run(["bash", "tools/checks/run-cleanup-k2-regression", str(self.root)],
                            cwd=self.root, input=answers, capture_output=True, text=True, env=env, timeout=900)
        return cp.returncode, cp.stdout + cp.stderr

    def test_all_pass_removes_fetch_head_and_runs_every_suite(self):
        rc, out = self.go("Y\nY\n", short=False)
        self.assertEqual(rc, 0, out)
        self.assertFalse((self.root / "FETCH_HEAD").exists())
        self.assertEqual(out.count("FAKE-SUBMIT"), 23, out)
        self.assertIn("suites passed=23 failed=0", out)
        self.assertIn("FAKE-SUBMIT bcplqsam", out)
        qsam = [l for l in out.splitlines() if l.startswith("FAKE-SUBMIT bcplqsam")][0]
        self.assertIn("--allow-device", qsam)
        self.assertIn("--profile production", qsam)
        mr10 = [l for l in out.splitlines() if l.startswith("FAKE-SUBMIT mr10 ")][0]
        self.assertNotIn("--profile", mr10)
        self.assertNotIn("--allow-device", mr10)
        self.assertEqual(sum("--allow-device" in l for l in out.splitlines() if l.startswith("FAKE-SUBMIT")), 1)
        self.assertIn("net of start-up", out)
        self.assertIn("reference about 15m 00s", out)
        self.assertIn("reference about 36m 00s", out)

    def test_failed_suites_do_not_stop_the_run(self):
        rc, out = self.go("Y\nY\n", fail="bootstrap,native-float")
        self.assertEqual(out.count("FAKE-SUBMIT"), 6, out)
        self.assertIn("suites passed=4 failed=2 (failed: bootstrap native-float)", out)
        self.assertIn("bootstrap                      RC=1", out)

    def test_fetch_head_kept_when_declined(self):
        rc, out = self.go("n\nY\n")
        self.assertTrue((self.root / "FETCH_HEAD").exists())
        self.assertIn("left in place", out)
        self.assertIn("suites passed=6", out)

    def test_tracked_fetch_head_is_never_removed(self):
        (self.root / "FETCH_HEAD").write_text("tracked\n")
        run(["git", "add", "FETCH_HEAD"], self.root)
        run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "commit", "-q", "-m", "x"], self.root)
        run(["git", "push", "-q", "origin", "HEAD:main"], self.root)
        rc, out = self.go("Y\n", fetch_head=False)
        self.assertTrue((self.root / "FETCH_HEAD").exists())
        self.assertIn("tracked: left alone", out)

    def test_busy_jes_submits_nothing(self):
        rc, out = self.go("Y\nY\n", idle="busy")
        self.assertEqual(rc, 1, out)
        self.assertNotIn("FAKE-SUBMIT", out)
        self.assertIn("not clear (try 2 of 2)", out)
        self.assertIn("unrecognized console line: 16:00:00 IEF403I X", out)

    def test_idle_tool_error_stops_at_once(self):
        rc, out = self.go("Y\nY\n", idle="usage")
        self.assertEqual(rc, 1, out)
        self.assertNotIn("FAKE-SUBMIT", out)
        self.assertIn("tool error", out)
        self.assertNotIn("try 2 of 2", out)

    def test_declined_regression_runs_nothing(self):
        rc, out = self.go("Y\nn\n")
        self.assertEqual(rc, 1, out)
        self.assertNotIn("FAKE-SUBMIT", out)
        self.assertIn("Not run.", out)

    def test_wrong_branch_is_blocked(self):
        run(["git", "switch", "-q", "-c", "other"], self.root)
        rc, out = self.go("Y\nY\n", fetch_head=False)
        self.assertEqual(rc, 2, out)
        self.assertIn("BLOCKED: on branch 'other'", out)
        self.assertNotIn("FAKE-SUBMIT", out)

    def test_modified_tracked_file_is_blocked(self):
        (self.root / "tools/datasets/dspal").write_text("#!/bin/sh\nexit 1\n")
        rc, out = self.go("Y\nY\n", fetch_head=False)
        self.assertEqual(rc, 2, out)
        self.assertIn("BLOCKED: modified tracked files", out)

    def test_real_script_syntax(self):
        cp = subprocess.run(["bash", "-n", str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(cp.returncode, 0, cp.stderr)
        text = SCRIPT.read_text()
        for banned in ("set -e", "set -u", "pipefail"):
            self.assertNotIn(banned, text.replace("# No fail-fast", ""))
        self.assertNotRegex(text, r"(?m)^exit\b")


if __name__ == "__main__":
    unittest.main()
