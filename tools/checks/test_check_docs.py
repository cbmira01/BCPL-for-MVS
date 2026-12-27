import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_docs  # noqa: E402


def make(root, files):
    for name, text in files.items():
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, "utf-8")


class CheckDocsTest(unittest.TestCase):
    def rules(self, files):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            make(root, files)
            return sorted(r for r, _, _ in check_docs.check(root))

    def test_clean_tree(self):
        files = {
            "docs/README.md": "[t](product/Tutorial-on-X.md)\n",
            "docs/product/Tutorial-on-X.md": "text\n",
        }
        self.assertEqual(self.rules(files), [])

    def test_zero_byte_markdown(self):
        files = {"docs/README.md": "x\n", "docs/Guide-to-Y.md": ""}
        self.assertEqual(self.rules(files), ["D1"])

    def test_broken_link_and_code_span_ignored(self):
        files = {"docs/README.md": "[a](missing.md) `[b](also-missing.md)`\n"}
        self.assertEqual(self.rules(files), ["D2"])

    def test_external_and_anchor_links_ignored(self):
        files = {"docs/README.md": "[a](https://x.org/y) [b](#top)\n"}
        self.assertEqual(self.rules(files), [])

    def test_naming_and_index(self):
        files = {
            "docs/README.md": "none\n",
            "docs/project/Guide-to-Z.md": "x\n",
        }
        self.assertEqual(self.rules(files), ["D3", "D4"])

    def test_live_repository_is_clean(self):
        self.assertEqual(check_docs.check(), [])


if __name__ == "__main__":
    unittest.main()
