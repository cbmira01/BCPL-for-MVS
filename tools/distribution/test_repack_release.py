"""Host-only tests for repack-release, including a real commit and push in a throwaway git repository."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile
import unittest
from zipfile import ZipFile

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load():
    loader = SourceFileLoader("repack", str(HERE / "repack-release"))
    mod = module_from_spec(spec_from_loader("repack", loader))
    loader.exec_module(mod)
    return mod


M = load()
CID, VOL = "BCPL-0.2.0-rc1", "BC0007"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def old_entries():
    e = {"bcpl-0.2.0-rc1-BC0007.aws": b"tape image", "README.md": b"old guide\n", "BOOT.jcl": b"//BOOT\n", "BT2.jcl": b"//BT2\n",
         "VERIFICATION.json": json.dumps({"source_commit": "a" * 40}).encode(), "LICENSE.md": b"mit\n"}
    e["SHA256SUMS"] = "".join(f"{sha(b)}  {n}\n" for n, b in sorted(e.items())).encode()
    return e


def registry(archive_sha, aws_sha, published=False):
    return (f"schema_version: 1\nlifecycle:\n  BCPL-0.1.0-rc4:\n    technical_state: accepted-qualified\n    archive_sha256: {'c' * 64}\n\n"
            f"  {CID}:\n    technical_state: verified-qualified-pending-owner-review\n    volser: {VOL}\n    aws_sha256: {aws_sha}\n"
            f"    archive_sha256: {archive_sha}\n    private_evidence: workarea/create-release/EV1\n    publication_authorized: {str(published).lower()}\n\n"
            "# Private, non-publication tool verification volumes. Preserve permanently;\nintegration_tests:\n  X:\n    state: reserved\n")


def make_repo(published=False, tamper=False):
    tmp = Path(tempfile.mkdtemp())
    origin = tmp / "origin.git"
    sh(tmp, "git", "init", "-q", "--bare", "-b", "main", str(origin))
    root = tmp / "repo"
    sh(tmp, "git", "clone", "-q", str(origin), str(root))
    sh(root, "git", "config", "user.email", "t@example.com")
    sh(root, "git", "config", "user.name", "t")
    sh(root, "git", "checkout", "-q", "-b", "main")
    entries = old_entries()
    zpath = root / "workarea/create-release/EV1" / f"{CID}-{VOL}.zip"
    zpath.parent.mkdir(parents=True)
    with ZipFile(zpath, "w") as z:
        for n, b in sorted(entries.items()):
            z.writestr(n, b)
    (root / "packaging/distribution/registry").mkdir(parents=True)
    (root / "packaging/distribution/registry/releases.yaml").write_text(
        registry(sha(zpath.read_bytes()) if not tamper else "d" * 64, sha(entries["bcpl-0.2.0-rc1-BC0007.aws"]), published))
    g = root / "packaging/distribution/guide"
    g.mkdir(parents=True)
    shutil_copy = (ROOT / "packaging/distribution/guide/README-0.2.0-rc1.template.md").read_text()
    (g / "README-0.2.0-rc1.template.md").write_text(shutil_copy)
    (root / ".gitignore").write_text("workarea/\n")
    sh(root, "git", "add", "-A")
    sh(root, "git", "commit", "-q", "-m", "init")
    sh(root, "git", "push", "-q", "-u", "origin", "main")
    return root, origin, zpath, entries


def answers(*a):
    it = iter(a)
    return lambda prompt="": next(it)


class Pure(unittest.TestCase):
    def test_guide_renders_and_refuses_gaps(self):
        text = M.render_guide(ROOT, CID, VOL, "x.aws", "b" * 64, "c" * 40)
        self.assertNotIn("{{", text)
        self.assertIn("b" * 64, text)
        self.assertTrue(text.isascii())
        with self.assertRaises(M.Refused):
            M.render_guide(ROOT, CID, VOL, "x.aws", "", "c" * 40)

    def test_only_readme_and_sums_change(self):
        old = old_entries()
        new = M.build_entries(old, "new guide\n")
        self.assertEqual(["README.md", "SHA256SUMS"], sorted(n for n in old if old[n] != new[n]))
        tmp = Path(tempfile.mkdtemp()) / "n.zip"
        M.write_archive(tmp, new)
        self.assertEqual(["README.md", "SHA256SUMS"], M.verify_new(old, tmp, "new guide\n"))

    def test_a_damaged_checksum_list_is_refused(self):
        e = old_entries()
        e["BOOT.jcl"] = b"changed"
        tmp = Path(tempfile.mkdtemp()) / "bad.zip"
        with ZipFile(tmp, "w") as z:
            for n, b in e.items():
                z.writestr(n, b)
        with self.assertRaises(M.Refused):
            M.read_archive(tmp)

    def test_registry_edit_touches_only_the_candidate_archive_fields(self):
        text = registry("a" * 64, "b" * 64)
        update = M.registry_update(text, CID, "a" * 64, "e" * 64, "workarea/x/new.zip")
        row = yaml.safe_load(update)["lifecycle"][CID]
        self.assertEqual(("e" * 64, ["a" * 64], "workarea/x/new.zip", 2), (row["archive_sha256"], row["superseded_archive_sha256"], row["archive_path"], row["guide_revision"]))
        self.assertEqual(yaml.safe_load(text)["lifecycle"]["BCPL-0.1.0-rc4"], yaml.safe_load(update)["lifecycle"]["BCPL-0.1.0-rc4"])
        self.assertIn("integration_tests", yaml.safe_load(update))
        with self.assertRaises(M.Refused):
            M.registry_update(text, CID, "z" * 64, "e" * 64, "p")

    def test_registry_edit_on_an_already_repacked_block(self):
        text = M.registry_update(registry("a" * 64, "b" * 64), CID, "a" * 64, "e" * 64, "workarea/x/r1.zip")
        update = M.registry_update(text, CID, "e" * 64, "f" * 64, "workarea/x/r2.zip")
        row = yaml.safe_load(update)["lifecycle"][CID]
        self.assertEqual(("f" * 64, ["a" * 64, "e" * 64], "workarea/x/r2.zip", 3),
                         (row["archive_sha256"], row["superseded_archive_sha256"], row["archive_path"], row["guide_revision"]))
        self.assertEqual(1, update.count("archive_path:"))
        self.assertEqual(1, update.count("guide_revision:"))

    def test_a_second_repack_edit_on_the_real_registry_text(self):
        text = (ROOT / M.REGISTRY).read_text()
        row = yaml.safe_load(text)["lifecycle"][CID]
        if "archive_path" not in row:
            self.skipTest("the registry on this checkout has no first repack yet")
        update = M.registry_update(text, CID, row["archive_sha256"], "ab" * 32, "workarea/x/repack-2/z.zip")
        new = yaml.safe_load(update)["lifecycle"][CID]
        self.assertEqual(row["superseded_archive_sha256"] + [row["archive_sha256"]], new["superseded_archive_sha256"])
        self.assertEqual(row["guide_revision"] + 1, new["guide_revision"])

    def test_the_real_registry_and_guide_render_offline(self):
        row = yaml.safe_load((ROOT / M.REGISTRY).read_text())["lifecycle"][CID]
        if row.get("publication_authorized") is not False:
            self.skipTest("0.2.0-rc1 is published; repack-release now refuses it by design")
        self.assertEqual(0, M.check(ROOT, CID))


class EndToEnd(unittest.TestCase):
    def test_repack_commit_and_push(self):
        root, origin, zpath, entries = make_repo()
        old_bytes = zpath.read_bytes()
        rc = M.run(root, CID, answers("Y", "Y"))
        self.assertEqual(0, rc)
        new = root / "workarea/create-release/EV1/repack-1" / zpath.name
        self.assertTrue(new.is_file())
        self.assertEqual(old_bytes, zpath.read_bytes())
        got = M.read_archive(new)
        self.assertEqual(entries["bcpl-0.2.0-rc1-BC0007.aws"], got["bcpl-0.2.0-rc1-BC0007.aws"])
        self.assertIn(b"Candidate BCPL-0.2.0-rc1 / BC0007", got["README.md"])
        self.assertIn(b"a" * 40, got["README.md"])
        row = yaml.safe_load((root / M.REGISTRY).read_text())["lifecycle"][CID]
        self.assertEqual(sha(new.read_bytes()), row["archive_sha256"])
        self.assertEqual([sha(old_bytes)], row["superseded_archive_sha256"])
        self.assertEqual(sh(root, "git", "rev-parse", "HEAD"), sh(root, "git", "ls-remote", "origin", "refs/heads/main").split()[0])
        self.assertIn("guide revision 2", sh(root, "git", "log", "-1", "--format=%B"))
        self.assertIn(b"guide revision 2.", got["README.md"])
        # a second repack while unpublished: starts from repack-1, keeps both earlier archives, revision 3
        first_bytes = new.read_bytes()
        self.assertEqual(0, M.run(root, CID, answers("Y", "Y")))
        new2 = root / "workarea/create-release/EV1/repack-2" / zpath.name
        self.assertTrue(new2.is_file())
        self.assertEqual(old_bytes, zpath.read_bytes())
        self.assertEqual(first_bytes, new.read_bytes())
        self.assertIn(b"guide revision 3.", M.read_archive(new2)["README.md"])
        row = yaml.safe_load((root / M.REGISTRY).read_text())["lifecycle"][CID]
        self.assertEqual((sha(new2.read_bytes()), [sha(old_bytes), sha(first_bytes)], 3, str(new2.relative_to(root))),
                         (row["archive_sha256"], row["superseded_archive_sha256"], row["guide_revision"], row["archive_path"]))
        self.assertIn("guide revision 3", sh(root, "git", "log", "-1", "--format=%B"))
        self.assertEqual(sh(root, "git", "rev-parse", "HEAD"), sh(root, "git", "ls-remote", "origin", "refs/heads/main").split()[0])

    def test_declining_the_first_prompt_writes_nothing(self):
        root, origin, zpath, _ = make_repo()
        self.assertEqual(1, M.run(root, CID, answers("y")))
        self.assertFalse((root / "workarea/create-release/EV1/repack-1").exists())

    def test_declining_the_commit_keeps_the_zip_and_leaves_the_registry(self):
        root, origin, zpath, _ = make_repo()
        before = (root / M.REGISTRY).read_text()
        self.assertEqual(0, M.run(root, CID, answers("Y", "n")))
        self.assertEqual(before, (root / M.REGISTRY).read_text())
        self.assertTrue((root / "workarea/create-release/EV1/repack-1" / zpath.name).is_file())

    def test_refusals_leave_everything_alone(self):
        root, *_ = make_repo(published=True)
        with self.assertRaises(M.Refused):
            M.run(root, CID, answers("Y", "Y"))
        root, *_ = make_repo(tamper=True)
        with self.assertRaises(M.Refused):
            M.run(root, CID, answers("Y", "Y"))
        self.assertFalse((root / "workarea/create-release/EV1/repack-1").exists())
        root, *_ = make_repo()
        (root / "stray").write_text("x")
        sh(root, "git", "add", "stray")
        with self.assertRaises(M.Refused):
            M.run(root, CID, answers("Y", "Y"))


if __name__ == "__main__":
    unittest.main()
