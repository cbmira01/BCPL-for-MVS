"""Offline tests. Console, VTOC and catalog lines are real text from the owner's
bench run of 2026-12-27; the dasdls listing is synthetic (format not yet seen)."""
import datetime as dt
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("audit", Path(__file__).with_name("audit-datasets.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

CONSOLE = """02:33:23 / UNIT TYPE STATUS  VOLSER VOLSTATE   UNIT TYPE STATUS  VOLSER VOLSTATE
02:33:23 / 190  3390 O       TSO001 STRG/RSDNT 191  3390 O       TSO002 STRG/RSDNT
02:33:23 / 192  3390 O       TSO003 STRG/RSDNT 248  3350 A       PAGE00 PRIV/RSDNT
02:33:23 / 290  3390 O       WORK01  PUB/RSDNT 291  3390 O       WORK02  PUB/RSDNT
02:33:23 / 380  3380 O       INT001 PRIV/RSDNT
02:33:23 / 390  3390 S       TK5RES PRIV/RSDNT 391  3390 A       TK5CAT PRIV/RSDNT
02:33:23 / 190  3390 O       TSO001 STRG/RSDNT 191  3390 O       TSO002 STRG/RSDNT
"""
VTOC = """HERC01.ISP.PROF                                19723   00000    PARTITIONED   00001     TSO001       00001      RACF
HERC02.BCPL.TEST                               27926   00000    PARTITIONED   00001     TSO001       00001      RACF
HERC02.BCPL.MR10KIT.LOAD                       36026   00000    PARTITIONED   00001     TSO001       00001      RACF
SYS26361.T000000.RA000.JOB1.R0000001           36126   00000    PARTITIONED   00001     WORK01       00001      RACF
SYS1.PROCLIB                                   10023   00000    PARTITIONED   00001     TK5RES       00001      RACF
"""
CAT = "ALIAS --------- ALGOL\nALIAS --------- BREXX\nNONVSAM ------- HERC02.BCPL.MR10KIT.LOAD\n"


class AuditTests(unittest.TestCase):
    def test_all_units_on_each_line(self):
        vols = audit.online_dasd_volumes(CONSOLE)
        self.assertEqual([v for v, _ in vols],
                         ["TSO001", "TSO002", "TSO003", "PAGE00", "WORK01", "WORK02", "INT001", "TK5RES", "TK5CAT"])
        self.assertIn(("INT001", "3380"), vols)

    def test_vtoc_rows_and_dates(self):
        rows = audit.parse_vtoc(VTOC)
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[1]["volume"], "TSO001")
        self.assertEqual(rows[1]["created"], dt.date(2026, 10, 6))   # 279th day of 2026
        self.assertEqual(rows[0]["created"], dt.date(2023, 7, 16))
        self.assertEqual(rows[2]["created"], dt.date(2026, 12, 26))

    def test_alias_and_catalog(self):
        self.assertEqual(audit.alias_names(CAT), ["ALGOL", "BREXX"])
        self.assertEqual(audit.parse_catalog(CAT), {"HERC02.BCPL.MR10KIT.LOAD"})
        deck = "".join(audit.alias_names(CAT))
        self.assertEqual(deck, "ALGOLBREXX")

    def test_classes(self):
        r = {r["dsn"]: r for r in audit.parse_vtoc(VTOC)}
        today = dt.date(2026, 12, 27)
        ev = {"HERC02.BCPL.TEST": "tree: x.md"}
        m = {"HERC02.BCPL.MR10KIT.LOAD"}
        c = lambda d, pr=(), img=(): audit.classify_one(r[d], m, ev, set(pr), set(img), today)[0]
        self.assertEqual(c("HERC02.BCPL.MR10KIT.LOAD"), "managed")
        self.assertEqual(c("HERC02.BCPL.TEST"), "leftover")
        self.assertEqual(c("SYS26361.T000000.RA000.JOB1.R0000001"), "jobtemp")
        self.assertEqual(c("HERC01.ISP.PROF", img=["HERC01.ISP.PROF"]), "tk5")
        self.assertEqual(c("HERC01.ISP.PROF", pr=["TSO001"]), "tk5")
        self.assertEqual(c("HERC01.ISP.PROF"), "unknown")
        self.assertEqual(c("SYS1.PROCLIB"), "tk5")

    def test_image_names_and_pristine(self):
        img = audit.parse_image_names("## /tk5/dasd/tso001.190\nHERC01.ISP.PROF  x\n## /tk5/dasd/work01.290\nFOO.BAR\n")
        self.assertEqual(img, {"TSO001": {"HERC01.ISP.PROF"}, "WORK01": {"FOO.BAR"}})
        h = "a" * 64
        text = f"{h}  /tk5/dasd/int001.380\n{'b'*64}  /tk5/dasd/tso001.190\n# pristine image copy\n{h}  /tk5/dasd/int001.380\n"
        self.assertEqual(audit.pristine_from_hashes(text), {"INT001"})


if __name__ == "__main__":
    unittest.main()
