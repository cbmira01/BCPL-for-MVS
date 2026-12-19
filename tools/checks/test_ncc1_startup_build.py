"""Host-only tests for NCC.1 build-only panel and binary extent validation."""
from pathlib import Path
import runpy
import json
import tempfile
from unittest.mock import patch
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/checks/run-ncc1-startup-build"))


def card(tag, body=b"", address=0, esdid=1):
    row = bytearray(b"\x40" * 80)
    row[:4] = b"\x02" + tag.encode("cp037")
    row[5:8] = address.to_bytes(3, "big")
    row[10:12] = len(body).to_bytes(2, "big")
    row[14:16] = esdid.to_bytes(2, "big")
    row[16:16+len(body)] = body
    return bytes(row)


def sd(name, size):
    return name.ljust(8).encode("cp037") + b"\0\0\0\0\x40" + size.to_bytes(3, "big")


def fixture(end=64, size=64, offset=4, target=40, relocation=True):
    image = bytearray(64)
    image[:10] = bytes.fromhex("90ECD00C5840F00C07F4")
    image[10:12] = end.to_bytes(2, "big")
    image[48:52] = (400).to_bytes(4, "big")
    image[56:60] = offset.to_bytes(4, "big", signed=True)
    image[60:64] = target.to_bytes(4, "big")
    # Local four-byte relocation of the final export address.
    cards = [card("ESD", sd("NCCFIRST", size)),
             card("TXT", image[:48]), card("TXT", image[48:], address=48)]
    if relocation:
        cards.append(card("RLD", b"\0\1\0\1\x0c\0\0\x3c"))
    cards.append(card("END"))
    return cards


class StartupBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = RUN["build_plans"](RUN["NCC"]["CORE"]["load_config"]())

    def test_build_only_all_nine(self):
        self.assertEqual(len(self.plans), 9)
        for name, (deck, plan) in self.plans.items():
            self.assertNotRegex(deck, r"(?m)^//R\w+ +EXEC ")
            self.assertNotIn("EXEC PGM=*.L", deck)
            self.assertEqual(len(plan["steps"]), len(set(plan["steps"])))
            self.assertEqual(len(plan["dumps"]), len(re.findall(r"^//HEX[A-Z] +EXEC ", deck, re.M)))
            self.assertTrue(all(deck.index(f"//HEX{arm}") < deck.index(f"@@STEP {plan['links'][0][0]}@@")
                                for arm, _, _ in plan["dumps"]))
            self.assertTrue(all(line.endswith("DISP=SHR") for line in deck.splitlines()
                                if line.startswith("//") and "DSN=" in line and "&&" not in line))
            self.assertIn("PASSWORD=REDACTED", deck)
        self.assertEqual(len(self.plans["NCC1POS"][1]["links"]), 6)
        self.assertEqual(self.plans["NCC1MISS"][1]["exception"]["LBAD"]["unresolved"], "NCCMISS")

    def test_real_binary_prefix_and_trailer_contract(self):
        check = RUN["object_section"]
        self.assertEqual(check(fixture(), "NCCFIRST", compiler=True), (64, 64, [1]))
        for cards in (fixture(end=72), fixture(end=60), fixture(size=56),
                      fixture(offset=-4), fixture(target=48), fixture(relocation=False)):
            with self.subTest(cards=cards[-2].hex()[:24]):
                with self.assertRaises(ValueError):
                    check(cards, "NCCFIRST", compiler=True)

    def test_job525_export_above_reference_maximum(self):
        # Reconstruct the observed trailer, with synthetic code bytes.
        cards = fixture(end=80, size=80)
        cards[0] = card("ESD", sd("NCCOTHER", 80))
        check = RUN["object_section"]
        for slot in (150, 699, 700):
            tail = bytearray(32)
            tail[16:20] = (4*100).to_bytes(4, "big")
            tail[24:28] = (4*slot).to_bytes(4, "big")
            tail[28:32] = (52).to_bytes(4, "big")
            cards[2] = card("TXT", tail, address=48)
            cards[3] = card("RLD", bytes([0, 1, 0, 1, 12, 0, 0, 76]))
            if slot == 700:
                with self.assertRaises(ValueError):
                    check(cards, "NCCOTHER", compiler=True)
            else:
                self.assertEqual(check(cards, "NCCOTHER", compiler=True), (80, 80, [slot]))
        asm = (ROOT / "core-runtime/asm/bcplsect.asm").read_text()
        self.assertEqual(asm.count("CL    1,=F'2796'"), 2)
        self.assertNotIn("SCMAX", asm)

    def test_synthetic_malformed_only_accepted_as_fixture(self):
        cards = fixture(offset=-4)
        cards[0] = card("ESD", sd("BADSEC", 64))
        self.assertEqual(RUN["object_section"](cards, "BADSEC", bad_offset=-4),
                         (64, 64, None))
        with self.assertRaises(ValueError):
            RUN["object_section"](cards, "BADSEC", bad_offset=600)

    def test_global_gating_and_direct_compiler_dd_contract(self):
        for name, (deck, plan) in self.plans.items():
            # Every step must bypass after any previous nonzero RC, even
            # if its immediate producer was itself bypassed.
            steps = list(RUN["STEP"].finditer(deck))
            for index, match in enumerate(steps):
                block = deck[match.start():steps[index+1].start()
                             if index + 1 < len(steps) else len(deck)]
                self.assertIn("COND=(0,NE)", block, (name, match[1]))
                if match[1] in plan["compiler_steps"]:
                    self.assertNotRegex(block, r"(?m)^//CODE +DD")
                    self.assertIn("PARM='/'", block)
                    self.assertRegex(block, r"(?m)^//SYSGO +DD DSN=&&")
                    self.assertIn("DCB=(DSORG=PS,RECFM=FB,LRECL=80,BLKSIZE=800)", block)

    def test_tk5_four_identical_banners_are_one_occurrence(self):
        banner = ("****A  START  JOB  524  NCC1POS   NCC1 PRIVATE          ROOM"
                  "        5.39.39 PM 19 DEC 26  PRINTER1  SYS TK5R  JOB  524  START  A****")
        copied = "\n".join([banner]*4)
        unique = RUN["unique_start"]
        self.assertTrue(unique(copied, "524", "NCC1POS"))
        self.assertFalse(unique(copied + "\n" + banner.replace("5.39.39", "6.01.02"),
                                "524", "NCC1POS"))
        self.assertFalse(unique(copied, "525", "NCC1POS"))
        self.assertFalse(unique(copied, "524", "OTHER"))

    def test_submit_jcl_acknowledgement_contract(self):
        self.assertEqual(RUN["submitted_job"]("JOB 524\n"), "524")
        for text in ("524", "", "JOB 524\nJOB 525", "JOB 524 extra"):
            with self.assertRaises(ValueError):
                RUN["submitted_job"](text)

    def test_recovery_reuses_acknowledged_job_and_cursor(self):
        deck, plan = self.plans["NCC1POS"]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "review.jcl").write_text(deck)
            (folder / "plan.json").write_text(json.dumps(plan))
            (folder / "submission.log").write_text("JOB 524\nsubmitting example.jcl as NCC1POS\n")
            (folder / "printer.cursor").write_text("test cursor")
            # The recovery path calls capture only, never collect/submit.
            globals_ = RUN["resume_job"].__globals__
            with patch.dict(globals_, capture=lambda name, p, f, job:
                            self.assertEqual((name, f, job), ("NCC1POS", folder, "524")),
                            collect=lambda *a: self.fail("attempted resubmission")):
                RUN["resume_job"]("NCC1POS", deck, plan, folder)
            self.assertEqual((folder / "job.txt").read_text().strip(), "524")
            (folder / "submission.log").write_text("JOB 524\nJOB 525\n")
            with self.assertRaisesRegex(ValueError, "ambiguous"):
                RUN["recorded_job"](folder)

    def test_recovery_rejects_missing_cursor_or_changed_plan(self):
        deck, plan = self.plans["NCC1POS"]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "submission.log").write_text("JOB 524\n")
            with self.assertRaisesRegex(ValueError, "missing original printer cursor"):
                RUN["recorded_job"](folder)
            (folder / "review.jcl").write_text(deck + "different")
            with self.assertRaisesRegex(ValueError, "saved redacted JCL differs"):
                RUN["verify_saved_plan"](folder, deck, plan)

    def test_receipt_rejects_bad_build_before_artifacts(self):
        plan = self.plans["NCC1POS"][1]
        # A completed but bad build cannot be treated as accepted or run.
        receipt = "JOB 9999 NCC1POS\nJOB RESULT: SUCCESS\n" + "\n".join(
            f"{s} PGM RC={8 if s == 'CEMPTY' else 0:04}" for s in plan["steps"])
        with self.assertRaisesRegex(ValueError, "CEMPTY RC=8"):
            RUN["validate"]("NCC1POS", plan, "", receipt, Path("/nonexistent"))


if __name__ == "__main__":
    unittest.main()
