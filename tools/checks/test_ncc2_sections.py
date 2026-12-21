"""Offline two-section matrix and synthetic JES report checks."""
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

from test_ncc2_fb80 import deck

R = runpy.run_path(str(Path(__file__).with_name("run-ncc2-sections")))
E = R["E"]


def cards(dataset, need=True, export=600):
    helper = dataset[3] == "H"
    name = "NC2MATHX" if helper else "NC2CALLR"
    if dataset.startswith("SRC"):
        lines = [name+" CSECT", " EXTRN BCPLMAIN"]
        if not helper:
            lines.append(" EXTRN NC2MATHX")
        return "".join(line.ljust(80) for line in lines).encode("cp037")
    direct = dataset.endswith("D")
    raw = bytearray(deck(direct).replace("NCCEMPTY".encode("cp037"), name.encode("cp037")))
    if helper:
        raw[256:260] = (export * 4).to_bytes(4, "big")
    elif need:
        raw[11] = 48
        raw[48:64] = "NC2MATHX".encode("cp037") + bytes.fromhex("0200000040") + (
            bytes(3) if direct else b"@@@")
    return bytes(raw)


class Sections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        jobs = R["tasks"](R["N"]["CORE"]["load_config"](), "Z\n")
        cls.text, cls.spec = jobs["NC2SECTS"]

    def test_matrix(self):
        self.assertEqual(len(self.spec["steps"]), 84)
        self.assertEqual(len(set(self.spec["steps"])), 84)
        self.assertEqual(self.text.count("DSN=&&INNEW,DISP=(OLD,PASS)"), 16)
        self.assertNotIn("(RSTCOMP)", self.text)
        self.assertEqual(self.text.count('NEEDS "NC2MATHX"'), 4)
        self.assertEqual(self.text.count(" DC    A(NC2MATHX)"), 1)
        for k in E["KEYS"]:
            self.assertIn(f"//SYSLIN   DD DSN=&&OBJ{k},DISP=(OLD,PASS)\n"
                          f"//         DD DSN=&&OBJH{k},DISP=(OLD,PASS)\n", self.text)

    def check(self, **kw):
        receipt = "JOB RESULT: SUCCESS\nStatements flagged: 0\nHighest severity: 0\n"
        receipt += "".join(f"{s} TEST RC=0000\n" for s in self.spec["steps"])
        rc = "EXECUTION CYCLES = 10, CODE = 0\n"
        marks = E["MARKS"][:5] + ["H"+k for k in E["KEYS"]] + E["MARKS"][5:]
        parts = dict.fromkeys(marks, "")
        for k in E["KEYS"]:
            parm = "/" if k.endswith("D") else "/LN/"
            parts[k] = parts["H"+k] = rc if k.startswith("I") else (
                f"BCPL 5th Mar 81 Stacksize = 16384 Parm = {parm}\n"
                "COMPILATION SUCCESSFUL\n100 unused words of workspace(workspace size = 5000)\n")
            parts["APP"+k] = "NC2 SECTIONS PASS\n"
        for arm, _, dataset in self.spec["dumps"]:
            raw = cards(dataset, **kw)
            for i in range(0, len(raw), 40):
                parts["DUMPS"] += f"CBR5 {arm} {1+i//40%2} {raw[i:i+40].hex().upper()}\n"
        report = rc * 12 + "".join(f"@@STEP {k}@@\n{v}" for k, v in parts.items())
        mapped = dict.fromkeys(("NC2CALLR", "NC2MATHX"), ("0", 120))
        with tempfile.TemporaryDirectory() as tmp, patch("builtins.print"), \
                patch.dict(E["R"], {"link_map": lambda *_: {}}), \
                patch.dict(E["B"]["MAP"], {"parse_map": lambda _: (mapped, {}, [])}):
            R["judge"]("NC2SECTS", self.spec, report, receipt, Path(tmp))
            self.assertEqual(len(list(Path(tmp).rglob("*.json"))), 8)

    def test_judge(self):
        self.check()

    def test_missing_dependency(self):
        with self.assertRaisesRegex(ValueError, "inventory"):
            self.check(need=False)

    def test_wrong_export(self):
        with self.assertRaisesRegex(ValueError, "exports"):
            self.check(export=601)
