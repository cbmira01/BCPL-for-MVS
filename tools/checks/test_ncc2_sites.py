"""Independent NCC.2 site fixtures and synthetic generation reports."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from unittest.mock import patch

from ncc2_compare import Relocation
from ncc2_fb80 import decode
from test_ncc2_fb80 import card, deck

R = runpy.run_path(str(Path(__file__).with_name("run-ncc2-sites")))


def sample(mode, direct=False):
    raw = deck(direct)
    esd = bytearray(raw[:80])
    esd[16:24] = "NC2VISIT".encode("cp037")
    esd[29:32] = bytes([0, 0, 240])
    data = bytearray(240)
    data[:16] = raw[96:112]
    data[11] = 240
    lines = ["NC2VISIT CSECT"]
    for i, proc in enumerate(("START", "NOTRIP", "PARITY", "NESTED", "EARLY")):
        pos = 52+32*i
        data[pos-8:pos] = bytes([7])+proc.ljust(7).encode("cp037")
        data[pos:pos+4] = bytes.fromhex("9046f000")
        lines += [f"L{i+1} EQU * ENTRY TO {proc}", "STM 4,6,0(15)"]
        if mode:
            service = 80 if mode == "CP" else 20
            data[pos+4:pos+8] = bytes([69, 235, 0, service])
            lines += [f"BAL 14,{service}(11)", "DC F'0'"]
            if mode == "CP":
                data[pos+15] = 64
                lines.append("DC F'64'")
    if mode:
        data[196:200] = bytes.fromhex("45eb0014")
        lines += ["BAL 14,20(11)", "DC F'0'"]
    data[-8:] = bytes.fromhex("0000000400000034")
    txt = b"".join(card("TXT", data[i:i+56], 1, i) for i in range(0, 240, 56))
    rld = card("RLD", bytes.fromhex("000200010c00000c000100010c0000ec"))
    return bytes(esd)+txt+rld+card("END"), lines


class Sites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text, cls.spec = R["tasks"](R["N"]["CORE"]["load_config"](), "Z\n")["NC2SITES"]

    def test_generation_only(self):
        self.assertEqual(len(self.spec["steps"]), 86)
        self.assertEqual(len(set(d[2] for d in self.spec["dumps"])), 18)
        self.assertNotIn("LAPP", self.text)
        self.assertNotIn(" ENTRY NC2VISIT", self.text)
        self.assertEqual(self.text.count('SECTION "NC2VISIT"'), 12)
        actual = re.findall(r"^//GEN([ABC][IN][TD]) +EXEC .*\n// +PARM='([^']+)'", self.text, re.M)
        self.assertEqual(actual, [(p+k, t if k[1]=="T" else d)
                                  for p, t, d in (("A","/LN/","/"), ("B","/PLN/","/P/"),
                                                  ("C","/CPLN/","/CP/"))
                                  for k in ("IT","ID","NT","ND")])

    def test_sites(self):
        for mode in ("", "P", "CP"):
            obj, lines = sample(mode)
            sites = R["scan"](decode(obj)[0], lines, mode)
            self.assertEqual([s["counter"] for s in sites], [60,92,124,156,188,200] if mode else [])
            if mode:
                self.assertEqual([s["kind"] for s in sites], ["entry"]*5+["site"])

    def test_reject_drift(self):
        obj, lines = sample("CP")
        sec = decode(obj)[0]
        for off in (56, 63, 67, 196, 203):
            sec.data[off] ^= 1
            with self.assertRaises(ValueError):
                R["scan"](sec, lines, "CP")
            sec.data[off] ^= 1
        for bad in (lines[:-2], lines[:-1], lines+lines[-2:]):
            with self.assertRaises(ValueError):
                R["scan"](sec, bad, "CP")
        sec.relocations += (Relocation(200, "NC2VISIT", 4, 1),)
        with self.assertRaises(ValueError):
            R["scan"](sec, lines, "CP")

    def test_report(self):
        rc = "EXECUTION CYCLES = 10, CODE = 0\n"
        receipt = "JOB RESULT: SUCCESS\nStatements flagged: 0\nHighest severity: 0\n"
        receipt += "".join(f"{s} TEST RC=0000\n" for s in self.spec["steps"])
        parts = dict.fromkeys(self.spec["marks"], "")
        for p, opts in zip("ABC", (("/LN/","/"),("/PLN/","/P/"),("/CPLN/","/CP/"))):
            for k in ("IT","ID","NT","ND"):
                parts[p+k] = rc if k[0]=="I" else (
                    f"BCPL 5th Mar 81 Stacksize = 16448 Parm = {opts[k[1]=='D']}\n"
                    "COMPILATION SUCCESSFUL\n90 unused words of workspace(workspace size = 13448)\n")
        for arm, _, key in self.spec["dumps"]:
            obj, lines = sample(R["MODES"][key[3]], key.endswith("D"))
            data = obj if key.startswith("OBJ") else "".join(s.ljust(80) for s in lines).encode("cp037")
            for i in range(0, len(data), 40):
                parts["DUMPS"] += f"CBR5 {arm} {1+i//40%2} {data[i:i+40].hex().upper()}\n"
        report = rc*11 + "".join(f"@@STEP {k}@@\n{v}" for k, v in parts.items())
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()), \
                patch.dict(R["E"]["R"], {"link_map": lambda *_: {}}):
            folder = Path(tmp)
            R["judge"]("NC2SITES", self.spec, report, receipt, folder)
            for name in ("OFF", "P", "CP"):
                self.assertEqual(len(json.loads((folder/name/"sites.json").read_text())), 0 if name=="OFF" else 6)
                self.assertEqual(len(list((folder/name).glob("*-*.json"))), 4)
            with self.assertRaisesRegex(ValueError, "diagnostics"):
                R["judge"]("NC2SITES", self.spec, report.replace("/CP/", "/P/"), receipt, folder)
