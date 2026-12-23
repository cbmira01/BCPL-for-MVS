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


if __name__ == "__main__":
    unittest.main()
