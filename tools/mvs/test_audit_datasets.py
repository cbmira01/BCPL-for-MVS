import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("audit", Path(__file__).with_name("audit-datasets.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class AuditTests(unittest.TestCase):
    def test_online_volumes(self):
        text = "IEE450I\n150 3350 O PUB000 PRIV/RSDNT\n151 3350 O MVSRES PRIV/RSDNT\n152 3350 F-NRD\nnoise 1 2 3\n"
        self.assertEqual(audit.online_dasd_volumes(text), [("PUB000", "3350"), ("MVSRES", "3350")])

    def test_classes(self):
        ev = {"HERC02.OLD.TEST": "git history"}
        m = {"HERC02.BCPL.X"}
        c = audit.classify_one
        self.assertEqual(c("HERC02.BCPL.X", m, ev, set(), None)[0], "managed")
        self.assertEqual(c("SYS1.PROCLIB", m, ev, set(), None)[0], "tk5")
        self.assertEqual(c("FOO.BAR", m, ev, {"V1"}, "V1")[0], "tk5")
        self.assertEqual(c("HERC02.OLD.TEST", m, ev, set(), "V2")[0], "leftover")
        self.assertEqual(c("HERC02.MYSTERY", m, ev, set(), None)[0], "unknown")

    def test_pristine(self):
        h = "a" * 64
        text = f"{h}  /tk5/dasd/pub000.3350\n{'b'*64}  /tk5/dasd.usr/work01.3350\n# pristine image copy\n{h}  /tk5/dasd/pub000.3350\n"
        self.assertEqual(audit.pristine_from_hashes(text), {"PUB000"})

    def test_parse_catalog(self):
        cat = "NONVSAM ------- HERC02.OLD.TEST\n    IN-CAT --- SYS1.UCAT\n"
        vt = "VOLUME SERIAL NUMBER IS WORK01\nHERC02.OLD.TEST 2026.001\n"
        v, c = audit.parse_datasets(cat, vt)
        self.assertEqual(v, {"HERC02.OLD.TEST": {"WORK01"}})
        self.assertEqual(c, {"HERC02.OLD.TEST"})


if __name__ == "__main__":
    unittest.main()
