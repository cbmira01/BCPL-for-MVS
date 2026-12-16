"""RTR.3 coordinator integration with all launches intercepted. No target access."""
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
B = runpy.run_path(str(ROOT / "tools/checks/run-rtr3-bench"))["main"].__globals__
C = runpy.run_path(str(ROOT / "tools/tests/run-project-regressions"))["main"].__globals__
FROZEN = B["baseline"]()
HEAD = "f" * 40
REASON = "interpreted CODE expected 0, got ['-1']"


class Bench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = C["Registry"]()
        cls.inventory = C["inventory"](cls.reg)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.adapter = self.root / "adapter"
        self.adapter.mkdir()

    def simulate(self, key):
        p = B["plan"](key, FROZEN)
        flag, value = p["selector"]
        args = Namespace(suite=[value] if flag == "--suite" else [],
                         test=[value] if flag == "--test" else [], family=[],
                         profile=p["profile"], progress=True, allow_device=key == B["DEVICE"])
        campaigns = C["plan"](self.reg, suites=args.suite, tests=args.test)
        cases = [dict(id=r["legacy_id"], status=r["status"]) for r in p["cases"]]
        for row in cases:
            if row["status"] == "FAIL":
                row.update(reason=REASON, runner_rc=0, jes_job_id="1234", interpreted_code=-1, log="case.log")
                (self.adapter / "case.log").write_text("JOB 1234\nEXECUTION CYCLES = 10, CODE=-1\n")
            if row["status"] == "BLOCKED":
                row["detail"] = "JES output-device opt-in required (--allow-device)"
            if row["status"] == "SKIP":
                row["detail"] = "historical source-only instrumentation (installed BOOT_OBJ)"
        B["save"](self.adapter / "summary.json", dict(cases=cases, job=123))
        if key == "runtime-extensions":
            for n in range(194, 198):
                path = self.adapter / f"case-{n}/native-logs/registrar-{n}-x"
                path.mkdir(parents=True)
                B["save"](path / "result.json", dict(status="PASS", case=n, git_head=HEAD,
                                                     assertions=1, oracles=["x"], job=n))
        jobs = {"CBR8RDC": 123, "CBR5OBJ": 124}
        for name in jobs:
            for suffix in ("summary", "report"):
                (self.adapter / f"{name}.{suffix}").write_text("simulated")
        def fake_run(cmd, suite, log, *rest):
            log.write_text("intercepted")
            return p["rc"]
        def details(*args):
            return dict(status=("PASS", "FAIL", "BLOCKED")[p["rc"]], cases=cases,
                        icint20g_job=123, jobs=jobs, counts={})
        fake = {k: details for k in C if k.startswith("parse_")}
        fake.update(ROOT=self.root, run_logged=fake_run, git_head=lambda: HEAD, RUN_ROOT=self.root / "runs")
        with patch.dict(C, fake), redirect_stdout(StringIO()):
            rc = C["execute"](args, self.inventory, self.reg, campaigns)
        path = max((self.root / "runs").glob("*/summary.json"), key=lambda x: x.stat().st_mtime_ns)
        return p, HEAD, rc, B["read"](path), self.root

    def test_all_selections_through_real_coordinator(self):
        self.assertEqual(len(B["ORDINARY"]), 19)
        for key in (*B["ORDINARY"], B["DEVICE"]):
            with self.subTest(key=key):
                args = self.simulate(key)
                B["compare"](*args)
                cmd = B["command"](args[0])
                self.assertEqual("--allow-device" in cmd, key == B["DEVICE"])
                self.assertEqual("--profile" in cmd, args[0]["adapter"] in C["NATIVE_SUITES"])

    def test_exact_failure(self):
        args = self.simulate("mr10-probes")
        path = self.adapter / "summary.json"
        for field, bad in (("runner_rc", 1), ("jes_job_id", ""), ("interpreted_code", -2),
                           ("reason", "timeout"), ("status", "PASS")):
            data = B["read"](path)
            old = data["cases"][7][field]
            data["cases"][7][field] = bad
            B["save"](path, data)
            with self.assertRaises(ValueError):
                B["compare"](*args)
            data["cases"][7][field] = old
            B["save"](path, data)

    def test_stop_and_continue(self):
        for key, expected in (("mr10-probes", ["PASS"]*7 + ["FAIL"] + ["NOT_RUN"]*3),
                              ("mr10-coroutines", ["PASS"]*2 + ["FAIL"] + ["PASS"]*2)):
            args = self.simulate(key)
            self.assertEqual([r["status"] for r in args[0]["cases"]], expected)
            entry = next(e for e in args[3]["suites"] if e["name"] == key)
            entry["cases"][-1]["status"] = "PASS" if key == "mr10-probes" else "NOT_RUN"
            with self.assertRaises(ValueError):
                B["compare"](*args)

    def test_shared_outcome(self):
        args = self.simulate("009-0014")
        entry = next(e for e in args[3]["suites"] if "registry_cases" in e)
        self.assertEqual(entry["owner_counts"], {"009": {"PASS": 3}, "016": {"PASS": 5}})
        self.assertEqual([r["identity"] for r in entry["registry_cases"] if r["requested"]], ["009-0014"])
        entry["cases"][0]["status"] = "FAIL"
        with self.assertRaises(ValueError):
            B["compare"](*args)

    def test_registrar(self):
        args = self.simulate("runtime-extensions")
        next(self.adapter.rglob("result.json")).unlink()
        with self.assertRaises(ValueError):
            B["compare"](*args)

    def test_no_replay_without_reports(self):
        args = self.simulate("native-compiler-build")
        (self.adapter / "CBR5OBJ.report").write_text("")
        with self.assertRaises(ValueError):
            B["compare"](*args)

    def test_guard_reason(self):
        args = self.simulate("bcplqsam")
        path = self.adapter / "summary.json"
        raw = B["read"](path)
        raw["cases"][12]["detail"] = "missing resource"
        B["save"](path, raw)
        with self.assertRaises(ValueError):
            B["compare"](*args)

    def test_resume(self):
        p, _, rc, data, _ = self.simulate("mr10")
        folder = self.root / "00-0001-mr10"
        folder.mkdir()
        with redirect_stdout(StringIO()):
            self.assertEqual(B["review"](self.root, [p], HEAD), (0, True))
            (folder / "project").mkdir()
            B["save"](folder / "start.json", dict(head=HEAD, plan=p, command=B["command"](p)))
            B["save"](folder / "exit.json", dict(rc=rc))
            B["save"](folder / "project/summary.json", data)
            B["save"](folder / "matched.json", dict(rc=rc))
            self.assertEqual(B["review"](self.root, [p], HEAD), (1, False))
            with self.assertRaises(ValueError):
                B["review"](self.root, [p], "different")
