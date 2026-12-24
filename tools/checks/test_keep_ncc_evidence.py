import runpy
import tempfile
import unittest
from pathlib import Path

K = runpy.run_path(str(Path(__file__).with_name("keep-ncc-evidence")))


class KeepEvidence(unittest.TestCase):
    def build(self, root):
        run = root / "ncc5-round-b-1"
        run.mkdir()
        (run / "NCCREB.summary").write_text("JOB 1\n")
        (run / "revision.txt").write_text("abc\n")
        (run / "NCCREB.report").write_bytes(b"x" * 100)
        (run / "big.summary").write_text("a" * (K["MAX_BYTES"] + 1))
        (run / "bin.job").write_bytes(b"\0\1\2")
        extra = root / "native-compiler-equivalence" / "run-1"
        extra.mkdir(parents=True)
        (extra / "summary.json").write_text("{}\n")
        (extra / "log.txt").write_text("not selected for copy\n")
        (root / "unrelated-dir").mkdir()
        (root / "unrelated-dir" / "f").write_text("z")
        (root / ".gitignore").write_text("*\n")

    def test_plan_keeps_only_small_text_and_lists_losses(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.build(root)
            kept, rest, lost, selected = K["plan"](root)
            self.assertEqual(sorted(p.name for p in kept), ["NCCREB.summary", "revision.txt", "summary.json"])
            self.assertEqual(sorted(p.name for p in rest), ["NCCREB.report", "big.summary", "bin.job", "log.txt"])
            self.assertEqual([p.name for p in lost], ["unrelated-dir"])
            self.assertEqual([p.name for p in selected], ["native-compiler-equivalence", "ncc5-round-b-1"])

    def test_collect_copies_text_hashes_everything_and_deletes_nothing(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as out:
            root = Path(d)
            self.build(root)
            before = sorted(str(p) for p in root.rglob("*"))
            K["collect"](root, Path(out))
            self.assertEqual(sorted(str(p) for p in root.rglob("*")), before)
            self.assertTrue((Path(out) / "ncc5-round-b-1/NCCREB.summary").is_file())
            self.assertFalse((Path(out) / "ncc5-round-b-1/NCCREB.report").exists())
            manifest = (Path(out) / "manifest.sha256").read_text()
            self.assertEqual(manifest.count("\n"), 8)
            self.assertIn("hash-only  unrelated-dir/f", manifest)
            self.assertIn("hash-only  ncc5-round-b-1/NCCREB.report", manifest)


if __name__ == "__main__":
    unittest.main()
