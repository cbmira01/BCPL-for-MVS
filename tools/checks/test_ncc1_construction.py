"""Offline synthetic construction evidence. No target or emulator access."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import tempfile
import unittest

HERE = Path(__file__).parent
R = runpy.run_path(str(HERE / "run-ncc1-construction"))
F = runpy.run_path(str(HERE / "test_ncc1_readiness.py"))
card = F["card"]


def checked(name, slots, direct):
    image = bytearray.fromhex("90ECD00C5840F00C07F4") + bytearray(22)
    image += b"\x07" + name.ljust(7).encode("cp037")
    image += bytes.fromhex("9046F00045EB003C" if direct else "9046F00045E0B03C")
    image += (64).to_bytes(4, "big") + bytes(12)
    reloc = bytearray()
    for i in sorted(slots):
        image += (4*i).to_bytes(4, "big")
        reloc += bytes([0, 1, 0, 1, 12, 0, 0, len(image)])
        image += (40).to_bytes(4, "big")
    image[10:12] = len(image).to_bytes(2, "big")
    return [card("ESD", F["sd"](name, len(image)) + F["item"]("BCPLMAIN", 2)),
            card("TXT", image[:48]), card("TXT", image[48:], address=48),
            card("RLD", reloc), card("END")]


def evidence(plan):
    report = " EXECUTION CYCLES = 1, CODE = 0\n" * 22
    sizes = {s: 80 for s in sorted(R["RUNTIME"])}
    for arm, (_, _, section, path) in plan["arms"].items():
        if section == "BCPLSTB":
            raw = F["table"]()
            cards = [raw[i:i+80] for i in range(0, len(raw), 80)]
            sizes[section] = 40
        else:
            slots = R["C"]["WITNESS"][section]
            cards = checked(section, slots, path == "direct")
            sizes[section] = 64 + len(slots)*8
        for row in cards:
            report += f"CBR5 {arm} 1 {row[:40].hex().upper()}\nCBR5 {arm} 2 {row[40:].hex().upper()}\n"
    for label in ("LFOX", "LDIR"):
        report += f"@@STEP {label}@@\n CONTROL SECTION ENTRY\n"
        for i, (section, size) in enumerate(sizes.items()):
            report += f"  {section} {256*i:06X} {size:06X}\n"
        report += (" LOCATION REFERS TO SYMBOL\n 00000C BCPLMAIN BCPLMAIN\n"
                   f" ENTRY ADDRESS {256*list(sizes).index('BCPL'):06X}\n")
    receipt = "".join(f"{step} PROG RC=0000\n" for step in plan["steps"])
    return report, receipt + "JOB RESULT: SUCCESS\n  Statements flagged: 0\n  Highest severity:   0\n"


class Construction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deck, cls.plan = R["prepare"](R["N"]["CORE"]["load_config"]())[R["JOB"]]

    def test_private_paths(self):
        self.assertEqual(len(self.plan["steps"]), 72)
        self.assertEqual(self.deck.count("PARM='/CLN/'"), 11)
        self.assertEqual(self.deck.count("PARM='/C/'"), 11)
        self.assertEqual(self.deck.count("DD DSN=&&HDRLIB,DISP=(OLD,PASS)"), 22)
        self.assertNotIn("BOOT.SOURCE", self.deck)
        self.assertNotIn("ENTRYOBJ DD", self.deck)
        for obj in R["SHARED"]:
            self.assertEqual(self.deck.count(f"DD DSN=&&{obj},DISP=(OLD,PASS)\n"), 2)
        for link in ("LFOX", "LDIR"):
            self.assertIn(f"&&{link}(CBRCOMP)", self.deck)
            self.assertNotIn(f"*.{link}.SYSLMOD", self.deck)
        for old, new in [("*.HEXLINK.SYSLMOD", "*.LFOX.SYSLMOD"),
                         ("&&LDIR(CBRCOMP)", "PERM.LOAD(CBRCOMP)"),
                         ("OBJ(BCPLMEM)", "OBJ(BLIB)"),
                         ("PARM='/CLN/'", "PARM='/LN/'"),
                         ("//SYSLIN   DD DSN=&&ABCO", "//SYSLIN   DD DSN=&&DBCO"),
                         ("GLOBAL $( ABORT:112 $)", "GLOBAL $( ABORT:3 $)")]:
            with self.assertRaises(ValueError):
                R["audit"](self.deck.replace(old, new, 1))

    def test_frames(self):
        cards = checked("SYN", [150], True)
        self.assertEqual(R["frames"](cards, "SYN", True)["frames"][40]["words"], 16)
        for word in (0, 3, 65540, 0xAAAAAAAA):
            bad = list(cards)
            bad[2] = bad[2][:16] + word.to_bytes(4, "big") + bad[2][20:]
            with self.assertRaises(ValueError):
                R["frames"](bad, "SYN", True)

    def test_campaign_report(self):
        report, receipt = evidence(self.plan)
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            folder = Path(tmp)
            R["judge"](R["JOB"], self.plan, report, receipt, folder)
            self.assertEqual(len(list(folder.glob("*/*.obj"))), 24)
            self.assertEqual(len(list(folder.glob("*/inventory.json"))), 2)
            for old, new in [("00000C BCPLMAIN BCPLMAIN", "00000C BCPLMAIN $UNRESOLVED"),
                             ("@@STEP LDIR@@", ""), ("CODE = 0", "CODE = 8"),
                             ("CBR5 A 1", "CBR5 A 2"), ("ENTRY ADDRESS", "NO ENTRY")]:
                with self.assertRaises(ValueError):
                    R["judge"](R["JOB"], self.plan, report.replace(old, new, 1), receipt, folder)
            for old in ("ASAPT PROG RC=0000", "Highest severity:   0"):
                with self.assertRaises(ValueError):
                    R["judge"](R["JOB"], self.plan, report, receipt.replace(old, ""), folder)
