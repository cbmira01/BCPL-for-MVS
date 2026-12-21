"""Synthetic fragments only. No JES artifacts are embedded."""
from dataclasses import replace
import unittest

from ncc2_compare import Section, Relocation, differences


class Comparison(unittest.TestCase):
    def setUp(self):
        self.origins = {"NCCEMPTY": 0x10000, "BCPLMAIN": 0x20000}
        data = dict(enumerate(bytes.fromhex("584F000C"), 4))
        data.update(dict.fromkeys(range(12, 20), 0))
        data.update(enumerate(bytes.fromhex("00000034"), 116))
        self.a = Section("NCCEMPTY", 120, data, (
            Relocation(12, "BCPLMAIN", 4, 1), Relocation(116, "NCCEMPTY", 4, 1)))

    def test_encoding(self):
        b = replace(self.a, data={**self.a.data, 5: 0x40, 6: 0xf0})
        rows = differences(self.a, b, self.origins)
        self.assertEqual([(r[1], r[2]) for r in rows],
                         [(k, i) for k in ("TXT", "relocated") for i in (5, 6)])
        image = b.relocated(self.origins)
        for i, expected in [(12, "00020000"), (116, "00010034")]:
            self.assertEqual(bytes(image[j] for j in range(i, i+4)).hex(), expected)

    def test_changed_relocations(self):
        first, last = self.a.relocations
        for change in (dict(width=3), dict(sign=-1), dict(offset=16), dict(target="NCCEMPTY")):
            with self.subTest(change=change):
                b = replace(self.a, relocations=(replace(first, **change), last))
                self.assertIn("RLD", [r[1] for r in differences(self.a, b, self.origins)])

    def test_zero_is_defined(self):
        b = replace(self.a, data=self.a.data.copy())
        del b.data[17]
        self.assertIn(("NCCEMPTY", "TXT", 17, 0, None), differences(self.a, b, self.origins))

    def test_entry(self):
        self.assertTrue(differences(self.a, replace(self.a, entry=4), self.origins))

    def test_invalid(self):
        for change in (dict(offset=119), dict(offset=20), dict(target="UNKNOWN")):
            with self.assertRaises(ValueError):
                replace(self.a, relocations=(replace(self.a.relocations[0], **change),)).relocated(self.origins)

    def test_order(self):
        b = replace(self.a, relocations=self.a.relocations[::-1])
        self.assertEqual(differences(self.a, b, self.origins), [])
