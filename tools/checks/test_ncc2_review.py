"""Synthetic reconstruction of JOB 610's differing fields."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from ncc2_review import review, report_differences
from test_ncc2_fb80 import card


def sample(direct):
    esd = bytearray(card("ESD", bytes(32), 1))
    esd[32:41] = "BCPLMAIN".encode("cp037") + bytes([2])
    if not direct:
        esd[45:48] = b"@@@"
    rx = "5840f00c" if direct else "584f000c"
    text = card("TXT", bytes(4)+bytes.fromhex(rx), 1, 0)
    rld = ("000100010c00013c000100010c000164" if direct else
           "000100010d00013c0c000164") + "000200010c00000c"
    end = bytearray(card("END"))
    if not direct:
        end[32:52] = "15741SC103 020126355".encode("cp037")
    rows = [esd, text] + [card("TXT")] * 6 + [card("RLD", bytes.fromhex(rld)), end]
    prefix = "NC2S" if direct else "0000"
    return b"".join(row[:72]+f"{prefix}{i:04}".encode("cp037")
                    for i, row in enumerate(rows, 1))


class Review(unittest.TestCase):
    def test_storage(self):
        a, b = sample(False), sample(True)
        raw, counts, unknown = review("NC2STORE", a, b, True)
        self.assertEqual(len(raw), 81)
        self.assertEqual(unknown, [])
        self.assertEqual(counts, {"ER length": 3, "RX +05/+06": 2, "card ID": 40,
                                  "RLD packing": 17, "IFOX ID/date": 19})
        self.assertEqual(review("NC2STORE", a, b, False)[2], raw)

    def test_unexplained(self):
        a, b = sample(False), sample(True)
        for pos in (45, 72, 80+21, 8*80+31, 8*80+42, 9*80+32):
            with self.subTest(pos=pos):
                changed = b[:pos]+b"!"+b[pos+1:]
                self.assertTrue(review("NC2STORE", a, changed, True)[2])
        self.assertTrue(review("NC2STORE", a, b[:-1], True)[2])

    def test_artifacts_on_failure(self):
        a, b = sample(False), sample(True)
        files = dict(OBJIT=a, OBJNT=a, OBJID=b, OBJND=b[:-1]+b"!",
                     SRCIT=b"@"*80, SRCNT=b"!"*80)
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()) as out:
            self.assertTrue(report_differences("NC2STORE", files, Path(tmp)))
            self.assertEqual(len(list(Path(tmp).glob("*.json"))), 4)
            self.assertEqual(json.loads((Path(tmp)/"ID-ND.json").read_text()),
                             [[10, 80, "f0", "21"]])
            self.assertIn("1/1/0C/+000164", out.getvalue())
            self.assertIn("CODE record 1", out.getvalue())
            self.assertIn("R10 C80", out.getvalue())
