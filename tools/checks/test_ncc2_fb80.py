"""Synthetic binary fixtures and offline NC2EMPTY checks."""
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

import ncc2_fb80 as fb

RUN = runpy.run_path(str(Path(__file__).with_name("run-ncc2-empty")))


def card(tag, body=b"", key=None, offset=None):
    c = bytearray(b"@" * 80)
    c[:4] = b"\x02" + tag.encode("cp037")
    if body:
        c[10:12] = len(body).to_bytes(2, "big")
        c[16:16+len(body)] = body
    if key is not None:
        c[14:16] = key.to_bytes(2, "big")
    if offset is not None:
        c[5:8] = offset.to_bytes(3, "big")
    return bytes(c)


def deck(direct=False, sid=1, chunk=56):
    sd = "NCCEMPTY".encode("cp037") + bytes.fromhex("0000000040000078")
    er = "BCPLMAIN".encode("cp037") + bytes.fromhex("0200000040000000")
    image = bytearray(120)
    image[:12] = bytes.fromhex("90ecd00c584f000c07f40078")
    if direct:
        image[5:7] = bytes.fromhex("40f0")
    image[112:] = bytes.fromhex("0000000400000034")
    txt = b"".join(card("TXT", image[i:i+chunk], sid, i) for i in range(0, 120, chunk))
    rld = b"".join(ref.to_bytes(2, "big") + sid.to_bytes(2, "big") + bytes([12, 0, 0, off])
                   for ref, off in ((sid+1, 12), (sid, 116)))
    return card("ESD", sd + er, sid) + txt + card("RLD", rld) + card("END")


class DeckTests(unittest.TestCase):
    def test_packing_and_sequence(self):
        a = fb.empty(deck(), False)
        b = fb.empty(deck(sid=8, chunk=40)[:-8] + b"12345678", False)
        self.assertEqual(fb.compare(a, b, False), [])
        c = fb.empty(deck(True), True)
        self.assertEqual(len(fb.compare(a, c, True)), 4)
        with self.assertRaises(ValueError):
            fb.compare(a, c, False)

    def test_changed_byte(self):
        raw = bytearray(deck())
        raw[130] = 7
        with self.assertRaisesRegex(ValueError, "unexplained"):
            fb.compare(fb.empty(deck(), False), fb.empty(raw, False), True)

    def test_truncation_and_order(self):
        raw = deck()
        for bad in (b"", raw[:-1], raw[:-80], raw + raw[-80:], raw[80:], raw[:160]+raw[80:]):
            with self.subTest(length=len(bad)), self.assertRaises(ValueError):
                fb.decode(bad)

    def test_header_and_relocations(self):
        for i, value in ((0, 0), (11, 57), (24, 1), (95, 2), (337, 9),
                         (339, 2), (340, 0x4c), (348, 13), (415, 1)):
            raw = bytearray(deck())
            raw[i] = value
            with self.subTest(index=i), self.assertRaises(ValueError):
                fb.decode(raw)

    def test_end_and_compressed_rld(self):
        raw = bytearray(deck())
        raw[31] = 0
        raw[-80:] = card("END", key=1, offset=0)
        raw[-52:-48] = bytes.fromhex("00000078")
        raw[-160:-80] = card("RLD", bytes.fromhex("000200010f00000c08000010"))
        section, _ = fb.decode(raw)
        self.assertEqual(section.entry, 0)
        self.assertEqual([(r.sign, r.width) for r in section.relocations], [(-1, 4), (1, 3)])

    def test_wrong_reference(self):
        raw = bytearray(deck())
        raw[337] = 1
        with self.assertRaisesRegex(ValueError, "relocation"):
            fb.empty(raw, False)

    def test_replay_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / fb.OLD[0][0]
            path.mkdir(parents=True)
            (path / "NCCEMPTY.obj").write_bytes(deck())
            with self.assertRaisesRegex(ValueError, "599"):
                fb.replay(Path(tmp))

    def test_campaign(self):
        config = RUN["N"]["CORE"]["load_config"]()
        text, plan = RUN["prepare"](config)["NC2EMPTY"]
        self.assertEqual(len(plan["steps"]), 67)
        self.assertEqual(text.count("PGM=*.LCOMP.SYSLMOD"), 2)
        self.assertEqual(text.split("//MKIT ", 1)[1].count("PARM='/LN/',COND=(0,NE)"), 2)
        self.assertEqual(text.split("//MKIT ", 1)[1].count("PARM='/',COND=(0,NE)"), 2)
        for k in RUN["KEYS"]:
            self.assertEqual(text.count("&&OBJ"+k+","), 3)
            self.assertIn(f"PGM=*.LAPP{k}.SYSLMOD", text)

    def test_guard(self):
        def blocked():
            raise ValueError("missing retained evidence")
        with patch("os.chdir"), patch("os.umask"), patch.dict(RUN["B"], {"collect": None}):
            with patch("sys.argv", ["runner", "--run"]), self.assertRaisesRegex(ValueError, "missing retained"):
                RUN["P"]["panel"](RUN["prepare"], None, "test", "test-", "", before_run=blocked)

    def test_synthetic_report(self):
        config = RUN["N"]["CORE"]["load_config"]()
        _, plan = RUN["prepare"](config)["NC2EMPTY"]
        receipt = "JOB RESULT: SUCCESS\nStatements flagged: 0\nHighest severity: 0\n"
        receipt += "".join(f"{s} TEST RC=0000\n" for s in plan["steps"])
        rc = "EXECUTION CYCLES = 10, CODE = 0\n"
        parts = dict.fromkeys(RUN["MARKS"], "")
        for k in RUN["KEYS"]:
            parm = "/" if k.endswith("D") else "/LN/"
            parts[k] = rc if k.startswith("I") else (
                f"BCPL 5th Mar 81 Stacksize = 16384 Parm = {parm}\n"
                "COMPILATION SUCCESSFUL\n100 unused words of workspace(workspace size = 5000)\n")
            parts["APP"+k] = "NCC1 EMPTY TABLE PASS\n"
        for arm, _, dataset in plan["dumps"]:
            raw = b"@" * 80 if dataset.startswith("SRC") else deck(dataset.endswith("D"))
            for i in range(0, len(raw), 40):
                parts["DUMPS"] += f"CBR5 {arm} {1+i//40%2} {raw[i:i+40].hex().upper()}\n"
        report = rc * 12 + "".join(f"@@STEP {k}@@\n{v}" for k, v in parts.items())
        with patch("builtins.print"), tempfile.TemporaryDirectory() as tmp, patch.dict(RUN["R"], {"link_map": lambda *_: {}}), \
                patch.dict(RUN["B"]["MAP"], {"parse_map": lambda _: ({"NCCEMPTY": ("0", 120)}, {}, [])}):
            RUN["judge"]("NC2EMPTY", plan, report, receipt, Path(tmp))
            self.assertEqual(len(list(Path(tmp).glob("*.json"))), 4)
            self.assertEqual((Path(tmp) / "OBJND").read_bytes(), deck(True))
            with self.assertRaises(ValueError):
                RUN["judge"]("NC2EMPTY", plan, report, receipt.replace("RC=0000", "RC=0008"), Path(tmp))
