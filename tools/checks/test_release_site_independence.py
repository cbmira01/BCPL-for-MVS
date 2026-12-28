"""Offline checks of the REL.1 site-independence scan."""
from pathlib import Path
import importlib.util
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("sitecheck", ROOT / "tools/checks/check_release_site_independence.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


class SiteIndependence(unittest.TestCase):
    def test_patterns_find_each_kind(self):
        text = "//HERC02A JOB (1),X\n//S1 EXEC PGM=X\n//D DD DSN=HERC02.BCPL.X,UNIT=SYSDA,VOL=SER=PUB001\nsee /home/u/x\nclean line\n"
        self.assertEqual(sc.scan_text(text), {"HERC02": 2, "job-card": 1, "volume-pin": 1, "bench-path": 1})
        self.assertEqual(sc.scan_text("//STEP EXEC PGM=IEFBR14\n//DD1 DD DSN=&HLQ..BCPL.X,DISP=SHR\n"), {})

    def test_standard_library_members_are_clean(self):
        v = sc.load_validator()
        manifest, dspal = v.load(sc.DEFAULT), v.load(v.DSPAL)
        rows = [r for r in sc.scan(manifest, dspal) if r["dataset"].startswith("BSL_")]
        self.assertEqual(len(rows), 7 + 6 + 6 + 11)
        self.assertEqual([r for r in rows if r["findings"]], [])
        self.assertTrue(all(not r["scanned"] for r in rows if r["dataset"] == "BSL_OBJ"))

    def test_strict_exit_codes(self):
        self.assertEqual(sc.main([]), 0)
        self.assertEqual(sc.main(["--strict"]), 1)
        self.assertEqual(sc.main(["--manifest", "/nonexistent.yaml"]), 2)


if __name__ == "__main__":
    unittest.main()
