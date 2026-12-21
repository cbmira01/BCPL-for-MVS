"""Independent expected values and synthetic four-way application reports."""
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from unittest.mock import patch

import cbr6_hfp as h
from test_ncc2_fb80 import deck

R = runpy.run_path(str(Path(__file__).with_name("run-ncc2-apps")))


class Applications(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs = R["tasks"](R["N"]["CORE"]["load_config"](), "Z\n")

    def test_image_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "candidate.intcode"
            p.write_bytes(b"Z\n")
            with self.assertRaisesRegex(ValueError, "hash differs"):
                R["candidate"](p)

    def test_matrix(self):
        self.assertEqual(list(self.jobs), ["NC2WORDS", "NC2FLOAT"])
        for job, (text, spec) in self.jobs.items():
            self.assertEqual(len(spec["steps"]), 68)
            self.assertEqual(text.count(f'SECTION "{job}"'), 4)
            self.assertEqual(text.count(f" ENTRY {job}\n"), 4)
            self.assertEqual(text.count("//INTIN    DD DSN=&&INNEW,"), 14)
            self.assertNotIn("(RSTCOMP)", text)
            self.assertEqual(text.count("PGM=*.LCOMP.SYSLMOD"), 2)
            self.assertEqual(text.count("PGM=*.LAPP"), 4)

    def test_hfp(self):
        a, b, c = [h.readfloat(x)[1] for x in ("1.5", "0.5", "0.1")]
        words = [a, b, c, h.fadd(a, b), h.fsub(a, b), h.fmul(a, b),
                 h.fdiv(a, b), h.float_op(10)[0]]
        self.assertEqual(h.fix_op(a)[0], 1)
        source = self.jobs["NC2FLOAT"][0].split('SECTION "NC2FLOAT"')[1].split("Z8\n")[0]
        self.assertEqual(re.findall(r"#X([0-9A-F]{8})", source), [f"{w:08X}" for w in words])

    def test_packing(self):
        data = bytearray(bytes([5]) + "AB3CD".encode("cp037") + bytes(2))
        source = self.jobs["NC2WORDS"][0]
        for i in (0, 4):
            self.assertIn("#X" + data[i:i+4].hex().upper(), source)
        data[4] = "Z".encode("cp037")[0]
        self.assertIn("#X" + data[4:].hex().upper(), source)
        self.assertEqual("NC2 WORDS " + data[1:6].decode("cp037"), R["CASES"]["NC2WORDS"][1])

    def test_judge(self):
        e = R["E"]
        for name, (_, spec) in self.jobs.items():
            receipt = "JOB RESULT: SUCCESS\nStatements flagged: 0\nHighest severity: 0\n"
            receipt += "".join(f"{s} TEST RC=0000\n" for s in spec["steps"])
            rc = "EXECUTION CYCLES = 10, CODE = 0\n"
            parts = dict.fromkeys(e["MARKS"], "")
            for k in e["KEYS"]:
                parm = "/" if k.endswith("D") else "/LN/"
                parts[k] = rc if k.startswith("I") else (
                    f"BCPL 5th Mar 81 Stacksize = 16384 Parm = {parm}\n"
                    "COMPILATION SUCCESSFUL\n100 unused words of workspace(workspace size = 5000)\n")
                parts["APP"+k] = spec["marker"] + "\n"
            for arm, _, dataset in spec["dumps"]:
                raw = b"@" * 80 if dataset.startswith("SRC") else deck(dataset.endswith("D")).replace(
                    "NCCEMPTY".encode("cp037"), name.encode("cp037"))
                for i in range(0, len(raw), 40):
                    parts["DUMPS"] += f"CBR5 {arm} {1+i//40%2} {raw[i:i+40].hex().upper()}\n"
            report = rc * 12 + "".join(f"@@STEP {k}@@\n{v}" for k, v in parts.items())
            with tempfile.TemporaryDirectory() as tmp, patch("builtins.print"), \
                    patch.dict(e["R"], {"link_map": lambda *_: {}}), \
                    patch.dict(e["B"]["MAP"], {"parse_map": lambda _: ({name: ("0", 120)}, {}, [])}):
                R["judge"](name, spec, report, receipt, Path(tmp))
                with self.assertRaisesRegex(ValueError, "execution"):
                    R["judge"](name, spec, report.replace(spec["marker"], "wrong", 1), receipt, Path(tmp))
