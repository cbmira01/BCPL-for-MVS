"""Offline rehearsal of tools/checks/run-rel3-freeze: a throwaway git checkout with a bare origin, real argument
parsing and a stub create-release. No MVS, no network, no real repository changes."""

import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
F = runpy.run_path(str(ROOT / "tools/checks/run-rel3-freeze"))
VERSION = "0.2.0-tooltest1"

STUB = '''
import sys, pathlib, re
a = sys.argv[1:]; root = pathlib.Path.cwd()
reg = root / "packaging/distribution/registry/releases.yaml"
if "--prepare" in a:
    d = root / ("workarea/create-release/BCPL-%s-BC0006-reservation" % a[a.index("--version") + 1])
    d.mkdir(parents=True)
    (d / "BCPL-0.2.0-tooltest1.yaml").write_text("datasets:\\n- sequence: 1\\n- sequence: 2\\n")
    (d / "releases.yaml").write_text(reg.read_text() + "  BCPL-0.2.0-tooltest1:\\n    state: reserved\\n")
    print("Reservation draft: " + str(d.relative_to(root)))
elif "--reserve" in a:
    d = pathlib.Path(a[a.index("--reserve") + 1])
    (root / "packaging/distribution/manifest/releases/BCPL-0.2.0-tooltest1.yaml").write_text((d / "BCPL-0.2.0-tooltest1.yaml").read_text())
    reg.write_text((d / "releases.yaml").read_text())
else:
    print("NEXT PROPOSED: BCPL-%s / BC0006 (NOT RESERVED)" % a[a.index("--version") + 1])
'''


def git(cwd, *args):
    return subprocess.run(("git",) + args, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


class Freeze(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.origin = base / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.origin)], check=True)
        self.root = base / "work"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(self.root)], check=True, capture_output=True)
        git(self.root, "config", "user.email", "t@example.invalid"); git(self.root, "config", "user.name", "T")
        for rel, text in (("tools/distribution/test_create_release.py", "def test_prepare_and_reserve_0_2_0_layout(): pass\n"),
                          ("packaging/distribution/registry/releases.yaml", "integration_tests:\n"),
                          ("packaging/distribution/manifest/releases/.keep", ""),
                          ("bcpl-standard-library/modules.yaml", "modules: []\n")):
            f = self.root / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
        git(self.root, "add", "-A"); git(self.root, "commit", "-q", "-m", "base"); git(self.root, "push", "-q", "origin", "main")
        self.source = git(self.root, "rev-parse", "HEAD")
        (self.root / ".gitignore").write_text("workarea/\n"); git(self.root, "add", "-A"); git(self.root, "commit", "-q", "-m", "ignore")
        git(self.root, "push", "-q", "origin", "main")
        prep = self.root / "workarea/rel3-prepared"; prep.mkdir(parents=True)
        self.inputs = prep / "20261229T005650Z.inputs.json"
        self.inputs.write_text(json.dumps({"source_commit": self.source}))
        self.stub = base / "stub-create-release"; self.stub.write_text(STUB)

    def go(self, *extra, answers=()):
        argv = ["--root", str(self.root), "--create-release", str(self.stub)] + list(extra)
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), patch("builtins.input", side_effect=list(answers)):
            rc = F["main"](argv)
        return rc, out.getvalue(), err.getvalue()

    def test_check_writes_nothing(self):
        rc, out, _ = self.go("--check")
        self.assertEqual((rc, "BCPL-0.2.0-tooltest1 / BC0006" in out), (0, True))
        self.assertEqual(git(self.root, "status", "--porcelain", "--untracked-files=all"), "")

    def test_full_run_commits_and_pushes(self):
        rc, out, err = self.go("--run", answers=["Y", "Y"])
        self.assertEqual(rc, 0, err)
        self.assertIn("PUSHED", out)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), git(self.origin, "rev-parse", "main"))
        self.assertEqual(sorted(git(self.root, "show", "--name-only", "--format=", "HEAD").split()),
                         ["packaging/distribution/manifest/releases/BCPL-0.2.0-tooltest1.yaml",
                          "packaging/distribution/registry/releases.yaml"])
        self.assertIn("Agent: Claude Code", git(self.root, "log", "-1", "--format=%B"))

    def test_first_decline_applies_nothing(self):
        rc, out, _ = self.go("--run", answers=["n"])
        self.assertEqual((rc, "DECLINED" in out), (0, True))
        self.assertEqual(git(self.root, "status", "--porcelain", "--untracked-files=no"), "")
        self.assertFalse((self.root / "packaging/distribution/manifest/releases/BCPL-0.2.0-tooltest1.yaml").exists())

    def test_lower_case_y_is_reprompted_not_declined(self):
        rc, out, err = self.go("--run", answers=["y", "Y", "y", "Y"])
        self.assertEqual(rc, 0, err)
        self.assertEqual(out.count("Lower-case y is not accepted"), 2)
        self.assertIn("PUSHED", out)

    def test_second_decline_leaves_uncommitted_files(self):
        head = git(self.root, "rev-parse", "HEAD")
        rc, out, _ = self.go("--run", answers=["Y", "n"])
        self.assertEqual(rc, 0)
        self.assertIn("NOT committed", out)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)
        self.assertEqual(git(self.origin, "rev-parse", "main"), head)

    def refused(self, fragment, *extra):
        rc, _, err = self.go("--run", *extra, answers=["Y", "Y"])
        self.assertEqual(rc, 2)
        self.assertIn(fragment, err)

    def test_gates(self):
        self.refused("not an integration identity", "--version", "0.2.0-rc1")
        (self.root / "tools/distribution/test_create_release.py").write_text("x\n"); git(self.root, "commit", "-qam", "x"); git(self.root, "push", "-q", "origin", "main")
        self.refused("PR 205")

    def test_modified_tracked_file(self):
        (self.root / "bcpl-standard-library/modules.yaml").write_text("changed\n")
        self.refused("tracked files are modified")

    def test_behind_origin(self):
        other = Path(self.tmp.name) / "other"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(other)], check=True, capture_output=True)
        git(other, "config", "user.email", "t@example.invalid"); git(other, "config", "user.name", "T")
        (other / "n.txt").write_text("n\n"); git(other, "add", "-A"); git(other, "commit", "-qm", "n"); git(other, "push", "-q", "origin", "main")
        self.refused("differs from origin/main")

    def test_wrong_branch(self):
        git(self.root, "switch", "-q", "-c", "other")
        self.refused("main branch")

    def test_payload_drift_refused(self):
        (self.root / "bcpl-standard-library/modules.yaml").write_text("changed\n")
        git(self.root, "commit", "-qam", "drift"); git(self.root, "push", "-q", "origin", "main")
        self.refused("payload sources changed")

    def test_missing_inputs(self):
        self.inputs.unlink()
        self.refused("no round 1 inputs")


if __name__ == "__main__":
    unittest.main()
