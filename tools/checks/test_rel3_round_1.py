"""Offline tests for tools/checks/run-rel3-round-1 (REL.3 bench round 1). No JES, no MVS."""
import json
from pathlib import Path
import runpy
import re
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
M = runpy.run_path(str(ROOT / "tools/checks/run-rel3-round-1"))
CONFIG = M["NCC"]["CORE"]["load_config"]()
CR = M["CR"]


class Round1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.built, cls.rows, cls.alloc, cls.texts = M["jobs"](CONFIG)

    def test_plan_counts(self):
        steps = {k: v[1]["steps"] for k, v in self.built.items()}
        self.assertEqual(len(steps["R31CPY"]), 21)          # DEL + 20 copies
        self.assertEqual(steps["R31LD"], ["L6", "L16", "L23", "L27", "L28", "L30"])
        self.assertEqual(len(steps["R31OBJ"]), 18)          # six header loads (stage), the create step, six compiles ...
        self.assertEqual(len(self.built["R31RB"][1]["keys"]), 37)
        for name, (deck, plan) in self.built.items():
            self.assertLess(len(plan["steps"]), 255, name)
            M["A"]["check_deck"](name, deck)

    def test_only_prepared_names_are_written(self):
        written = set()
        for name in ("R31CPY", "R31LD", "R31OBJ"):
            written |= set(re.findall(r"\bDSN=(HERC02\.BCPL\.R3PREP\.BT\d{4})", self.built[name][0]))
        self.assertEqual(written, {M["pds"](n) for n in range(4, 31)})
        deck = self.built["R31CPY"][0]
        self.assertEqual(deck.count("DISP=(MOD,DELETE)"), 27)
        # Every other dataset in the copy job is a managed HERC02.BCPL.* input read with DISP=SHR.
        for dsn in re.findall(r"//IN +DD DSN=(\S+?),DISP=SHR", deck):
            self.assertTrue(dsn.startswith("HERC02.BCPL.") and ".R3PREP." not in dsn, dsn)

    def test_loaded_members_are_tape_copies(self):
        for n in (6, 16, 23):
            for member, text in self.texts[n].items():
                self.assertNotIn("HERC02", text, member)
        for n in (6, 16, 23):
            joined = "\n".join(self.texts[n].values())
            self.assertIn("@HLQ@.BCPL.@SITE@.", joined, n)
        self.assertEqual(set(self.texts[30]), set(self.rows[29]["members"]))
        self.assertEqual(set(self.texts[27]), set(self.rows[26]["members"]))

    def test_allocations_cover_the_layout(self):
        self.assertEqual(set(self.alloc), {str(n) for n in range(3, 31)})
        inputs = M["prepared_inputs"]("a" * 40, self.alloc)
        inputs.update(evidence="workarea/x", evidence_seal_sha256="b" * 64)
        CR["check_inputs"](inputs, check_evidence=False)

    def test_inventory_rows_match_the_manifest(self):
        rows = M["inventory_rows"](self.rows)
        self.assertEqual((rows[0][0], rows[-1][0], len(rows)), (4, 30, 27))
        self.assertEqual(rows[2][1], "HERC02.BCPL.R3PREP.BT0006")

    def test_readback_judge(self):
        deck, plan = self.built["R31RB"]
        report = ""
        for n, member, label in plan["keys"]:
            report += f"@@R31 {label}@@\n\n" + self.texts[n][member]
        report += "@@R31 END@@\n"
        summary = "JOB RESULT: SUCCESS\n" + "".join(f"  {s:<8} IEBGENER    RC=0000\n" for s in plan["steps"])
        with tempfile.TemporaryDirectory() as tmp:
            M["judge_readback"](self.texts)("R31RB", plan, report, summary, Path(tmp))
            n, member, label = plan["keys"][5]
            bad = report.replace(self.texts[n][member].splitlines()[0], "CHANGED", 1)
            with self.assertRaises(ValueError):
                M["judge_readback"](self.texts)("R31RB", plan, bad, summary, Path(tmp))
            with self.assertRaises(ValueError):
                M["judge_readback"](self.texts)("R31RB", plan, report, summary.replace("RC=0000", "RC=0008", 1), Path(tmp))

    def test_allocations_name_the_driver_volume(self):
        for name in ("R31CPY", "R31LD", "R31OBJ"):
            deck = self.built[name][0]
            self.assertEqual(deck.count("DISP=(NEW,CATLG)"), deck.count("VOL=SER=TSO002"), name)
        self.assertEqual(M["VOLUME"], "TSO002")

    def test_inventory_reports_every_mismatch(self):
        rows = M["inventory_rows"](self.rows)
        good = {dsn: {"volume": "TSO002", "dsorg": "PO", "recfm": d["recfm"], "lrecl": str(d["lrecl"]), "blksize": str(d["blksize"])}
                for _, dsn, _, d in rows}
        dirs = {dsn: list(members) for _, dsn, members, _ in rows}
        self.assertEqual(M["inventory_mismatches"](rows, good, dirs, "TSO002"), [])
        for dsn in list(good)[:3]:
            good[dsn] = dict(good[dsn], volume="PUB001")
        good[rows[5][1]] = None
        dirs[rows[6][1]] = dirs[rows[6][1]][1:]
        bad = M["inventory_mismatches"](rows, good, dirs, "TSO002")
        self.assertEqual(len(bad), 5)
        self.assertTrue(any("volume is 'PUB001'" in x for x in bad) and any("not found" in x for x in bad)
                        and any("members differ" in x for x in bad))

    def test_seal_is_flat_and_checkable(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            seal = M["seal_evidence"](folder, {"prepared-inputs.json": "{}", "revision.txt": "x\n"})
            self.assertEqual(sorted(p.name for p in folder.iterdir()), ["SHA256SUMS", "prepared-inputs.json", "revision.txt"])
            self.assertEqual(len(seal), 64)

    def stub_reports(self, name, plan):
        if name == "R31RB":
            report = "".join(f"@@R31 {label}@@\n\n" + self.texts[n][member] for n, member, label in plan["keys"]) + "@@R31 END@@\n"
        else:
            report = ""
        summary = "JOB RESULT: SUCCESS\n" + "".join(f"  {s:<8} IEBGENER    RC=0000\n" for s in plan["steps"])
        return report, summary

    def test_run_end_to_end_with_stubbed_bench(self):
        calls = []

        def collect(name, deck, plan, config, folder, judge=None, limit=8):
            calls.append(name)
            folder.mkdir()
            report, summary = self.stub_reports(name, plan)
            (folder / "jes.report").write_text(report)
            (folder / "jes.summary").write_text(summary)
            judge(name, plan, report, summary, folder)

        with tempfile.TemporaryDirectory() as tmp:
            out, prepared = Path(tmp) / "out", Path(tmp) / "prepared"
            with patch.dict(M["main"].__globals__, {"COLLECT": collect, "check_inventory": lambda root, rows: 451,
                                                    "A": {**M["A"], "gate": lambda: None}}), \
                 patch("sys.argv", ["run-rel3-round-1", "--run", "--yes", "--out", str(out), "--prepared-out", str(prepared)]):
                self.assertEqual(0, M["main"]())
            self.assertEqual(["R31CPY", "R31LD", "R31OBJ", "R31RB"], calls)
            [inputs] = list(prepared.glob("*.inputs.json"))
            data = json.loads(inputs.read_text())
            self.assertEqual(sorted(data["sources"], key=int), [str(n) for n in range(4, 31)])
            CR["check_inputs"](dict(data, evidence="workarea/x"), check_evidence=False)
            flat = Path(data["evidence"])
            self.assertTrue((flat / "SHA256SUMS").is_file() and (flat / "prepared-inputs.json").is_file())
            with patch("sys.argv", ["run-rel3-round-1", "--replay", str(next(out.iterdir()))]):
                self.assertEqual(0, M["main"]())

    def test_a_failed_job_stops_the_round_and_writes_no_inputs(self):
        calls = []

        def collect(name, deck, plan, config, folder, judge=None, limit=8):
            calls.append(name)
            raise RuntimeError("synthetic failure")

        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(M["main"].__globals__, {"COLLECT": collect, "A": {**M["A"], "gate": lambda: None}}), \
                 patch("sys.argv", ["run-rel3-round-1", "--run", "--yes", "--out", tmp, "--prepared-out", tmp + "/p"]):
                self.assertEqual(1, M["main"]())
            self.assertEqual(["R31CPY"], calls)
            self.assertFalse(list(Path(tmp).glob("p/*")))

    def test_inventory_mode_reports_and_sets_the_exit_code(self):
        def failing(root, rows):
            (root / "inventory.txt").write_text("x: volume is 'PUB001'\n")
            raise ValueError("1 inventory mismatches")

        for check, code in ((lambda root, rows: 451, 0), (failing, 1)):
            with tempfile.TemporaryDirectory() as tmp:
                with patch.dict(M["main"].__globals__, {"check_inventory": check, "A": {**M["A"], "gate": lambda: None}}), \
                     patch("sys.argv", ["run-rel3-round-1", "--inventory", "--yes", "--out", tmp]):
                    self.assertEqual(code, M["main"]())

    def test_declined_stage_one_submits_nothing(self):
        with patch.dict(M["main"].__globals__, {"COLLECT": self.fail, "A": {**M["A"], "gate": lambda: None}}), \
             patch("sys.argv", ["run-rel3-round-1", "--run", "--out", tempfile.mkdtemp()]), patch("builtins.input", return_value="y"):
            self.assertEqual(1, M["main"]())


if __name__ == "__main__":
    unittest.main()
