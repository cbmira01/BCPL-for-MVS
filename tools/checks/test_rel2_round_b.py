"""Host-only tests for the REL.2 round B install-trial script: decks, datasets, judge and gating."""
from pathlib import Path
import json
import re
import runpy
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/checks/run-rel2-round-b"))
CONFIG = RUN["NCC"]["CORE"]["load_config"]()


def summary(plan, rc="0000"):
    return "JOB RESULT: SUCCESS\n" + "".join(f"  {s:<8} PGM      RC={rc}\n" for s in plan["steps"])


def report(hlq, site, members, skew=False):
    out = ""
    for n, member in enumerate(members, 1):
        text = RUN["reference"](member, hlq, site)
        if skew:  # the second CHANGE ran on one line only (round A run 3)
            text = text.replace(site, "@SITE@", text.count(site) - 1)
        out += f"@@RL2 D{n}@@\n\n{text}"
    return out + "@@RL2 END@@\nJOB TRAILER\n"


class RoundB(unittest.TestCase):
    def judge(self, label, hlq, site, members, **kw):
        built = RUN["jobs"](CONFIG)[f"RL2B{label}I"]
        with tempfile.TemporaryDirectory() as tmp:
            RUN["judge_install"](hlq, site, members)("x", built[1], report(hlq, site, members, **kw),
                                                     summary(built[1]), Path(tmp))
            return json.loads((Path(tmp) / "result.json").read_text())

    def test_decks_fit_and_remove_leftovers_first(self):
        for name, (deck, plan) in RUN["jobs"](CONFIG).items():
            RUN["check_deck"](name, deck)
            self.assertEqual(len(plan["steps"]), len(set(plan["steps"])), name)
        deck = RUN["jobs"](CONFIG)["RL2B2I"][0]
        self.assertLess(deck.index("(MOD,DELETE)"), deck.index("IEBCOPY"))
        self.assertNotIn("HERC02.RL2", deck)

    def test_the_five_datasets_are_exactly_what_the_three_bodies_name(self):
        named = set()
        for member in ("NCCRT", "NCCAPP", "NCCREB"):
            named |= set(re.findall(r"@HLQ@\.BCPL\.@SITE@\.([A-Z0-9.]+?)(?=[(,\s)']|$)", RUN["tape_body"](member)))
        self.assertEqual(named, {s for s, _ in RUN["DATASETS"]})

    def test_source_datasets_are_the_managed_ones(self):
        deck = RUN["jobs"](CONFIG)["RL2B1I"][0]
        for suffix, _ in RUN["DATASETS"]:
            self.assertIn(f"DSN=HERC02.BCPL.{suffix},DISP=SHR", deck)
            self.assertIn(f"DSN=RELA.BCPL.TRYA.{suffix},", deck)
        self.assertIn("RECFM=U,BLKSIZE=6144", deck)
        self.assertNotIn("RECFM=U,BLKSIZE=6144,LRECL", deck)

    def test_both_trials_match(self):
        for label, hlq, site, members in RUN["TRIALS"]:
            result = self.judge(label[1], hlq, site, members)
            self.assertTrue(all(m["ok"] for m in result["members"].values()), label)

    def test_one_line_second_change_is_caught(self):
        label, hlq, site, members = RUN["TRIALS"][0]
        with self.assertRaisesRegex(ValueError, "tailored members differ"):
            self.judge(label[1], hlq, site, members, skew=True)

    def test_a_refused_step_fails_even_when_the_text_matches(self):
        label, hlq, site, members = RUN["TRIALS"][0]
        built = RUN["jobs"](CONFIG)["RL2B1I"]
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, "return codes"):
            RUN["judge_install"](hlq, site, members)("x", built[1], report(hlq, site, members),
                                                     summary(built[1], "0004"), Path(tmp))

    def test_the_tailored_body_names_no_bench_prefix(self):
        for label, hlq, site, members in RUN["TRIALS"]:
            for member in members:
                self.assertNotIn("HERC02", RUN["reference"](member, hlq, site).upper())

    def test_gate_refuses_a_dirty_checkout(self):
        class Got:
            returncode, stdout, stderr = 0, " M x\n", ""
        with patch.dict(RUN["A"]["gate"].__globals__, {"EXECUTE": lambda cmd: Got()}):
            with self.assertRaises(ValueError):
                RUN["A"]["gate"]()

    def test_declined_stage_one_submits_nothing(self):
        with patch.dict(RUN["main"].__globals__, {"COLLECT": self.fail, "A": {**RUN["A"], "gate": lambda: None}}), \
             patch("sys.argv", ["run-rel2-round-b", "--run"]), patch("builtins.input", return_value="y"):
            self.assertEqual(1, RUN["main"]())

    def test_run_end_to_end_with_stubbed_bench(self):
        calls = []

        def collect(name, deck, plan, config, folder, judge=None, limit=8):
            calls.append(name)
            folder.mkdir()
            if name.endswith("I"):
                label = name[4]
                _, hlq, site, members = next(t for t in RUN["TRIALS"] if t[0][1] == label)
                text = report(hlq, site, members)
            else:
                text = ""
            (folder / "jes.report").write_text(text)
            (folder / "jes.summary").write_text(summary(plan))
            judge(name, plan, text, summary(plan), folder)

        passed = {"judge_run": lambda member, body: lambda *a: None}
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(RUN["main"].__globals__, {"COLLECT": collect, **passed,
                                                      "A": {**RUN["A"], "gate": lambda: None}}), \
                 patch("sys.argv", ["run-rel2-round-b", "--run", "--yes", "--out", tmp]):
                self.assertEqual(0, RUN["main"]())
            self.assertEqual(["RL2B1I", "RL2B2I", "RL2B1A", "RL2B1B", "RL2B1C", "RL2B2A", "RL2B2B", "RL2BDEL"], calls)
            [stamp] = list(Path(tmp).iterdir())
            with patch("sys.argv", ["run-rel2-round-b", "--replay", str(stamp)]):
                self.assertEqual(0, RUN["main"]())


if __name__ == "__main__":
    unittest.main()
