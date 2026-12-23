"""CPU-only tests of the NCC.2 compiler matrix and raw comparisons."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from unittest.mock import patch

from test_ncc2_fb80 import card, deck
from ncc2_review import review

R = runpy.run_path(str(Path(__file__).with_name("run-ncc2-compiler")))


def module(unit, direct):
    name = "BLIB" if unit == "COMPBLIB" else unit
    raw = bytearray(deck(direct))
    raw[16:24] = name.ljust(8).encode("cp037")
    slots = [3, 76] if unit == "BLIB" else sorted(R["C"]["WITNESS"][name])
    for index, slot in enumerate(reversed(slots)):
        offset = 112 - index*8
        pos = 80*(1+offset//56)+16+offset%56
        raw[pos:pos+8] = (4*slot).to_bytes(4, "big")+bytes.fromhex("00000034")
        if index:
            raw[331] += 8
            raw[352:360] = bytes.fromhex("000100010c00006c")
    return bytes(raw)


def tail(direct):
    ids = bytes.fromhex("00010001")
    full = [ids+bytes([12, 0, 0, i*4]) for i in range(8)]
    if direct:
        bodies = [b"".join(full[:7]), full[7]]
    else:
        bodies = [ids+b"".join(bytes([13 if i < 7 else 12, 0, 0, i*4]) for i in range(8))]
    rows = [card("RLD", body) for body in bodies]+[card("END")]
    return b"".join(c[:72]+(f"SYN {i:04}" if direct else f"{i:08}").encode("cp037")
                    for i, c in enumerate(rows, 1))


class Compiler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs = R["tasks"](R["N"]["CORE"]["load_config"](), "Z\n", R["JOBS"])

    def test_plans(self):
        self.assertEqual(len(self.jobs), 4)
        for job, (text, spec) in self.jobs.items():
            self.assertEqual(len(spec["steps"]), 86)
            self.assertEqual(len({d[0] for d in spec["dumps"]}), 18)
            self.assertEqual(len({d[2] for d in spec["dumps"]}), 18)
            self.assertEqual(text.count("DSN=&&INNEW,DISP=(OLD,PASS)"), 17)
            self.assertEqual(text.count("//HEADERS  DD DSN=&&HDRLIB,"), 23)
            pairs = re.findall(r"^//GEN([ABC])([IN][TD]) +EXEC .*\n// +PARM='([^']+)'", text, re.M)
            self.assertEqual(len(pairs), 12)
            for slot, key, actual in pairs:
                opts = {"T": "/CLN/", "D": "/C/"}
                if job == "NC2LIB" and slot == "C":
                    opts = {"T": "/LN/", "D": "/"}
                prefix = "$128S$" if job != "NC2FRONT" and key[0] == "N" else ""
                self.assertEqual(actual, prefix + opts[key[1]])
            self.assertEqual(text.count("$128S$"), 0 if job == "NC2FRONT" else 6)
            self.assertEqual(text.count("*.LCOMP.SYSLMOD,REGION=1024K"), 6)
            self.assertEqual(text.count("GLOBAL $( ABORT:112 $)"), 5 if job == "NC2LIB" else 1)
            self.assertNotIn("(RSTCOMP)", text)
            self.assertNotIn("PGM=*.LAPP", text)
            for _, _, key in spec["dumps"]:
                self.assertIn("//CARDS    DD DSN=&&"+key+",DISP=(OLD,PASS)", text)

    def test_rld_card_boundary(self):
        a, b = tail(False), tail(True)
        raw, counts, unknown = review("SYN", a, b, True)
        self.assertEqual(unknown, [])
        self.assertEqual(counts["RLD repacking and shifted END"], len(raw))
        self.assertEqual(review("SYN", a, b, False)[2], raw)
        for pos in (5, 16, 20, 23, 72, 80+25, 160+15, 160+35, 239):
            bad = b[:pos]+b"!"+b[pos+1:]
            self.assertTrue(review("SYN", a, bad, True)[2], pos)

    def test_library_selection(self):
        for unit, other in (("BLIB", "COMPBLIB"), ("COMPBLIB", "BLIB")):
            files = {"OBJIT": module(other, False)}
            with self.assertRaisesRegex(ValueError, "exports"):
                R["verify"](unit, files, {"AIT": "EXECUTION CYCLES = 1, CODE = 0\n"}, "A")

    def test_inventory(self):
        exports = {k: sorted(v) for k, v in R["C"]["WITNESS"].items()}
        exports["COMPBLIB"] = exports["BLIB"]
        exports["BLIB"] = [3, 76]
        with redirect_stdout(StringIO()):
            R["inventory"](exports)
        exports["LEX"].append(150)
        with self.assertRaisesRegex(ValueError, "conflict"):
            R["inventory"](exports)

    def test_reports(self):
        for name, (_, plan) in self.jobs.items():
            stack, workspace = (16448, 13448) if name == "NC2FRONT" else (32832, 29832)
            receipt = "JOB RESULT: SUCCESS\nStatements flagged: 0\nHighest severity: 0\n"
            receipt += "".join(f"{s} TEST RC=0000\n" for s in plan["steps"])
            rc = "EXECUTION CYCLES = 10, CODE = 0\n"
            parts = dict.fromkeys(plan["marks"], "")
            units = dict(zip("ABC", R["JOBS"][name]))
            for prefix, unit in units.items():
                for k in R["KEYS"]:
                    parm = ("/" if k.endswith("D") else "/LN/") if unit == "BLIB" else (
                        "/C/" if k.endswith("D") else "/CLN/")
                    parts[prefix+k] = rc if k.startswith("I") else (
                        f"BCPL 5th Mar 81 Stacksize = {stack} Parm = {parm}\n"
                        f"COMPILATION SUCCESSFUL\n100 unused words of workspace(workspace size = {workspace})\n")
            for arm, _, key in plan["dumps"]:
                unit = units[key[3]]
                label = "BLIB" if unit == "COMPBLIB" else unit
                data = module(unit, key.endswith("D")) if key.startswith("OBJ") else (
                    label+" CSECT").ljust(80).encode("cp037")
                for i in range(0, len(data), 40):
                    parts["DUMPS"] += f"CBR5 {arm} {1+i//40%2} {data[i:i+40].hex().upper()}\n"
            report = rc*11 + "".join(f"@@STEP {k}@@\n{v}" for k, v in parts.items())
            with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()), \
                    patch.dict(R["E"]["R"], {"link_map": lambda *_: {}}):
                R["judge"](name, plan, report, receipt, Path(tmp))
                self.assertEqual(len(list(Path(tmp).glob("*/*.json"))), 12)
                with self.assertRaisesRegex(ValueError, "workspace"):
                    R["judge"](name, plan, report.replace("100 unused", "0 unused", 1), receipt, Path(tmp))

                for field in (f"Stacksize = {stack}", f"workspace size = {workspace}", "Parm = /CLN/"):
                    with self.subTest(job=name, field=field), self.assertRaises(ValueError):
                        R["judge"](name, plan, report.replace(field, field+"9", 1), receipt, Path(tmp))


class LibraryReplay(unittest.TestCase):
    def test_layouts(self):
        from ncc2_compare import Section, Relocation
        from ncc2_fb80 import compare

        for unit, first, old, new in (("BLIB", 0x4B0, 0xC8C, 0xC9E),
                                      ("COMPBLIB", 0x4CE, 0xCD2, 0xCE4)):
            for repaired, second in ((False, old), (True, new)):
                sections, cards = [], []
                for load, la in (("584F000C", "41720710"), ("5840F00C", "41702710")):
                    data = {}
                    raw = b""
                    for pos, code in ((4, load), (first, la), (second, la)):
                        body = bytes.fromhex(code)
                        data.update(enumerate(body, pos))
                        raw += card("TXT", body[:2], 1, pos) + card("TXT", body[2:], 1, pos+2)
                    sections.append(Section("BLIB", 7200, data, ()))
                    cards.append(raw)
                counts = review(unit, *cards, True, repaired=repaired)[1]
                self.assertEqual(counts[f"LA +{second:04X}"], 2)
                self.assertTrue(review(unit, *cards, True, repaired=not repaired)[2])
                self.assertEqual(len(compare(*sections, True, unit=unit, repaired=repaired)), 12)
                with self.assertRaises(ValueError):
                    compare(*sections, True, unit=unit, repaired=not repaired)
                with self.assertRaises(ValueError):
                    compare(*sections[::-1], True, unit=unit, repaired=repaired)
                for sec in sections:
                    sec.relocations = (Relocation(second+3, "BLIB", 1, 1),)
                with self.assertRaises(ValueError):
                    compare(*sections, True, unit=unit, repaired=repaired)
                for sec, code in zip(sections, ("41720710", "41702710")):
                    sec.relocations = ()
                    sec.data.update(enumerate(bytes.fromhex(code), old if repaired else new))
                with self.assertRaises(ValueError):
                    compare(*sections, True, unit=unit, repaired=repaired)

    def test_offline_only(self):
        fn = R["continuation"]
        for number in ("618", "627"):
            args = ["--replay-"+number, "a", "b", "c", "d"]
            with self.assertRaisesRegex(ValueError, "usage"):
                fn(args + ["--run"])
            with self.assertRaisesRegex(ValueError, "usage"):
                fn(args[:-1])
            with patch.dict(R["A"], candidate=lambda _: "Z\n"), patch.dict(
                    fn.__globals__, replay_saved=lambda n, *_: {n: True}):
                remaining, saved, flags = fn(args)
            self.assertEqual((remaining, flags), ([], []))
            self.assertEqual(list(saved), ["614", "616", "617", number])
