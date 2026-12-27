import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).parent


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


clean = load("clean", "cleanup-datasets.py")


class CleanupTests(unittest.TestCase):
    def test_families(self):
        f = clean.family_of
        self.assertEqual(f("HERC02.BCPL.R4CB.MR10KIT.LOAD"), "trial-install")
        self.assertEqual(f("HERC02.BCPL.T7MR.DIST.DOCS"), "trial-install")
        self.assertEqual(f("HERC02.BCPL.TA1A.FBREST"), "tape-test")
        self.assertEqual(f("HERC02.BCPL.TPTEST.SRC"), "tape-test")
        self.assertEqual(f("HERC02.BCPL.NATIVE.ASM"), "native-old")
        self.assertEqual(f("HERC02.BCPL.TEST"), "old-naming")
        self.assertIsNone(f("HERC02.BCPL.MYSTERY.X"))
        self.assertIsNone(f("HERC02.BCPL.R4CB"))       # no deeper qualifier: not a trial install

    def test_select_guards(self):
        r = lambda d: {"dsn": d}
        rows = [(r("HERC02.BCPL.OBJ"), "leftover", "", "yes"),
                (r("HERC02.BCPL.TEST"), "leftover", "", "yes"),
                (r("HERC02.BCPL.R4CB.X.Y"), "leftover", "", "NO"),
                (r("HERC02.BCPL.WEIRD.THING"), "leftover", "", "yes"),
                (r("HERC02.BCPL.MR10KIT.LOAD"), "leftover", "", "yes"),
                (r("SMF.DAILY"), "leftover", "", "yes"),
                (r("HERC02.BCPL.JCL"), "tk5", "", "yes")]
        fams, prot, unc, nofam = clean.select(rows, {"HERC02.BCPL.MR10KIT.LOAD"})
        self.assertEqual(fams["old-naming"], ["HERC02.BCPL.TEST"])
        self.assertEqual(prot, ["HERC02.BCPL.OBJ"])
        self.assertEqual(unc, ["HERC02.BCPL.R4CB.X.Y"])
        self.assertEqual(nofam, ["HERC02.BCPL.WEIRD.THING"])
        self.assertEqual(sum(len(v) for v in fams.values()), 1)

    def test_deck_refuses_foreign_names(self):
        with self.assertRaises(AssertionError):
            clean.delete_deck(type("C", (), {"authenticated_job_card": staticmethod(lambda *a, **k: [])}), {}, ["SYS1.PROCLIB"], "x")


if __name__ == "__main__":
    unittest.main()
