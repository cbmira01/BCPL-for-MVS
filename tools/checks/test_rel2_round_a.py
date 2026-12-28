"""Host-only tests for the REL.2 round A probe: deck shape, judge outcomes, gates and replay."""
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/checks/run-rel2-round-a"))
TAPE = RUN["tape_jcl"]


def report(**dumps):
    return "".join(f"@@RL2 {k}@@\n{v}" for k, v in dumps.items())


NAMES = {"D1": ("RELA", "RELB"), "D2": ("RELA", "RELB"), "D3": ("RELAHLQ1", "RELBSITE"), "D4": ("A", "B")}


def fixture(good=("D1", "D2", "D3", "D4"), load=True, trailer=False):
    text = RUN["tape_copy"]()
    dumps = {"D0": ("\n" + text) if load else text[:200]}  # IEBGENER prints a blank record first
    for key, names in NAMES.items():
        dumps["E" + key[1]] = "TSO\n"
        dumps[key] = ("\n" + TAPE.tailor(text, *names)) if key in good else "\n" + text
    dumps["END"] = "JOB TRAILER\n" * 28 if trailer else ""
    return report(**dumps)


class RoundA(unittest.TestCase):
    def judge(self, text, refused=False):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            if refused:
                with self.assertRaises(ValueError):
                    RUN["judge"]("RL2PRB", {}, text, "", folder)
            else:
                RUN["judge"]("RL2PRB", {}, text, "", folder)
            return __import__("json").loads((folder / "result.json").read_text())

    def test_decks_fit_the_card(self):
        for name, (deck, plan) in RUN["jobs"](RUN["NCC"]["CORE"]["load_config"]()).items():
            RUN["check_deck"](name, deck)
            self.assertTrue(plan["steps"])

    def test_exactly_three_members_plus_original_are_loaded(self):
        deck = RUN["jobs"](RUN["NCC"]["CORE"]["load_config"]())["RL2PRB"][0]
        self.assertEqual([f"./ ADD NAME=T{i}" for i in range(5)],
                         [l for l in deck.splitlines() if l.startswith("./ ADD")])
        self.assertIn("COND=EVEN", deck.split("//CLEAN")[1])
        self.assertNotIn("LIST=NO", deck)  # not an IEBUPDTE operand; round A's first run ended RC 4 and no member
        for step in ("MKD0", "DD0", "E1", "DD1", "E3"):  # no earlier failure may skip a later probe
            line = [l for l in deck.splitlines() if l.startswith("//" + step.ljust(8)) or l.startswith("//" + step + " ")][0]
            self.assertIn("COND=EVEN", line, step)

    def test_all_variants_match(self):
        result = self.judge(fixture())
        self.assertTrue(all(v["status"] == "MATCH" for v in result["variants"].values()))

    def test_one_matching_variant_is_enough(self):
        result = self.judge(fixture(good=("D2",)))
        self.assertEqual("MATCH", result["variants"]["V2"]["status"])
        self.assertEqual("PARTIAL", result["variants"]["V1"]["status"])
        self.assertGreater(result["variants"]["V1"]["tokens_left"], 0)

    def test_no_tailoring_fails(self):
        with self.assertRaisesRegex(ValueError, "no TSO EDIT variant"):
            self.judge(fixture(good=()))

    def test_unfaithful_load_fails(self):
        with self.assertRaisesRegex(ValueError, "load is not trustworthy"):
            self.judge(fixture(load=False))

    def test_second_change_on_one_line_only_is_not_credited(self):
        """JOB 5699 V1: the second CHANGE ran on the current line only. The first judge said 93/418 because it
        searched forward for each record; exact comparison names the real difference."""
        text = RUN["tape_copy"]()
        lines = TAPE.tailor(text, "RELA", "RELB").splitlines()
        raw = text.splitlines()
        last = max(i for i, l in enumerate(raw) if "@SITE@" in l)
        mixed = [(a if i == last else raw[i].replace("@HLQ@", "RELA")) if raw[i] != lines[i] else raw[i]
                 for i, a in enumerate(lines)]
        got = "\n" + "\n".join(mixed) + "\n"
        result = self.judge(report(D0="\n" + text, D1=got, D2="", D3="", D4=""), refused=True)
        v1 = result["variants"]["V1"]
        self.assertEqual("PARTIAL", v1["status"])
        self.assertEqual(27, v1["tokens_left"])
        self.assertEqual(418 - 27, v1["matched"])
        number, want, seen = v1["first_differences"][0]
        self.assertIn("RELB", want)
        self.assertIn("@SITE@", seen)
        self.assertEqual(number, min(i for i, l in enumerate(raw, 1) if "@SITE@" in l))

    def test_compare_is_exact_and_ignores_the_leading_blank_record(self):
        compare = RUN["compare"]
        self.assertEqual((3, 3, []), compare("a\nb\nc\n", "\na\nb\nc  \n"))
        equal, total, diffs = compare("a\nb\nc\n", "\nb\nc\n")
        self.assertEqual((0, 3), (equal, total))  # a shifted dump is not credited by forward search
        self.assertTrue(diffs)

    def test_every_change_is_preceded_by_top(self):
        for label, (_, _, _, commands) in RUN["VARIANTS"].items():
            for i, command in enumerate(commands):
                if command.startswith("CHANGE"):
                    self.assertEqual("TOP", commands[i - 1], label)

    def test_job_trailer_after_the_last_dump_is_not_counted(self):
        """Round A run 4: V4, the last dump, showed 446 records for 418 because the trailer ran into its segment."""
        result = self.judge(fixture(trailer=True))
        self.assertTrue(all(v["status"] == "MATCH" for v in result["variants"].values()))
        self.assertIn("MKEND", RUN["jobs"](RUN["NCC"]["CORE"]["load_config"]())["RL2PRB"][1]["steps"])

    def test_hlq_classifier(self):
        self.assertEqual("ICH408I", RUN["classify_hlq"]("ICH408I USER", "")[0])
        self.assertIsNone(RUN["classify_hlq"]("quiet", "")[0])

    def test_gate_refuses_a_dirty_checkout(self):
        class Got:
            returncode, stdout, stderr = 0, " M tools/x\n", ""
        with patch.dict(RUN["gate"].__globals__, {"EXECUTE": lambda cmd: Got()}):
            with self.assertRaises(ValueError):
                RUN["gate"]()

    def test_declined_confirmation_submits_nothing(self):
        argv = ["run-rel2-round-a", "--run"]
        with patch.dict(RUN["main"].__globals__, {"gate": lambda: None, "COLLECT": self.fail}), \
             patch("sys.argv", argv), patch("builtins.input", return_value="y"):
            self.assertEqual(1, RUN["main"]())

    def test_run_and_replay_end_to_end(self):
        """Real argument parsing; the bench calls are stubbed with a faithful report."""
        calls = []

        def collect(name, deck, plan, config, folder, judge=None, limit=8):
            calls.append((name, limit))
            folder.mkdir()
            good = fixture() if name == "RL2PRB" else "refused ICH408I"
            (folder / "jes.report").write_text(good)
            (folder / "jes.summary").write_text("")
            judge(name, plan, good, "  HLQ  X RC=0012" if name == "RL2PRH" else "", folder)

        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(RUN["main"].__globals__, {"gate": lambda: None, "COLLECT": collect}), \
                 patch("sys.argv", ["run-rel2-round-a", "--run", "--yes", "--out", tmp]):
                self.assertEqual(0, RUN["main"]())
            self.assertEqual([("RL2PRB", 16), ("RL2PRH", 16)], calls)
            [stamp] = list(Path(tmp).iterdir())
            probe = __import__("json").loads((stamp / "RL2PRH/result.json").read_text())
            self.assertFalse(probe["created"])
            self.assertEqual("ICH408I", probe["marker"])
            with patch("sys.argv", ["run-rel2-round-a", "--replay", str(stamp)]):
                self.assertEqual(0, RUN["main"]())


if __name__ == "__main__":
    unittest.main()
