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
        self.assertEqual(f("HERC02.BCPL.R4CB.MR10KIT.LOAD"), "install-trials")
        self.assertEqual(f("HERC02.BCPL.T7MR.DIST.DOCS"), "install-trials")
        self.assertEqual(f("HERC02.BCPL.TA1A.FBREST"), "tape-test")
        self.assertIsNone(f("HERC02.BCPL.TA2R3S.BT0004"))
        self.assertEqual(f("HERC02.BCPL.TPTEST.SRC"), "tape-test")
        self.assertEqual(f("HERC02.BCPL.NATIVE.ASM"), "native-old")
        self.assertEqual(f("HERC02.BCPL.TEST"), "old-naming")
        self.assertEqual(f("HERC02.BCPL.R0006CB.CAMBRIDG.JCL"), "rel3-trials")
        self.assertEqual(f("HERC02.BCPL.R0006ST.BT0001"), "rel3-trials")
        self.assertEqual(f("HERC02.BCPL.R0007ST.BT0001"), "rel3-trials")
        for kept in ("HERC02.BCPL.R0007NT.CAMBRIDG.JCL", "HERC02.BCPL.R0007CB.BSL.SAMPLE", "HERC02.BCPL.R0007MR.MR10KIT.LOAD",
                     "HERC02.BCPL.R3PREP.BT0029"):
            self.assertIsNone(f(kept), kept)                      # kept sets belong to no deletion family
            self.assertTrue(clean.RELEASE_SOURCE.match(kept), kept)
        self.assertIsNone(f("HERC02.BCPL.MYSTERY.X"))
        self.assertIsNone(f("HERC02.BCPL.R4CB"))       # no deeper qualifier: not a trial install
        self.assertIsNone(f("HERC02.BCPL.TA2RB.INSTALL"))  # only BTnnnn copies are staging
        self.assertIsNone(f("HERC02.BCPL.TA2XYZ.BT0001"))  # exact prefixes, not TA*

    def test_select_guards(self):
        r = lambda d: {"dsn": d}
        rows = [(r("HERC02.BCPL.OBJ"), "leftover", "", "yes"),
                (r("HERC02.BCPL.TEST"), "leftover", "", "yes"),
                (r("HERC02.BCPL.R4CB.X.Y"), "leftover", "", "NO"),
                (r("HERC02.BCPL.WEIRD.THING"), "leftover", "", "yes"),
                (r("HERC02.BCPL.TA2R3S.BT0004"), "leftover", "", "yes"),
                (r("HERC02.BCPL.MR10KIT.LOAD"), "leftover", "", "yes"),
                (r("SMF.DAILY"), "leftover", "", "yes"),
                (r("HERC02.BCPL.JCL"), "tk5", "", "yes")]
        fams, release, unc, nofam = clean.select(rows, {"HERC02.BCPL.MR10KIT.LOAD"})
        self.assertEqual(sorted(fams["old-naming"]), ["HERC02.BCPL.OBJ", "HERC02.BCPL.TEST"])
        self.assertEqual(release, ["HERC02.BCPL.TA2R3S.BT0004"])
        self.assertEqual(unc, ["HERC02.BCPL.R4CB.X.Y"])
        self.assertEqual(nofam, ["HERC02.BCPL.WEIRD.THING"])

    def test_deck_guards(self):
        core = type("C", (), {"authenticated_job_card": staticmethod(lambda *a, **k: ["//J JOB"])})
        managed = {"HERC02.BCPL.MR10KIT.LOAD"}
        ok = clean.delete_deck(core, {}, ["HERC02.BCPL.TEST"], "old", managed)
        self.assertIn(" DELETE 'HERC02.BCPL.TEST'", ok)
        for bad in ("SYS1.PROCLIB", "HERC02.BCPL.MR10KIT.LOAD", "HERC02.BCPL.*",
                    "HERC02.BCPL.TA2R3S.BT0004", "HERC02.BCPL.WEIRD.THING", "HERC02.BCPL."):
            with self.assertRaises(ValueError, msg=bad):
                clean.delete_deck(core, {}, [bad], "x", managed)

class Rel3Tests(unittest.TestCase):
    def test_rel3_names_are_split_into_deleted_and_kept(self):
        r = lambda d: {"dsn": d}
        trial = [f"HERC02.BCPL.R0006ST.BT{n:04d}" for n in (1, 2, 3)] + [f"HERC02.BCPL.R0007ST.BT{n:04d}" for n in (1, 2, 3)] + \
                [f"HERC02.BCPL.{p}.DS{n}" for p in ("R0006MR", "R0006NT", "R0006CB") for n in range(1, 11)]
        kept = [f"HERC02.BCPL.R3PREP.BT{n:04d}" for n in range(4, 31)] + \
               [f"HERC02.BCPL.{p}.DS{n}" for p in ("R0007MR", "R0007NT", "R0007CB") for n in range(1, 11)]
        rows = [(r(n), "leftover", "", "yes") for n in trial + kept]
        fams, release, unc, nofam = clean.select(rows, set())
        self.assertEqual(sorted(fams["rel3-trials"]), sorted(trial))
        self.assertEqual(sorted(release), sorted(kept))
        self.assertEqual((unc, nofam), ([], []))
        self.assertEqual(sum(len(v) for k, v in fams.items() if k != "rel3-trials"), 0)
        core = type("C", (), {"authenticated_job_card": staticmethod(lambda *a, **k: ["//J JOB"])})
        clean.delete_deck(core, {}, trial[:5], "rel3-trials", set())
        for name in kept:
            with self.assertRaises(ValueError, msg=name):
                clean.delete_deck(core, {}, [name], "rel3-trials", set())


def fixture_names():
    """The 194 names that the owner's run of 27 December 2026 printed (171 unmatched, 23 protected)."""
    boot_ext = ["BOOT.ASM", "BOOT.JCL", "BOOT.OBJ", "BOOT.SOURCE", "CAMBRIDG.SOURCE", "DIST.DOCS", "DIST.INST",
                "EXT.ASM", "EXT.MAC", "EXT.OBJ", "EXT.SOURCE"]
    mr10 = [f"MR10KIT.{x}" for x in ("ASM", "BCPLDEMO", "JCL", "LANGDEMO", "LIBRARY", "LOAD", "OBJ", "SOURCE", "TESTS")]
    ins = ["BOOT"] + [x for x in boot_ext if x != "DIST.INST"] + ["INSTALL"] + mr10
    ins = sorted(set(ins) - {"DIST.INST"})
    sets = {
        "TA2INS": ins, "TA2R3I": ins,
        "TA3N1": ["DIST.DOCS", "DIST.INST"] + mr10,
        "TA3N2": boot_ext, "TA3N3": boot_ext + mr10,
        "X5CB": boot_ext + mr10, "X5MR": ["DIST.DOCS", "DIST.INST"] + mr10, "X5NT": boot_ext,
        "TA2RB": [f"BT{n:04d}" for n in range(1, 22)], "TA2STG": [f"BT{n:04d}" for n in range(1, 22)],
        "X5ST": ["BT0001", "BT0002"],
    }
    counts = {"TA2INS": 21, "TA2R3I": 21, "TA3N1": 11, "TA3N2": 11, "TA3N3": 20, "X5CB": 20, "X5MR": 11,
              "X5NT": 11, "TA2RB": 21, "TA2STG": 21, "X5ST": 2}
    names = ["HERC02.BCPL.TA1B.LOAD"]
    for p, sfx in sets.items():
        assert len(sfx) == counts[p], (p, len(sfx))
        names += [f"HERC02.BCPL.{p}.{x}" for x in sfx]
    protected = [f"HERC02.BCPL.TA2R3S.BT{n:04d}" for n in range(1, 22)] + \
                [f"HERC02.BCPL.TA3R4S.BT{n:04d}" for n in (1, 2)]
    return names, protected


class FixtureTests(unittest.TestCase):
    def test_every_printed_name_is_placed(self):
        unmatched, protected = fixture_names()
        self.assertEqual(len(unmatched), 171)
        self.assertEqual(len(protected), 23)
        r = lambda d: {"dsn": d}
        rows = [(r(n), "leftover", "", "yes") for n in unmatched + protected]
        fams, release, unc, nofam = clean.select(rows, set())
        self.assertEqual(nofam, [])
        self.assertEqual(unc, [])
        self.assertEqual(sorted(release), sorted(protected))
        placed = sum(len(v) for v in fams.values())
        self.assertEqual(placed, 171)
        self.assertEqual(len(fams["install-trials"]), 21 + 21 + 11 + 11 + 20 + 20 + 11 + 11)
        self.assertEqual(len(fams["tape-staging"]), 21 + 21 + 2)
        self.assertEqual(fams["tape-test"], ["HERC02.BCPL.TA1B.LOAD"])
        # the other 110 of the 304: counts only were printed, so one real-looking name per family
        extra = ["HERC02.BCPL.R4CB.EXT.OBJ", "HERC02.BCPL.T7NT.BOOT.ASM", "HERC02.BCPL.TA1A.FBREST",
                 "HERC02.BCPL.TA4R1.LOAD", "HERC02.BCPL.TPTEST.SRC", "HERC02.BCPL.TPOBJ.RESTORE",
                 "HERC02.BCPL.NATIVE.OBJ", "HERC02.BCPL.TEST", "HERC02.BCPL.OBJ", "HERC02.BCPL.ASM"]
        f2, _r, _u, n2 = clean.select([(r(n), "leftover", "", "yes") for n in extra], set())
        self.assertEqual(n2, [])
        self.assertEqual(sum(len(v) for v in f2.values()), len(extra))


if __name__ == "__main__":
    unittest.main()
