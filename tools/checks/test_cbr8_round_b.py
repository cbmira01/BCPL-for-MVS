"""Offline checks of the CBR.8 round B runner: no MVS job is submitted."""
from pathlib import Path
import os
import runpy
import tempfile
import unittest

RUN = runpy.run_path(str(Path(__file__).with_name("run-cbr8-round-b")))
A = RUN["A"]
CORE = RUN["COMPILER"].core
ROOT = Path(__file__).resolve().parents[2]

IMAGE = "G1L10 G2L20\nZ\nG13L1 G15L4 G26L5 G29L1 G33L2 G39L3 G40L1 G41L1 G42L1 G43L1\nZ\nG50L6\nZ\n"

MAP = """
 F64-LEVEL LINKAGE EDITOR OPTIONS SPECIFIED NCAL,LET,LIST,XREF,MAP
IEW0000     NAME SYN(R)
IEW0461  BCPLMAIN

                                                CROSS REFERENCE TABLE

  CONTROL SECTION                       ENTRY

    NAME    ORIGIN  LENGTH                NAME   LOCATION     NAME   LOCATION     NAME   LOCATION     NAME   LOCATION
  SYN           00    2970

  LOCATION  REFERS TO SYMBOL  IN CONTROL SECTION             LOCATION  REFERS TO SYMBOL  IN CONTROL SECTION
        C            BCPLMAIN       $UNRESOLVED
 ENTRY ADDRESS       00

 TOTAL LENGTH      2970
****SYN       DOES NOT EXIST BUT HAS BEEN ADDED TO DATA SET
IEW0000     NAME LEX(R)
IEW0461  BCPLMAIN

                                                CROSS REFERENCE TABLE

  CONTROL SECTION                       ENTRY

    NAME    ORIGIN  LENGTH                NAME   LOCATION     NAME   LOCATION     NAME   LOCATION     NAME   LOCATION
  LEX           00     A40   START     10
                                       OTHER      20

  LOCATION  REFERS TO SYMBOL  IN CONTROL SECTION             LOCATION  REFERS TO SYMBOL  IN CONTROL SECTION
        C            BCPLMAIN       $UNRESOLVED                  14            SYN              SYN
 ENTRY ADDRESS       00

 TOTAL LENGTH       A40
"""


class RoundBTests(unittest.TestCase):
    def test_campaign_deck_has_both_paths_for_every_container(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(ROOT)
        CORE.batch_password = lambda config: "OFFLINE"
        config = CORE.load_config()
        with tempfile.TemporaryDirectory() as work:
            interpreter = Path(work) / "icint20.asm"
            A["CBR3"]["prepare_interpreter"](interpreter)
            image = IMAGE + "\n".join(A["CBR3"]["WRAPPERS"]) + "\nZ\n"
            deck, expected = RUN["campaign"](config, interpreter, image)
        RUN["check_deck"](deck, expected)
        keys = list(RUN["SECTION_KEYS"].values())
        self.assertEqual(len(keys), 11)
        for skey in keys:
            for step in (f"XT{skey}", f"XA{skey}"):
                self.assertEqual(expected[step], 0, step)
            self.assertEqual(expected[f"LT{skey}"], A["OBSERVE"], f"LT{skey}")
        for key in "BSTCL":
            self.assertEqual(expected[f"XD{key}"], 0)
            self.assertEqual(expected[f"LD{key}"], A["OBSERVE"])
        self.assertEqual(deck.count("PARM='/LN/'"), 11)
        self.assertEqual(deck.count("PARM='/M/'"), 5)
        self.assertEqual(deck.count("PGM=IEWL,REGION=1024K"), 16)
        self.assertEqual(deck.count("PGM=IFOX00,REGION=4000K"), 11)
        self.assertEqual(deck.count("@@STEP "), 1 + 11 * 3 + 5 * 2)
        self.assertEqual(deck.count("//SYSGO    DD DSN=&&XD"), 5)
        self.assertIn("//HEADERS  DD DSN=&&HDRLIB,DISP=(OLD,PASS)", deck)
        self.assertIn("DSORG=PO,RECFM=FB,LRECL=80,BLKSIZE=80", deck)

    def test_containers_split_into_their_sections(self):
        for key, name in RUN["CONTAINERS"]:
            source = (RUN["HIST"] / name).read_text("ascii")
            parts = RUN["split_sections"](source, RUN["SECTIONS"][key])
            self.assertEqual({n for n, _ in parts}, RUN["SECTIONS"][key])
            for _, part in parts:
                self.assertTrue(part.startswith("SECTION "))
                self.assertNotIn("\n.\n", part)
        with self.assertRaises(ValueError):
            RUN["split_sections"]('SECTION "A"\n.\nSECTION "B"\n', {"A"})

    def test_map_parser_reads_sections_symbols_and_messages(self):
        sections, symbols, messages = RUN["parse_map"](MAP)
        self.assertEqual(sections, {"SYN": ("00", 0x2970), "LEX": ("00", 0xA40)})
        self.assertEqual(symbols, {"BCPLMAIN": False, "SYN": True})
        self.assertIn("IEW0461  BCPLMAIN", messages)
        self.assertIn("IEW0000     NAME LEX(R)", messages)

    def test_inventory_requires_both_paths_to_agree(self):
        names = {"B": ["BCPL"], "S": ["SYN", "LEX"], "T": ["TRNA", "TRNB"],
                 "C": ["CGA", "CGB", "CGC", "CGD", "CGE"], "L": ["BLIB"]}
        segments, rows = {}, []

        def table(sections, length="100"):
            body = "".join(f"  {n:<8}    00     {length}\n" for n in sections)
            return ("  CONTROL SECTION                       ENTRY\n"
                    "    NAME    ORIGIN  LENGTH\n" + body +
                    "\n  LOCATION  REFERS TO SYMBOL  IN CONTROL SECTION\n"
                    "        4            $LOAD$       $UNRESOLVED\n"
                    " ENTRY ADDRESS       00\n")

        for key, sections in names.items():
            for name in sections:        # text path: one map per section
                step = "LT" + RUN["SECTION_KEYS"][name]
                segments[step] = table([name])
                rows.append(f"{step} IEWL RC=0004")
            segments[f"LD{key}"] = table(sections)   # direct path: one module list
            rows.append(f"LD{key} IEWL RC=0004")
        receipt = "\n".join(rows)
        ok, lines = RUN["inventory"](segments, receipt)
        self.assertTrue(ok, "\n".join(lines))
        self.assertIn("not defined in this object set ['$LOAD$']", "\n".join(lines))
        # a length difference on one path fails
        bad = dict(segments, LDC=table(names["C"], length="104"))
        ok, lines = RUN["inventory"](bad, receipt)
        self.assertFalse(ok)
        self.assertIn("lengths differ", "\n".join(lines))
        # a missing section fails
        short = dict(segments, LDS=table(["SYN"]))
        ok, lines = RUN["inventory"](short, receipt)
        self.assertFalse(ok)
        # a link step that did not run fails
        ok, lines = RUN["inventory"](segments, "\n".join(rows[:-1]))
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
