"""CPU-only tests of the NCC.4 round A job plan. No MVS or JES."""
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from test_ncc2_fb80 import deck as synthetic_deck, card

R = runpy.run_path(str(Path(__file__).with_name("run-ncc4-generation")))
B, N = R["B"], R["N"]


class Plan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deck, cls.plan = R["tasks"](N["CORE"]["load_config"](), "Z\n")[R["JOB"]]

    def test_step_inventory(self):
        steps = B["STEP"].findall(self.deck)
        self.assertEqual(len(steps), len(set(steps)))
        self.assertLessEqual(len(steps), 255)
        self.assertEqual(steps, self.plan["steps"])

    def test_cards_and_secrets(self):
        self.assertTrue(self.deck.isascii())
        self.assertEqual(self.deck.count("PASSWORD=REDACTED"), 1)
        for row in self.deck.splitlines():
            self.assertLessEqual(len(row), 71 if row.startswith("//") else 80, row)

    def test_private_only(self):
        for row in self.deck.splitlines():
            if row.startswith("//") and "DSN=" in row:
                self.assertTrue("&&" in row or "DISP=SHR" in row, row)
        self.assertNotIn("DISP=(NEW,CATLG", self.deck)

    def test_stage_programs(self):
        progs = re.findall(r"^//\w+ +EXEC PGM=([^,\n]+)", self.deck, re.M)
        self.assertEqual(progs.count("*.LCOMP.SYSLMOD"), 22)
        self.assertEqual(progs.count("*.L1T.SYSLMOD"), 22)
        self.assertEqual(progs.count("IEBCOMPR"), 33)

    def test_g2_runs_only_after_g1_link(self):
        self.assertLess(self.deck.index("//L1T "), self.deck.index("PGM=*.L1T.SYSLMOD"))
        self.assertLess(self.deck.index("PGM=*.LCOMP.SYSLMOD"), self.deck.index("//L1T "))

    def test_both_links_use_g1_objects_in_seed_order(self):
        for name, prefix in (("L1T", "H1T"), ("L1D", "G1D")):
            block = self.deck.split(f"//{name} ", 1)[1].split("//SYSPRINT", 1)[0]
            objs = re.findall(r"DD DSN=&&(\w+),DISP=\(OLD,PASS\)", block)
            self.assertTrue(all(o.startswith(prefix) for o in objs[:11]), objs)
            self.assertEqual([o[3:5] for o in objs[:11]],
                             [R["KEY"][u] for u in R["UNITS"]])

    def test_compare_program_name(self):
        # S806 in JOB 691: IEBCOMP does not exist. The utility is IEBCOMPR.
        self.assertNotRegex(self.deck, r"PGM=IEBCOMP\b")
        self.assertIn("EXEC PGM=IEBCOMPR\n", self.deck)

    def test_dump_arms_fit(self):
        self.assertEqual(len(self.plan["dumps"]), 22)
        self.assertLessEqual(len(self.plan["dumps"]), len(B["ARMS"]))


def planted(direct=True):
    """Real-shaped FB80 object deck with GLOBWORD written at section offset 20."""
    raw = bytearray(synthetic_deck(direct))
    for i in range(0, len(raw), 80):
        if raw[i + 1:i + 4] == "TXT".encode("cp037"):
            raw[i + 16 + 20:i + 16 + 24] = R["GLOBWORD"]
            break
    return bytes(raw)


class DecodePath(unittest.TestCase):
    """The round A crash (Section.data is a dict) passed the plan tests. These use decoded decks."""

    def test_image_and_hits(self):
        raw = planted()
        image = R["image_of"](R["decode"](raw)[0])
        self.assertEqual(len(image), R["decode"](raw)[0].length)
        self.assertEqual(R["globword_hits"](raw), [20])
        self.assertEqual(R["globword_hits"](synthetic_deck(True)), [])

    def saved(self, root, differing=False):
        plan = R["tasks"](N["CORE"]["load_config"](), "Z\n")[R["JOB"]][1]
        folder, old = root / "NC4GEN", root / "old"
        folder.mkdir()
        (folder / "jes.report").write_text("".join(f"@@STEP {m}@@\n" for m in R["MARKS"]))
        jobs = {"BC": ("NC2FRONT", "BCPL"), "SY": ("NC2FRONT", "SYN"), "LX": ("NC2FRONT", "LEX"),
                "TA": ("NC2TRANS", "TRNA"), "TB": ("NC2TRANS", "TRNB"), "CA": ("NC2TRANS", "CGA"),
                "CB": ("NC2GEN", "CGB"), "CC": ("NC2GEN", "CGC"), "CD": ("NC2GEN", "CGD"),
                "CE": ("NC2LIB", "CGE"), "BL": ("NC2LIB", "COMPBLIB")}
        for job, unit in jobs.values():
            (old / job / unit).mkdir(parents=True)
            (old / job / unit / "OBJND").write_bytes(planted())
            (old / job / unit / "OBJNT").write_bytes(planted(False))
        if differing:
            (old / "NC2FRONT" / "SYN" / "OBJND").write_bytes(synthetic_deck(True))
        return plan, folder, old

    def run_inspect(self, differing):
        with tempfile.TemporaryDirectory() as tmp:
            plan, folder, old = self.saved(Path(tmp), differing)
            decks = {arm: (planted(a[2] == "D")) for arm, _, a in plan["dumps"]}

            def fake(report, arm):
                return [decks[arm][i:i + 80] for i in range(0, len(decks[arm]), 80)]
            out = StringIO()
            with patch.dict(R["B"]["OBJ"], {"cards_from_report": fake}), \
                    patch.dict(R["E"]["A"], {"segments": lambda report: {"DUMPS": ""}}), \
                    redirect_stdout(out):
                blocking = R["inspect"](folder, old)
            return blocking, out.getvalue()

    def test_inspect_clean(self):
        blocking, out = self.run_inspect(False)
        self.assertEqual(blocking, 0, out)
        self.assertIn("decks decoded 22 of 22", out)
        self.assertIn("GLOBWORD C7D3F000 in G2DBCO: ['0x14']", out)

    def test_inspect_flags_direct_difference(self):
        blocking, out = self.run_inspect(True)
        self.assertEqual(blocking, 1, out)
        self.assertIn("BLOCKING", out)


# Text copied from the saved JOB 693 report (KLSD, then the start of KLTD).
KLSD = """
                                               COMPARE UTILITY                                   PAGE 0001


 COMPARE TYPORG=PO
IEB221I    RECORDS ARE NOT EQUAL
    DDNAME = SYSUT1    MEMBER NAME = CBRCOMP
    PHYSICAL RECORD NUMBER = 00000008  LOGICAL RECORD NUMBER WITHIN PHYSICAL RECORD = 00000001
801502F5F7F5F2E2C3F1F0F440030826357F0211103F
    DDNAME = SYSUT2    MEMBER NAME = CBRCOMP
    PHYSICAL RECORD NUMBER = 00000008  LOGICAL RECORD NUMBER WITHIN PHYSICAL RECORD = 00000001
801502F5F7F5F2E2C3F1F0F440030826357F0211109F
    END OF JOB-TOTAL NUMBER OF RECORDS COMPARED = 00000032
"""
KLTD = """
                                               COMPARE UTILITY                                   PAGE 0001


 COMPARE TYPORG=PO
IEB255I CORRESPONDING RECORD LENGTH ARE NOT EQUAL
    DDNAME = SYSUT1    MEMBER NAME = CBRCOMP
    PHYSICAL RECORD NUMBER = 00000009  LOGICAL RECORD NUMBER WITHIN PHYSICAL RECORD = 00000001
804E8400010003000400050006000700080009000A000B000C000D001000140002003D804800F5F7F4F1E2C3F1F0F340020126357F004A004C004000
41805100F5F7F4F1E2C3F1F0F340020126351F
    DDNAME = SYSUT2    MEMBER NAME = CBRCOMP
    PHYSICAL RECORD NUMBER = 00000009  LOGICAL RECORD NUMBER WITHIN PHYSICAL RECORD = 00000001
803884000D001000140002003D804800F5F7F4F1E2C3F1F0F340020126357F004A004C00400041805100F5F7F4F1E2C3F1F0F340020126351F
IEB221I    RECORDS ARE NOT EQUAL
    DDNAME = SYSUT1    MEMBER NAME = CBRCOMP
    PHYSICAL RECORD NUMBER = 00000011  LOGICAL RECORD NUMBER WITHIN PHYSICAL RECORD = 00000001
90ECD00C584F000C07F41B7800017D280B4040F2F3
    DDNAME = SYSUT2    MEMBER NAME = CBRCOMP
    PHYSICAL RECORD NUMBER = 00000011  LOGICAL RECORD NUMBER WITHIN PHYSICAL RECORD = 00000001
90ECD00C584F000C07F41B7800017D280B4040F2F4
    END OF JOB-TOTAL NUMBER OF RECORDS COMPARED = 00000032
"""


class LoadCompare(unittest.TestCase):
    """Parsing of the real JOB 693 compare output and the owner-approved IDR time exception."""

    def test_klsd_is_only_the_link_time(self):
        (block,) = R["compare_blocks"](KLSD)
        self.assertEqual(block["total"], 32)
        self.assertEqual(len(block["diffs"]), 1)
        self.assertTrue(R["only_link_time"](block))

    def test_klsd_with_another_changed_byte_fails(self):
        (block,) = R["compare_blocks"](KLSD.replace("0826357F0211109F", "0826357E0211109F"))
        self.assertFalse(R["only_link_time"](block))

    def test_text_difference_is_not_excused(self):
        (block,) = R["compare_blocks"](KLTD)
        self.assertEqual([d["kind"] for d in block["diffs"]], ["IEB255I", "IEB221I"])
        self.assertFalse(R["only_link_time"](block))

    def test_two_unequal_records_fail_even_if_both_are_idr(self):
        two = KLSD.replace("END OF JOB", KLSD.split("COMPARE TYPORG=PO", 1)[1].split("END OF JOB")[0] + "END OF JOB", 1)
        (block,) = R["compare_blocks"](two)
        self.assertEqual(len(block["diffs"]), 2)
        self.assertFalse(R["only_link_time"](block))

    def test_loaddiff_lists_differing_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "jes.report").write_text("noise\n@@STEP LOAD@@\n" + KLSD + KLSD + KLSD + KLTD)
            out = StringIO()
            with redirect_stdout(out):
                R["loaddiff"](tmp)
            text = out.getvalue()
        self.assertIn("LOADDIFF KLSD record 8 IEB221I: 22 bytes, 1 differ at", text)
        self.assertIn("IDR time bytes only", text)
        self.assertIn("LOADDIFF KLTD record 9 IEB255I: lengths", text)

    def test_xb_swap_classifies_same_address_register_roles(self):
        # L 4,12(15) with B2=15 versus X2=15 (JOB 694 KLTD), LA 7,7(2) and LA 7,0(2)(7)
        for before, after in (("584F000C", "5840F00C"), ("41720710", "41702710"), ("41710000", "41701000")):
            diff, swaps, loose = R["classify"](before, after)
            self.assertEqual((len(diff), swaps, loose), (2, [1], []))
        for before, after in (("584F000C", "5841F00C"), ("584F000C", "5840F00D"), ("584F000C", "4840F00C"),
                              ("584F000C", "584000FC"), ("1F4F000C", "1F40F00C")):
            self.assertEqual(R["classify"](before, after)[1], [], (before, after))

    def test_block_labels_follow_the_number_of_compares(self):
        self.assertEqual(R["block_labels"](3), ("KLSD", "KL12", "KLTD"))
        self.assertEqual(R["block_labels"](4)[2], "KLDD")
        with self.assertRaises(ValueError):
            R["block_labels"](2)

    def test_blocks_split_per_step(self):
        blocks = R["compare_blocks"](KLSD + KLSD + KLTD)
        self.assertEqual(len(blocks), 3)


if __name__ == "__main__":
    unittest.main()
