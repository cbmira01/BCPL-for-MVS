import tempfile
import unittest
from pathlib import Path

import scan_global_declarations as S


class ParseTests(unittest.TestCase):
    def test_block_with_dollar_parens(self):
        self.assertEqual(S.parse_text("GLOBAL $( A:204 B:205 $)"), [("A", 204), ("B", 205)])

    def test_braces_and_case(self):
        self.assertEqual(S.parse_text("global { X : 7 }"), [("X", 7)])

    def test_comments_are_ignored(self):
        t = "GLOBAL $( A:10 // B:11\n /* C:12 */ D:13 $)"
        self.assertEqual(S.parse_text(t), [("A", 10), ("D", 13)])

    def test_out_of_range_dropped(self):
        self.assertEqual(S.parse_text("GLOBAL $( A:700 B:699 $)"), [("B", 699)])

    def test_not_a_global_block(self):
        self.assertEqual(S.parse_text("LET F() = 1\nMANIFEST $( M:5 $)"), [])


class RunTests(unittest.TestCase):
    def test_free_runs(self):
        self.assertEqual(S.free_runs({152, 153, 160}, 150, 162), [(150, 151), (154, 159), (161, 162)])

    def test_min_run(self):
        self.assertEqual(S.free_runs({152, 160}, 150, 162, min_run=5), [(153, 159)])

    def test_edges(self):
        self.assertEqual(S.free_runs(set(), 5, 7), [(5, 7)])
        self.assertEqual(S.free_runs({5, 6, 7}, 5, 7), [])


class ScanTests(unittest.TestCase):
    def test_scan_and_group(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "native-cambridge-compiler/headers").mkdir(parents=True)
            (root / "native-cambridge-compiler/headers/trnhdr").write_text("GLOBAL $( LOAD:231 $)\n")
            (root / "workarea").mkdir()
            (root / "workarea/x").write_text("GLOBAL $( SKIPPED:300 $)\n")
            decl = S.scan(str(root))
            self.assertEqual(list(decl), [231])
            self.assertEqual(decl[231][0][0], "compiler-internal")

    def test_spike_fixtures_are_not_claims(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "bcpl-standard-library/spike").mkdir(parents=True)
            (root / "bcpl-standard-library/spike/x.bcpl").write_text("GLOBAL $( T:338 $)\n")
            self.assertEqual(dict(S.scan(str(root))), {})


if __name__ == "__main__":
    unittest.main()
