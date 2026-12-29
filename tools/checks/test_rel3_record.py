"""Offline rehearsal of tools/checks/run-rel3-record: a throwaway checkout with a bare origin, real argument
parsing and a stub create-release. No MVS, no network, no real repository changes."""

import io
import json
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
import os
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
R = runpy.run_path(str(ROOT / "tools/checks/run-rel3-record"))
CAND = "BCPL-0.2.0-rc1"
STUB = '''
import os, sys, pathlib
root = pathlib.Path.cwd(); reg = root / "packaging/distribution/registry/releases.yaml"
if os.environ.get("STUB_ANSWER", "y") == "y":      # stands for create-release's own y/N prompt
    reg.write_text(reg.read_text().replace("lifecycle:\\n", "lifecycle:\\n  BCPL-0.2.0-rc1:\\n    technical_state: verified\\n"))
'''


def git(cwd, *args):
    return subprocess.run(("git",) + args, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


class Record(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.origin = base / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.origin)], check=True)
        self.root = base / "work"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(self.root)], check=True, capture_output=True)
        git(self.root, "config", "user.email", "t@example.invalid"); git(self.root, "config", "user.name", "T")
        reg = self.root / "packaging/distribution/registry/releases.yaml"
        reg.parent.mkdir(parents=True); reg.write_text("candidates: []\nlifecycle:\n")
        (self.root / ".gitignore").write_text("workarea/\n")
        git(self.root, "add", "-A"); git(self.root, "commit", "-q", "-m", "base"); git(self.root, "push", "-q", "origin", "main")
        self.folder = self.root / "workarea/create-release/run1"
        self.folder.mkdir(parents=True)
        self.result({"candidate": CAND, "volser": "BC0007", "status": "PRIVATE_CANDIDATE_VERIFIED_QUALIFIED", "publication_authorized": False})
        (self.folder / "SHA256SUMS").write_text("x\n")
        self.stub = base / "stub"; self.stub.write_text(STUB)

    def result(self, data):
        (self.folder / "result.json").write_text(json.dumps(data))

    def go(self, *extra, answers=(), stub_answer="y"):
        argv = ["--root", str(self.root), "--create-release", str(self.stub), "--evidence", str(self.folder)] + list(extra)
        out, err = io.StringIO(), io.StringIO()
        env = {"STUB_ANSWER": "n"} if stub_answer == "n" else {}
        with redirect_stdout(out), redirect_stderr(err), patch("builtins.input", side_effect=list(answers)), patch.dict(os.environ, env):
            rc = R["main"](argv)
        return rc, out.getvalue(), err.getvalue()

    def test_check_writes_nothing(self):
        rc, out, _ = self.go("--check")
        self.assertEqual((rc, "BC0007" in out), (0, True))
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_record_commits_only_the_registry_and_pushes(self):
        rc, out, err = self.go("--run", answers=["Y"])
        self.assertEqual(rc, 0, err)
        self.assertIn("PUSHED", out)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), git(self.origin, "rev-parse", "main"))
        self.assertEqual(git(self.root, "show", "--name-only", "--format=", "HEAD").split(), ["packaging/distribution/registry/releases.yaml"])
        self.assertIn("Agent: Claude Code", git(self.root, "log", "-1", "--format=%B"))

    def test_declines_leave_things_as_they_were(self):
        head = git(self.root, "rev-parse", "HEAD")
        rc, out, _ = self.go("--run", answers=[], stub_answer="n")
        self.assertEqual((rc, "DECLINED" in out, git(self.root, "status", "--porcelain")), (0, True, ""))
        rc, out, _ = self.go("--run", answers=["y"])          # lower-case y does not commit
        self.assertEqual(rc, 0)
        self.assertIn("NOT committed", out)
        self.assertEqual(git(self.origin, "rev-parse", "main"), head)

    def refused(self, fragment, *extra, answers=("Y",)):
        rc, _, err = self.go("--run", *extra, answers=answers)
        self.assertEqual(rc, 2)
        self.assertIn(fragment, err)

    def test_gates(self):
        self.result({"candidate": CAND, "volser": "BC0007", "status": "CONTINUATION_NOT_A_CANDIDATE_RUN", "publication_authorized": False})
        self.refused("not a qualified, unpublished result")
        self.result({"candidate": "BCPL-0.2.0-tooltest1", "volser": "BC0006", "status": "PRIVATE_CANDIDATE_VERIFIED_QUALIFIED", "publication_authorized": False})
        self.refused("not a qualified, unpublished result")

    def test_already_recorded(self):
        reg = self.root / "packaging/distribution/registry/releases.yaml"
        reg.write_text("candidates: []\nlifecycle:\n  BCPL-0.2.0-rc1:\n    technical_state: verified\n")
        git(self.root, "commit", "-qam", "rec"); git(self.root, "push", "-q", "origin", "main")
        self.refused("already has a lifecycle record")

    def test_modified_tracked_file_and_wrong_branch(self):
        (self.root / "packaging/distribution/registry/releases.yaml").write_text("changed\n")
        self.refused("tracked files are modified")
        git(self.root, "checkout", "-q", "--", "packaging")
        git(self.root, "switch", "-q", "-c", "other")
        self.refused("main branch")

    def test_unexpected_extra_change_is_refused(self):
        self.stub.write_text(STUB + '\n(root / "stray.txt").write_text("x")\nimport subprocess; subprocess.run(["git","add","stray.txt"])\n')
        self.refused("unexpected changes beside the registry")


if __name__ == "__main__":
    unittest.main()
