"""Host-only tests for publish-release: gates, notes rendering, a real tag push in a throwaway repo, and verify with a stub GitHub."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import hashlib
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
loader = SourceFileLoader("pub", str(HERE / "publish-release"))
M = module_from_spec(spec_from_loader("pub", loader))
loader.exec_module(M)
CID = "BCPL-0.2.0-rc1"
sha = lambda b: hashlib.sha256(b).hexdigest()


def sh(root, *a):
    return subprocess.run(a, cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def make(rev=3, auth=True, published=False, tamper=False):
    t = Path(tempfile.mkdtemp())
    origin, root = t / "origin.git", t / "w"
    sh(t, "git", "init", "-q", "--bare", "-b", "main", str(origin))
    sh(t, "git", "clone", "-q", str(origin), str(root))
    for k, v in (("user.name", "t"), ("user.email", "t@example.invalid")):
        sh(root, "git", "config", k, v)
    z = root / "workarea/x/BCPL-0.2.0-rc1-BC0007.zip"
    z.parent.mkdir(parents=True)
    z.write_bytes(b"zip bytes")
    h = sha(b"zip bytes") if not tamper else "d" * 64
    (root / "packaging/distribution/registry").mkdir(parents=True)
    (root / M.REGISTRY).write_text(f"lifecycle:\n  {CID}:\n    volser: BC0007\n    archive_sha256: {h}\n    archive_path: workarea/x/BCPL-0.2.0-rc1-BC0007.zip\n"
                                   f"    guide_revision: {rev}\n    publication_authorized: {'true' if published else 'false'}\n")
    n = root / M.NOTES.format(version="0.2.0-rc1")
    n.parent.mkdir(parents=True)
    n.write_text("# T\n\n**DRAFT for owner review.**\n\n- Archive SHA-256: `<<from registry>>`\n")
    if auth:
        a = root / "packaging/milestones/release/rel5-publication-authorization-20261230.md"
        a.parent.mkdir(parents=True)
        a.write_text(f"yes {sha(b'zip bytes')}\n")
    (root / ".gitignore").write_text("workarea/\n")
    sh(root, "git", "add", "-A")
    sh(root, "git", "commit", "-q", "-m", "i")
    sh(root, "git", "push", "-q", "-u", "origin", "main")
    return root


def ans(*a):
    it = iter(a)
    return lambda p="": next(it)


class T(unittest.TestCase):
    def test_notes(self):
        r = make()
        txt = M.render_notes(r, "0.2.0-rc1", "ab" * 32)
        self.assertIn("ab" * 32, txt)
        self.assertNotIn("DRAFT", txt)

    def test_gate_refusals(self):
        for kw in ({"rev": 2}, {"published": True}, {"tamper": True}):
            r = make(**kw)
            with self.assertRaises(M.Refused):
                M.gate(r, M.load(r, CID)[0])

    def test_tag_needs_authorization_and_pushes(self):
        r = make(auth=False)
        with self.assertRaises(M.Refused):
            M.tag(r, CID, ans("Y"))
        r = make()
        self.assertEqual(1, M.tag(r, CID, ans("y")))
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(0, M.tag(r, CID, ans("Y")))
        self.assertIn("Asset to attach", buf.getvalue())
        self.assertIn(sha(b"zip bytes"), buf.getvalue())
        self.assertNotIn("<<", buf.getvalue())
        self.assertEqual(sh(r, "git", "rev-parse", "HEAD"), sh(r, "git", "ls-remote", "origin", "refs/tags/v0.2.0-rc1^{}").split()[0])
        with self.assertRaises(M.Refused):
            M.tag(r, CID, ans("Y"))

    def test_a_repack_voids_the_authorization(self):
        r = make()
        reg = (r / M.REGISTRY).read_text().replace(sha(b"zip bytes"), "e" * 64)
        (r / M.REGISTRY).write_text(reg)
        with self.assertRaises(M.Refused):
            M.authorization(r, M.load(r, CID)[0])

    def test_verify(self):
        r = make()
        h = sha(b"zip bytes")
        rel = {"prerelease": True, "draft": False, "tag_name": "v0.2.0-rc1", "html_url": "u", "id": 1, "published_at": "t",
               "assets": [{"name": "BCPL-0.2.0-rc1-BC0007.zip", "id": 2, "size": 9, "digest": "sha256:" + h}]}
        get = lambda url: rel if "releases/tags" in url else {"object": {"sha": "s"}}
        self.assertEqual(0, M.verify(r, CID, get))
        rel["assets"][0]["digest"] = "sha256:" + "0" * 64
        self.assertEqual(1, M.verify(r, CID, get))


if __name__ == "__main__":
    unittest.main()
