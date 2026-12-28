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


def fixture(v1=True, v2=True, v3=True, load=True, v45=True):
    text = RUN["tape_copy"]()
    shown = lambda v, *names: TAPE.tailor(text, *names) if v else text
    return report(D0=text if load else text[:200], E1="TSO\n", D1=shown(v1, "RELA", "RELB"), E2="TSO\n",
                  D2=shown(v2, "RELAHLQ1", "RELBSITE"), E3="TSO\n", D3=shown(v3, "RELA", "RELB"),
                  E4="TSO\n", D4=shown(v45, "RELA", "RELB"), E5="TSO\n", D5=shown(v45, "RELAHLQ1", "RELBSITE"))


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
        self.assertEqual([f"./ ADD NAME=T{i}" for i in range(6)],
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
        result = self.judge(fixture(v1=False, v3=False, v45=False))
        self.assertEqual("MATCH", result["variants"]["V2"]["status"])
        self.assertNotEqual("MATCH", result["variants"]["V1"]["status"])
        self.assertGreater(result["variants"]["V1"]["tokens_left"], 0)

    def test_no_tailoring_fails(self):
        with self.assertRaisesRegex(ValueError, "no TSO EDIT variant"):
            self.judge(fixture(False, False, False, v45=False))

    def test_unfaithful_load_fails(self):
        with self.assertRaisesRegex(ValueError, "load is not trustworthy"):
            self.judge(fixture(load=False))

    def test_a_changed_record_is_partial_not_match(self):
        text = RUN["tape_copy"]()
        wrong = TAPE.tailor(text, "RELA", "RELB").replace("RELA.BCPL", "RELX.BCPL", 1)
        result = self.judge(report(D0=text, D1=wrong, D2="", D3="", D4="", D5=""), refused=True)
        self.assertEqual("PARTIAL", result["variants"]["V1"]["status"])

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
