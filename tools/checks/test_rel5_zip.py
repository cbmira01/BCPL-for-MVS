"""Host-only tests for tools/checks/check-rel5-zip, using a synthetic archive in a temporary folder."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import hashlib
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
loader = SourceFileLoader("rel5zip", str(ROOT / "tools/checks/check-rel5-zip"))
M = module_from_spec(spec_from_loader("rel5zip", loader))
loader.exec_module(M)
sha = lambda b: hashlib.sha256(b).hexdigest()
CID, VOL = "BCPL-0.2.0-rc1", "BC0007"


def build(tmp, mutate=None):
    aws = "bcpl-0.2.0-rc1-BC0007.aws"
    tape = "tape bytes".encode("cp037")
    notices = {n: f"notice {n}".encode() for n in M.NOTICES}
    e = {aws: tape, f"{CID}.yaml": b"manifest", "BOOT.jcl": b"//BOOT", "BT2.jcl": b"//BT2", "VERIFICATION.json": b"{}"}
    e.update({Path(n).name: b for n, b in notices.items()})
    e["README.md"] = f"# Guide\n{CID} {VOL} {sha(tape)} guide revision 2. release candidate\n".encode()
    if mutate:
        mutate(e)
    e["SHA256SUMS"] = "".join(f"{sha(b)}  {n}\n" for n, b in sorted(e.items())).encode()
    z = Path(tmp) / "a.zip"
    with ZipFile(z, "w") as f:
        for n, b in e.items():
            f.writestr(n, b)
    row = {"archive_sha256": sha(z.read_bytes()), "aws_sha256": sha(tape), "guide_revision": 2}
    return z, row, sha(b"manifest"), notices


def run(tmp, mutate=None, row_edit=None):
    z, row, msha, notices = build(tmp, mutate)
    if row_edit:
        row_edit(row)
    return {n: (s, d) for n, s, d in M.check(z, row, msha, "7630ffc4" + "0" * 32, notices, CID, VOL)}


class T(unittest.TestCase):
    def test_clean(self):
        with tempfile.TemporaryDirectory() as t:
            r = run(t)
            self.assertEqual({s for s, _ in r.values()}, {"PASS"}, r)

    def test_private_wording_fails(self):
        with tempfile.TemporaryDirectory() as t:
            r = run(t, lambda e: e.update({"README.md": f"{CID} {VOL} {sha(e['bcpl-0.2.0-rc1-BC0007.aws'])} guide revision 2. This is a private candidate".encode()}))
            self.assertEqual(r["guide"][0], "FAIL")

    def test_registry_mismatch_and_extra_entry(self):
        with tempfile.TemporaryDirectory() as t:
            r = run(t, lambda e: e.update({"extra.txt": b"x"}), lambda row: row.update(archive_sha256="0" * 64))
            self.assertEqual((r["registry"][0], r["entries"][0]), ("FAIL", "FAIL"))

    def test_notice_changed(self):
        with tempfile.TemporaryDirectory() as t:
            r = run(t, lambda e: e.update({"INDEX": b"changed"}))
            self.assertEqual(r["notices"][0], "FAIL")

    def test_privacy_review(self):
        with tempfile.TemporaryDirectory() as t:
            r = run(t, lambda e: e.update({"VERIFICATION.json": b'{"p": "/home/someone/x", "m": "a.b@c.org", "ok": "x@noreply.anthropic.com"}'}))
            self.assertEqual(r["privacy"][0], "REVIEW")
            self.assertIn("a.b@c.org", r["privacy"][1])
            self.assertNotIn("noreply", r["privacy"][1])


if __name__ == "__main__":
    unittest.main()
