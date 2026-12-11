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
        for key in "BSTCL":
            for step in (f"XT{key}", f"XD{key}", f"XA{key}"):
                self.assertEqual(expected[step], 0, step)
            for step in (f"LT{key}", f"LD{key}"):
                self.assertEqual(expected[step], A["OBSERVE"], step)
        self.assertEqual(deck.count("PARM='/LN/'"), 5)
        self.assertEqual(deck.count("PARM='/M/'"), 5)
        self.assertEqual(deck.count("PGM=IEWL,REGION=1024K"), 10)
        self.assertEqual(deck.count("PGM=IFOX00,REGION=4000K"), 5)
        self.assertEqual(deck.count("@@STEP "), 1 + 5 * 5)
        self.assertEqual(deck.count("//SYSGO    DD DSN=&&XD"), 5)
        self.assertIn("//HEADERS  DD DSN=&&HDRLIB,DISP=(OLD,PASS)", deck)
        self.assertNotIn("ICINT20T", deck)

    def test_map_parser_reads_sections_symbols_and_messages(self):
        sections, symbols, messages = RUN["parse_map"](MAP)
        self.assertEqual(sections, {"SYN": ("00", 0x2970), "LEX": ("00", 0xA40)})
        self.assertEqual(symbols, {"BCPLMAIN": False, "SYN": True})
        self.assertIn("IEW0461  BCPLMAIN", messages)
        self.assertIn("IEW0000     NAME LEX(R)", messages)

    def test_inventory_requires_both_paths_to_agree(self):
        segments = {"LTL": MAP, "LDL": MAP}
        receipt = "LTL IEWL RC=0008\nLDL IEWL RC=0008\n".replace("LTL", "LTL      ")
        receipt = "\n".join(f"{s} IEWL RC=0008" for s in ("LTB", "LDB", "LTS", "LDS", "LTT", "LDT",
                                                           "LTC", "LDC", "LTL", "LDL"))
        sections = {key: segments["LTL"] for key in ("LTB", "LDB", "LTS", "LDS", "LTT", "LDT",
                                                      "LTC", "LDC", "LTL", "LDL")}
        ok, lines = RUN["inventory"](sections, receipt)
        text = "\n".join(lines)
        self.assertFalse(ok)  # the sample map has no BCPL/SYN/... sections for most containers
        self.assertIn("expected sections not found", text)
        # a matching pair for BLIB only: agree
        different = MAP.replace("A40   START", "A44   START")
        ok, lines = RUN["inventory"]({**sections, "LDL": different}, receipt)
        self.assertIn("lengths differ", "\n".join(lines))
        self.assertFalse(ok)

    def test_inventory_passes_when_every_container_agrees(self):
        names = {"B": ["BCPL"], "S": ["SYN", "LEX"], "T": ["TRNA", "TRNB"],
                 "C": ["CGA", "CGB", "CGC", "CGD", "CGE"], "L": ["BLIB"]}
        segments, rows = {}, []
        for key, sections in names.items():
            body = "".join(f"  {n:<8}    00     100\n" for n in sections)
            text = ("  CONTROL SECTION                       ENTRY\n"
                    "    NAME    ORIGIN  LENGTH\n" + body +
                    "\n  LOCATION  REFERS TO SYMBOL  IN CONTROL SECTION\n"
                    "        4            $LOAD$       $UNRESOLVED\n"
                    " ENTRY ADDRESS       00\n")
            for step in (f"LT{key}", f"LD{key}"):
                segments[step] = text
                rows.append(f"{step} IEWL RC=0004")
        ok, lines = RUN["inventory"](segments, "\n".join(rows))
        self.assertTrue(ok, "\n".join(lines))
        self.assertIn("not defined in this object set ['$LOAD$']", "\n".join(lines))


if __name__ == "__main__":
    unittest.main()
