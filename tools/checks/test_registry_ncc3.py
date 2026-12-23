"""Offline NCC.3 dispatch and receipt tests. No MVS access."""
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/tests/run-promoted-suite"))
C = RUN["nc3"]


class Registration(unittest.TestCase):
    def test_inventory(self):
        for name, count, jobs in (("native-checking", 30, 3), (C.SECTIONS, 13, 8),
                                  (C.DIAGNOSTICS, 4, 4)):
            ids = RUN["IDS"][name]
            self.assertEqual(len(ids), count)
            self.assertEqual(len(C.expected_jobs(ids)), jobs)
            for key in ids:
                if key in C.FRAMES or name != "native-checking":
                    group = C.GROUPS.get(C.unit(key), (key,))
                    self.assertEqual(RUN["selection"](name, group), group)
                    if len(group) > 1:
                        with self.assertRaises(ValueError):
                            RUN["selection"](name, [key])

    def test_both_arms_required(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            jobs = {}
            for name in ("NC3FRMD", "NC3FRMT"):
                number = str(len(jobs)+1)
                jobs[name] = number
                folder = root/name
                folder.mkdir()
                (folder/"job.txt").write_text(number)
                (folder/"jes.summary").write_text(f"JOB {number}  {name}\n")
            C.check_evidence(root, C.FRAMES, jobs)
            with self.assertRaises(ValueError):
                C.check_evidence(root, C.FRAMES, {"NC3FRMD": "1"})
            (root/"NC3FRMT/job.txt").write_text("1")
            with self.assertRaises(ValueError):
                C.check_evidence(root, C.FRAMES, jobs)

    def test_paired_verdict(self):
        def fake_collect(name, deck, plan, config, folder, *, judge, limit):
            folder.mkdir()
            (folder/"job.txt").write_text("1" if name == "NC3FRMD" else "2")
            judge(name)

        def results(name):
            return {key: ("FAIL" if name == "NC3FRMD" and key == C.FRAMES[0] else "PASS", "")
                    for key in C.FRAMES}

        fake = {"NCC": {"CORE": {"load_config": dict}}, "collect": fake_collect}
        tasks = [(n, "// USER=ABC,PASSWORD=REDACTED,", {}, 36) for n in ("NC3FRMD", "NC3FRMT")]
        with TemporaryDirectory() as tmp, patch.object(C, "load", return_value=fake), \
                patch.object(C, "decks", return_value=tasks), patch.object(C, "judge", results):
            jobs = []
            result = C.run(Path(tmp), False, C.FRAMES, jobs, lambda *_: None)
            self.assertEqual(len(jobs), 2)
            self.assertEqual([k for k, v in result.items() if v[0] == "FAIL"], [C.FRAMES[0]])
            self.assertEqual(len(result), 18)

    def test_reject_missing_second_deck(self):
        fake = {"NCC": {"CORE": {"load_config": dict}}}
        tasks = [("NC3FRMD", "// USER=ABC,PASSWORD=REDACTED,", {}, 36)]
        with patch.object(C, "load", return_value=fake), patch.object(C, "decks", return_value=tasks):
            with self.assertRaisesRegex(ValueError, "missing or reordered"):
                C.run(ROOT, False, C.FRAMES, [], lambda *_: None)

    def test_job_inventory(self):
        for suite in ("native-checking", C.SECTIONS, C.DIAGNOSTICS):
            ids = RUN["IDS"][suite]
            with TemporaryDirectory() as tmp:
                root = Path(tmp)
                jobs = {}
                for i, name in enumerate(C.expected_jobs(ids), 1):
                    jobs[name] = str(i)
                    if name == "CBR7NAT":
                        summary = root / "CBR7NAT.summary"
                    else:
                        (root/name).mkdir()
                        (root/name/"job.txt").write_text(str(i))
                        summary = root/name/"jes.summary"
                    summary.write_text(f"JOB {i}  {name}\n")
                C.check_evidence(root, ids, jobs)
                summary.write_text("JOB 0 WRONG\n")
                with self.assertRaises(ValueError):
                    C.check_evidence(root, ids, jobs)
