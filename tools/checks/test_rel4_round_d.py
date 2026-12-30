"""Host-only tests for REL.4 round D (teardown): the listing, the refusals, and a stubbed end-to-end rehearsal with a
fake docker in a temporary tree. Nothing touches Docker or the real workarea."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/checks/run-rel4-round-d"
sys.path.insert(0, str(ROOT / "tools/distribution"))


def load():
    loader = SourceFileLoader("rel4d", str(SCRIPT))
    mod = module_from_spec(spec_from_loader("rel4d", loader))
    loader.exec_module(mod)
    return mod


M = load()


def sha(b):
    return hashlib.sha256(b).hexdigest()


class Fake:
    """A tiny docker: records calls, knows two containers."""

    def __init__(self, label="bcplrecipient"):
        self.calls, self.gone, self.label = [], False, label
        self.work_id = "WORKID true 2026-12-29T00:00:00Z"

    def run(self, cmd, **kw):
        self.calls.append(cmd)
        out = ""
        if cmd[:2] == ["docker", "inspect"]:
            name, fmt = cmd[-1], cmd[3]
            if name == "mvs38j":
                out = self.work_id
            elif name == "mvs-recipient" and not self.gone:
                out = self.label if "compose.project" in fmt else "RECIPIENTID123456"
            else:
                return subprocess.CompletedProcess(cmd, 1, "", "no such object")
        elif cmd[:2] == ["docker", "compose"] or cmd[:3] == ["docker", "rm", "-f"]:
            self.gone = True
        return subprocess.CompletedProcess(cmd, 0, out, "")


def tree(with_evidence=True):
    tmp = Path(tempfile.mkdtemp())
    root = tmp / "repo"
    work = root / "workarea/rel4"
    for d in ("state/tape", "state/prt", "state/log", "zip"):
        (work / d).mkdir(parents=True)
    (work / "state/prt/prt00e.txt").write_text("printer text\n" * 50)
    real = work / "state/log/hercules-real.log"
    real.write_text("console log\n" * 20)
    (work / "state/log/3033.log").symlink_to(real.name)
    (work / "zip/README.md").write_text("guide")
    (work / "compose.rel4.yaml").write_text("name: bcplrecipient\n")
    if with_evidence:
        for d in ("round-a", "round-b", "round-c"):
            (work / d).mkdir()
            (work / d / "result.json").write_text("{}")
    tape = root / "mvs-state/tape/bcpl-0.2.0-rc1-BC0007.aws"
    tape.parent.mkdir(parents=True)
    tape.write_bytes(b"tape")
    zip_ = root / "evidence/z.zip"
    zip_.parent.mkdir()
    zip_.write_bytes(b"zip")
    return root, work, tape, zip_


def run_main(root, work, tape, zip_, fake, answer="Y", argv=("--run",)):
    out = []
    patches = [patch.object(M, "ROOT", root), patch.object(M.A, "WORK", work), patch.object(M.A, "run", fake.run),
               patch.object(M.A, "git_gate", lambda: None), patch.object(M.A, "port_free", lambda p: True),
               patch.object(M, "registry_files", lambda: [(tape, sha(b"tape")), (zip_, sha(b"zip"))]),
               patch("builtins.input", lambda prompt="": answer), patch("builtins.print", lambda *a, **k: out.append(" ".join(map(str, a)))),
               patch.object(sys, "argv", ["x", *argv])]
    for p in patches:
        p.start()
    try:
        rc = M.main()
    except SystemExit as exc:
        rc = str(exc)
    finally:
        for p in patches:
            p.stop()
    return rc, "\n".join(out)


class Round(unittest.TestCase):
    def test_listing_names_exactly_what_goes_and_what_stays(self):
        root, work, *_ = tree()
        with patch.object(M, "ROOT", root):
            remove, keep, missing = M.plan(work)
            text = M.describe(work, remove, keep)
        self.assertEqual(["compose.rel4.yaml", "state", "zip"], [n for n, _ in remove])
        self.assertEqual(["round-a", "round-b", "round-c"], keep)
        self.assertEqual([], missing)
        self.assertIn("mvs38j", text)
        self.assertNotIn("round-a/", "\n".join(l for l in text.splitlines() if "Will remove" in l))

    def test_check_mode_touches_nothing_and_needs_no_docker(self):
        root, work, tape, zip_ = tree()
        fake = Fake()
        rc, out = run_main(root, work, tape, zip_, fake, argv=("--check",))
        self.assertEqual(0, rc)
        self.assertEqual([], fake.calls)
        self.assertTrue((work / "state").is_dir())

    def test_full_teardown_removes_only_the_listed_and_keeps_the_evidence(self):
        root, work, tape, zip_ = tree()
        fake = Fake()
        rc, out = run_main(root, work, tape, zip_, fake)
        self.assertEqual(0, rc, out)
        self.assertFalse((work / "state").exists() or (work / "zip").exists() or (work / "compose.rel4.yaml").exists())
        for d in ("round-a", "round-b", "round-c"):
            self.assertTrue((work / d / "result.json").is_file())
        self.assertEqual(b"tape", tape.read_bytes())
        self.assertEqual(b"zip", zip_.read_bytes())
        saved = next((work / "final-state").iterdir())
        self.assertEqual("printer text\n" * 50, gzip.decompress((saved / "prt00e.txt.gz").read_bytes()).decode())
        self.assertEqual("console log\n" * 20, gzip.decompress((saved / "3033.log.gz").read_bytes()).decode())
        down = [c for c in fake.calls if c[:2] == ["docker", "compose"]]
        self.assertEqual(1, len(down))
        self.assertEqual(["-p", "bcplrecipient"], down[0][2:4])
        self.assertTrue(all("mvs38j" not in " ".join(c) for c in fake.calls if c[:2] != ["docker", "inspect"]))
        result = json.loads(next((work / "round-d").iterdir()).joinpath("result.json").read_text())
        self.assertEqual([], result["problems"])

    def test_declining_removes_nothing(self):
        root, work, tape, zip_ = tree()
        fake = Fake()
        rc, out = run_main(root, work, tape, zip_, fake, answer="y")
        self.assertEqual(1, rc)
        self.assertTrue((work / "state").is_dir())
        self.assertFalse(any(c[:2] == ["docker", "compose"] for c in fake.calls))

    def test_refuses_when_evidence_is_missing(self):
        root, work, tape, zip_ = tree(with_evidence=False)
        rc, _ = run_main(root, work, tape, zip_, Fake())
        self.assertIn("evidence folders missing", str(rc))
        self.assertTrue((work / "state").is_dir())

    def test_refuses_a_container_of_another_project(self):
        root, work, tape, zip_ = tree()
        fake = Fake(label="mvs38j-project")
        rc, _ = run_main(root, work, tape, zip_, fake)
        self.assertIn("belongs to Compose project", str(rc))
        self.assertTrue((work / "state").is_dir())
        self.assertFalse(any(c[:2] == ["docker", "compose"] for c in fake.calls))

    def test_refuses_when_the_tape_or_zip_digest_differs(self):
        root, work, tape, zip_ = tree()
        tape.write_bytes(b"changed")
        rc, _ = run_main(root, work, tape, zip_, Fake())
        self.assertIn("registry digest", str(rc))
        self.assertTrue((work / "state").is_dir())

    def test_a_symlinked_state_folder_is_refused_not_followed(self):
        root, work, tape, zip_ = tree()
        import shutil
        shutil.rmtree(work / "zip")
        (work / "zip").symlink_to(root / "evidence")
        rc, _ = run_main(root, work, tape, zip_, Fake())
        self.assertIn("symlink", str(rc))
        self.assertTrue(zip_.is_file())

    def test_reports_a_working_container_that_changed(self):
        root, work, tape, zip_ = tree()
        fake = Fake()
        orig = fake.run

        def run(cmd, **kw):
            r = orig(cmd, **kw)
            if cmd[:2] == ["docker", "compose"]:
                fake.work_id = "OTHER true 2026-12-30T00:00:00Z"
            return r
        fake.run = run
        rc, out = run_main(root, work, tape, zip_, fake)
        self.assertEqual(2, rc)
        self.assertIn("differs from before", out)


if __name__ == "__main__":
    unittest.main()
