"""Offline tests for tools/checks/run-rel3-bsl-obj (the BT0029 repair). No JES, no MVS."""
import json
from pathlib import Path
import re
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/checks"))
import test_rel3_recipient_proof as TP  # noqa: E402 - realistic installed bodies and spool lines

M = runpy.run_path(str(ROOT / "tools/checks/run-rel3-bsl-obj"))
CONFIG = M["NCC"]["CORE"]["load_config"]()
PDS29 = M["pds"](29)
EXPECTED = [x.rstrip() for x in M["PF"]["EXPECTED"].read_text().splitlines() if x.strip()]


class Decks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.built, cls.rows, cls.alloc = M["jobs"](CONFIG)
        cls.names = M["object_names"]()

    def test_only_bt0029_is_ever_written_or_deleted(self):
        for name, (deck, plan) in self.built.items():
            M["A"]["check_deck"](name, deck)
            self.assertLess(len(plan["steps"]), 255, name)
            created = [x for x in re.findall(r"DSN=(\S+?),\s*\n//\s+DISP=\((?:NEW|MOD),", deck) if not x.startswith("&&")]
            self.assertEqual(sorted(set(created)), [PDS29] if name == "R31OBJ" else [], name)
            outputs = set(re.findall(r"SYSUT2   DD DSN=(\S+?),DISP=SHR", deck)) if name == "R31OBJ" else set()
            self.assertTrue(all(x.startswith(PDS29 + "(") for x in outputs), name)
        # the inspection, the comparisons, the read and the trial never name a prepared data set for output
        for name in ("R31INS", "R31CMP", "R31SRD", "R31SMP"):
            self.assertNotIn("DISP=(NEW,CATLG)", self.built[name][0], name)
            self.assertNotIn("DISP=(MOD,DELETE)", self.built[name][0], name)

    def test_compare_covers_the_copied_text_libraries_and_not_the_load_libraries(self):
        checked = self.built["R31CMP"][1]["checked"]
        self.assertEqual(checked, [4, 5, 7, 8, 9, 10, 11, 13, 14, 15, 17, 18, 19, 20, 21, 22, 24, 25])
        self.assertNotIn(12, checked)
        self.assertNotIn(26, checked)
        deck = self.built["R31CMP"][0]
        self.assertEqual(deck.count("PGM=IEBCOMPR"), 18)
        # each prepared copy is compared with a temporary copy of ONLY the shipped members of its original: the originals
        # hold members that are deliberately not shipped, which made the whole-PDS compare unequal (RC 8) on the bench
        self.assertEqual(deck.count("PGM=IEBCOPY"), 18)
        self.assertIn(f"//V25      EXEC PGM=IEBCOMPR,COND=EVEN\n//SYSPRINT DD SYSOUT=*\n//SYSUT1   DD DSN={M['pds'](25)},DISP=SHR\n"
                      "//SYSUT2   DD DSN=&&KT25,DISP=(OLD,PASS)", deck)
        for row in self.rows:
            if row["sequence"] in checked:
                n = row["sequence"]
                part = deck[deck.index(f"//K{n:<7} EXEC PGM=IEBCOPY"):deck.index(f"//V{n:<7} EXEC PGM=IEBCOMPR")]
                self.assertEqual(re.findall(r" SELECT MEMBER=\((\w+)\)", part), list(row["members"]), n)
        self.assertNotRegex(re.sub(r"//IN       DD DSN=HERC02[^\n]*\n", "", deck), r"SYSUT2   DD DSN=HERC02")

    def test_trial_changes_only_the_bsl_dd_of_the_installed_sample(self):
        installed = TP.installed("SAMPJCL")
        trial = M["trial_body"](installed)
        self.assertEqual(trial.count(PDS29), 1)
        self.assertNotIn("R0006NT.BSL.OBJ", trial)
        before, after = installed.splitlines(), trial.splitlines()
        self.assertEqual(len(before), len(after))
        self.assertEqual([i for i, (a, b) in enumerate(zip(before, after)) if a != b], [after.index(f"//BSL      DD DSN={PDS29},DISP=SHR")])
        for bad in (installed.replace("R0006NT.BSL.OBJ", "R0006NT.BSL.OBJX"), installed + "//X DD DSN=HERC02.BCPL.R0006NT.BSL.OBJ,DISP=SHR\n"):
            with self.assertRaises(ValueError):
                M["trial_body"](bad)


class Judges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.built, cls.rows, cls.alloc = M["jobs"](CONFIG)

    def test_inspect_reports_unusable_members_without_failing(self):
        names = M["object_names"]()
        report = ""
        for i, name in enumerate(names):
            good = i % 2 == 0
            report += f"@@R31 IN{i}@@\n" + (f"\x02ESD      {name}  00000000\nTXT\n" if good else "") + f"IEB154I  END\n"
        report += "@@R31 INEND@@\n"
        with tempfile.TemporaryDirectory() as tmp:
            result = M["judge_inspect"]("R31INS", self.built["R31INS"][1], report, "", Path(tmp))
            self.assertTrue(result[names[0]]["has_esd_records"] and result[names[0]]["names_itself"])
            self.assertFalse(result[names[1]]["has_esd_records"])
            self.assertTrue((Path(tmp) / "inspect.json").is_file())

    def test_compare_fails_and_names_the_unequal_copies(self):
        plan = self.built["R31CMP"][1]
        ok = "JOB RESULT: SUCCESS\n" + "".join(f"  {s:<8} {'IEBCOPY' if s.startswith('K') else 'IEBCOMPR'}    RC=0000\n" for s in plan["steps"])
        with tempfile.TemporaryDirectory() as tmp:
            M["judge_compare"]("R31CMP", plan, "", ok, Path(tmp))
            with self.assertRaises(ValueError) as caught:
                M["judge_compare"]("R31CMP", plan, "", ok.replace("V21      IEBCOMPR    RC=0000", "V21      IEBCOMPR    RC=0008"), Path(tmp))
            self.assertIn("V21", str(caught.exception))
            with self.assertRaises(ValueError):
                M["judge_compare"]("R31CMP", plan, "", ok.replace("  V4       IEBCOMPR    RC=0000\n", ""), Path(tmp))

    def sample_run(self, report_extra="", expected=True, rc_lnk="0000"):
        body = M["trial_body"](TP.installed("SAMPJCL"))
        steps = M["step_names"](body)
        summary = "JOB 5830  R31SMP\nJOB RESULT: SUCCESS\n" + "".join(
            f"  {s:<8} PGM      RC={rc_lnk if s == 'LNK' else '0000'}\n" for s in steps)
        report = "noise\n" + ("\n".join(EXPECTED) + "\n" if expected else "") + TP.spool_285(5830) \
            + f"IEF285I   {PDS29}   KEPT\nIEF285I   HERC02.BCPL.R0006NT.BSL.SAMPLE   KEPT\n" + report_extra
        with tempfile.TemporaryDirectory() as tmp:
            M["trial_judge"]("HERC02.BCPL.R0006NT", body)("R31SMP", {"steps": steps}, report, summary, Path(tmp))

    def test_trial_passes_with_the_repaired_deck_in_the_listing(self):
        self.sample_run()

    def test_trial_still_refuses_a_link_warning_a_missing_output_or_a_foreign_dataset(self):
        for kw in ({"rc_lnk": "0004"}, {"expected": False}, {"report_extra": "IEF285I   HERC02.BCPL.CAMBRIDG.LOAD   KEPT\n"},
                   {"report_extra": TP.spool_285(5999, 1, 1)}):
            with self.subTest(kw), self.assertRaises(ValueError):
                self.sample_run(**kw)


class Run(unittest.TestCase):
    """The whole command with a stubbed bench: stage order, what each Y covers, and the refreshed inputs."""

    def setUp(self):
        self.built, self.rows, self.alloc = M["jobs"](CONFIG)
        self.names = M["object_names"]()
        self.calls = []
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.out, self.prepared = base / "out", base / "prepared"
        # the earlier round 1: a flat sealed folder and its inputs file
        old = self.prepared / "20261229T005650Z"
        old.mkdir(parents=True)
        for name in ("R31CPY", "R31LD", "R31OBJ", "R31RB"):
            (old / f"{name}.summary.txt").write_text("JOB RESULT: SUCCESS\n")
        (old / "revision.txt").write_text("858e520d\n")
        (old / "prepared-inputs.json").write_text("{}")
        seal = M["R1"]["seal_evidence"](old, {"x.txt": "x\n"})
        (self.prepared / "20261229T005650Z.inputs.json").write_text(json.dumps(
            {"evidence": str(old), "evidence_seal_sha256": seal, "mode": "prepared"}))

    def tearDown(self):
        self.tmp.cleanup()

    def stub(self, name, plan, fail=None):
        steps = plan["steps"]
        report = ""
        if name == "R31INS":
            report = "".join(f"@@R31 IN{i}@@\nESD {n}\n" for i, n in enumerate(self.names)) + "@@R31 INEND@@\n"
        elif name == "R31OBJ":
            report = "".join(f"@@R31 OB{i}@@\n    {n}        00      4B0\n@@R31 OE{i}@@\n" for i, n in enumerate(self.names))
        elif name == "R31SRD":
            report = "".join(f"@@R31 {label}@@\n\n" + TP.installed("SAMPJCL") for _, _, label in plan["keys"]) + "@@R31 END@@\n"
        elif name == "R31SMP":
            report = "\n".join(EXPECTED) + "\n" + TP.spool_285(5831)
        rc = "0004" if name == "R31OBJ" else "0000"
        summary = f"JOB 5831  {name}\n" + "JOB RESULT: SUCCESS\n" + "".join(
            f"  {s:<8} PGM      RC={rc if (name == 'R31OBJ' and s.startswith('LC')) else '0000'}\n" for s in steps)
        return report, summary

    def run_main(self, answers, fail=None, inventory=None):
        def collect(name, deck, plan, config, folder, judge=None, limit=8):
            self.calls.append(name)
            card = re.match(r"//(\w+)\s+JOB\b", deck)
            if not card or card.group(1) != name:      # the real submit finds the job by the name on its card
                raise RuntimeError(f"{name}: printer cursor does not identify a unique start (the card says {card and card.group(1)})")
            if name == fail:
                raise RuntimeError(f"synthetic failure of {name}")
            folder.mkdir()
            report, summary = self.stub(name, plan)
            (folder / "jes.report").write_text(report)
            (folder / "jes.summary").write_text(summary)
            if name == "R31SRD":
                judge(name, plan, report, summary, folder)
            else:
                judge(name, plan, report, summary, folder)

        replies = iter(answers)
        self.runs = getattr(self, "runs", 0) + 1
        self.last_out = self.out / f"run{self.runs}"          # evidence folders are named by the second
        with patch.dict(M["main"].__globals__, {"COLLECT": collect, "A": {**M["A"], "gate": lambda: None},
                                                "R1": {**M["R1"], "check_inventory": inventory or (lambda root, rows: 451)}}), \
             patch("builtins.input", lambda prompt="": next(replies)), \
             patch("sys.argv", ["run-rel3-bsl-obj", "--run", "--out", str(self.last_out), "--prepared-out", str(self.prepared)]):
            return M["main"]()

    def test_three_stages_then_refreshed_inputs(self):
        self.assertEqual(0, self.run_main(["Y", "Y", "Y"]))
        self.assertEqual(["R31INS", "R31OBJ", "R31CMP", "R31SRD", "R31SMP"], self.calls)
        [new] = [p for p in self.prepared.glob("*.inputs.json") if p.name != "20261229T005650Z.inputs.json"]
        data = json.loads(new.read_text())
        self.assertEqual(sorted(data["sources"], key=int), [str(n) for n in range(4, 31)])
        flat = Path(data["evidence"])
        names = sorted(p.name for p in flat.iterdir())
        for want in ("SHA256SUMS", "prepared-inputs.json", "R31OBJ.summary.txt", "round1-R31RB.summary.txt", "supersedes.txt"):
            self.assertIn(want, names)
        M["R1"]["CR"]["check_inputs"](dict(data, evidence="workarea/x"), check_evidence=False)

    def test_a_lowercase_or_declined_answer_stops_before_the_replacement(self):
        for answers, calls in ((["Y", "y"], ["R31INS"]), (["y"], [])):
            self.calls.clear()
            self.assertEqual(1, self.run_main(answers))
            self.assertEqual(calls, self.calls)
        self.assertEqual([p.name for p in self.prepared.glob("*.inputs.json")], ["20261229T005650Z.inputs.json"])

    def test_a_failed_replacement_stops_and_writes_no_inputs(self):
        self.assertEqual(1, self.run_main(["Y", "Y", "Y"], fail="R31OBJ"))
        self.assertEqual(["R31INS", "R31OBJ"], self.calls)
        self.assertEqual([p.name for p in self.prepared.glob("*.inputs.json")], ["20261229T005650Z.inputs.json"])

    def test_a_failing_trial_or_compare_writes_no_inputs(self):
        for fail in ("R31SMP", "R31CMP"):
            self.calls.clear()
            self.assertEqual(1, self.run_main(["Y", "Y", "Y"], fail=fail))
            self.assertEqual([p.name for p in self.prepared.glob("*.inputs.json")], ["20261229T005650Z.inputs.json"], fail)

    def test_an_inventory_mismatch_writes_no_inputs(self):
        def failing(root, rows):
            raise ValueError("1 inventory mismatches")
        self.assertEqual(1, self.run_main(["Y", "Y", "Y"], inventory=failing))
        self.assertEqual([p.name for p in self.prepared.glob("*.inputs.json")], ["20261229T005650Z.inputs.json"])

    def legacy_folder(self, valid=True):
        """What the first repair run left: stage 1 and stage 2 saved, the latter under the key R31OB2."""
        base = Path(self.tmp.name) / "saved"
        for name, folder in (("R31INS", "R31INS"), ("R31OBJ", "R31OB2")):
            plan = self.built[name][1]
            report, summary = self.stub(name, plan)
            if name == "R31OBJ" and not valid:
                report = report.replace(f"    {self.names[2]}        00      4B0", "    OTHER        00      10")
            (base / folder).mkdir(parents=True)
            (base / folder / "jes.report").write_text(report)
            (base / folder / "jes.summary").write_text(summary)
        (base / "revision.txt").write_text("86b10c4a\n")
        return base

    def run_continue(self, saved, answers):
        replies = iter(answers)
        with patch.dict(M["main"].__globals__, {"COLLECT": self.collect_stub(), "A": {**M["A"], "gate": lambda: None},
                                                "R1": {**M["R1"], "check_inventory": lambda root, rows: 451}}), \
             patch("builtins.input", lambda prompt="": next(replies)), \
             patch("sys.argv", ["run-rel3-bsl-obj", "--continue-from", str(saved), "--prepared-out", str(self.prepared)]):
            return M["main"]()

    def collect_stub(self):
        def collect(name, deck, plan, config, folder, judge=None, limit=8):
            self.calls.append(name)
            card = re.match(r"//(\w+)\s+JOB\b", deck)
            self.assertEqual(card.group(1), name)
            folder.mkdir()
            report, summary = self.stub(name, plan)
            (folder / "jes.report").write_text(report)
            (folder / "jes.summary").write_text(summary)
            judge(name, plan, report, summary, folder)
        return collect

    def test_continue_from_a_saved_stage_two_runs_stage_three_only(self):
        saved = self.legacy_folder()
        self.assertEqual(0, self.run_continue(saved, ["Y"]))
        self.assertEqual(["R31CMP", "R31SRD", "R31SMP"], self.calls)          # no inspection, no replacement
        [new] = [p for p in self.prepared.glob("*.inputs.json") if p.name != "20261229T005650Z.inputs.json"]
        flat = Path(json.loads(new.read_text())["evidence"])
        names = sorted(p.name for p in flat.iterdir())
        for want in ("R31INS.summary.txt", "R31OBJ.summary.txt", "R31CMP.summary.txt", "R31SMP.summary.txt", "repair-revision.txt",
                     "round1-R31RB.summary.txt"):
            self.assertIn(want, names)
        self.assertNotIn("R31OB2.summary.txt", names)                          # the job is named by its real card everywhere
        self.assertIn("JOB 5831  R31OBJ", (flat / "R31OBJ.summary.txt").read_text())
        self.assertEqual((flat / "repair-revision.txt").read_text(), "86b10c4a\n")
        self.assertTrue(list(saved.glob("stage3-*/R31SMP/jes.report")))        # stage 3 wrote beside, not over, the saved jobs

    def test_continue_refuses_a_saved_stage_two_that_does_not_pass(self):
        self.assertEqual(1, self.run_continue(self.legacy_folder(valid=False), ["Y"]))
        self.assertEqual([], self.calls)
        self.assertEqual([p.name for p in self.prepared.glob("*.inputs.json")], ["20261229T005650Z.inputs.json"])

    def test_continue_needs_a_saved_stage_two_and_a_capital_y(self):
        with self.assertRaises(ValueError):
            self.run_continue(Path(self.tmp.name), ["Y"])
        self.assertEqual(1, self.run_continue(self.legacy_folder(), ["y"]))
        self.assertEqual([], self.calls)

    def test_every_deck_is_submitted_under_the_name_on_its_job_card(self):
        for name, (deck, plan) in self.built.items():
            self.assertRegex(deck, rf"^//{name}\s+JOB\b", name)
        built, _, _, _ = M["R1"]["jobs"](CONFIG)
        for name, (deck, plan) in built.items():
            self.assertRegex(deck, rf"^//{name}\s+JOB\b", name)
        for name, (deck, plan) in M["PF"]["read_jobs"](CONFIG, "BC0006").items():
            self.assertRegex(deck, rf"^//{name}\s+JOB\b", name)


    def test_replay_rejudges_saved_reports(self):
        self.run_main(["Y", "Y", "Y"])
        saved = next(self.last_out.iterdir())
        with patch("sys.argv", ["run-rel3-bsl-obj", "--replay", str(saved)]):
            self.assertEqual(0, M["main"]())
        (saved / "R31OBJ" / "jes.report").write_text(
            (saved / "R31OBJ" / "jes.report").read_text().replace(f"    {self.names[0]}        00      4B0", "    OTHER        00      10"))
        with patch("sys.argv", ["run-rel3-bsl-obj", "--replay", str(saved)]):
            self.assertEqual(1, M["main"]())


if __name__ == "__main__":
    unittest.main()
