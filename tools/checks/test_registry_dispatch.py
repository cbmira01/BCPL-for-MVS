"""RTR.2 dispatch with intercepted processes and temporary evidence only."""
from argparse import Namespace
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]


def script(name):
    return runpy.run_path(str(ROOT / "tools" / name))["main"].__globals__


class DispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = script("tests/run-project-regressions")
        cls.reg = cls.mod["Registry"]()
        cls.inventory = cls.mod["inventory"](cls.reg)
        cls.promoted = script("tests/run-promoted-suite")

    def commands(self, *, suites=(), tests=(), families=(), profile=None, device=False):
        campaigns = self.mod["plan"](self.reg, suites=suites, tests=tests, families=families)
        groups = self.mod["batches"](self.reg, campaigns)
        args = Namespace(suite=suites, profile=profile, allow_device=device)
        return self.mod["dispatch_commands"](self.reg, args, groups, self.inventory)

    def test_every_single_case(self):
        for identity, row in self.reg.tests.items():
            with self.subTest(identity=identity):
                adapter = self.reg.execution(identity)["adapter"]
                native = adapter in self.mod["NATIVE_SUITES"]
                cases, commands = self.commands(tests=[identity], profile="production" if native else None)
                self.assertEqual(list(commands), [adapter])
                expected = [self.reg.tests[i]["legacy_id"] for i in self.reg.select(adapter)
                            if self.reg.tests[i]["unit"] == row["unit"]]
                self.assertEqual(cases[adapter], expected)
                command = commands[adapter]
                if adapter in self.promoted["IDS"]:
                    actual = self.promoted["selection"](adapter, command[command.index("--run")+2::2])
                    self.assertEqual(list(actual), expected)
                elif adapter == "native-compiler-equivalence":
                    self.assertEqual(command[command.index("--run")+2::2], expected)
                elif adapter == "mr10":
                    self.assertEqual(command[-2:], ["--test", row["test_name"]])
                elif adapter != "icint20g":
                    self.assertEqual(command[-2:], ["--case", row["legacy_id"]])
                self.assertNotIn("--allow-device", command)

    def test_historical_commands(self):
        cases, commands = self.commands(suites=list(self.reg.suites), profile="production")
        self.assertEqual(cases, self.inventory)
        for name in cases:
            self.assertEqual(commands[name], self.mod["suite_command"](name, cases, "production", False))
        flag = "--continue-known-fixed-stack-failure"
        self.assertIn(flag, commands["mr10-coroutines"])
        self.assertNotIn(flag, commands["mr10-probes"])
        self.assertNotIn(flag, self.commands(suites=["003"])[1]["mr10-coroutines"])

    def test_select_both_owners_once(self):
        cases, commands = self.commands(suites=["009", "016"], profile="production")
        self.assertEqual(len(cases["coroutines"]), 13)
        self.assertEqual(len(cases["native-runtime-candidate"]), 17)
        self.assertNotIn("--case", commands["native-runtime-candidate"])

    def test_devices_and_profiles(self):
        for options in (dict(tests=["175"]), dict(tests=["160"], profile="production", device=True),
                        dict(tests=["009-0014"], profile="production"),
                        dict(suites=["009"]), dict(families=["numbered-native"])):
            with self.assertRaises(ValueError):
                self.commands(**options)
        _, commands = self.commands(tests=["160", "175"], profile="production", device=True)
        self.assertNotIn("--allow-device", commands["bcpltime"])
        self.assertIn("--allow-device", commands["bcplqsam"])

    def test_incomplete_promoted_groups(self):
        for suite in ("native-compiler-build", "native-runtime-candidate", "native-float", "native-checking"):
            with self.assertRaises(ValueError):
                self.promoted["selection"](suite, [self.promoted["IDS"][suite][0]])

    def invoke(self, options, runner, expected):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            root = Path(tmp)
            with patch.dict(self.mod, ROOT=root, RUN_ROOT=root/"runs", git_head=lambda: "test",
                            Registry=lambda: self.reg, adapter_inventory=lambda reg=None: self.inventory,
                            run_logged=runner), patch("subprocess.Popen", side_effect=AssertionError):
                rc = self.mod["main"](["--run", *options])
            self.assertEqual(rc, expected)
            if not (root/"runs").exists():
                return None
            return json.loads(next((root/"runs").glob("*/summary.json")).read_text())

    def test_failure_in_additional_case_fails_invocation(self):
        def runner(command, suite, log, env, progress, displays):
            self.assertEqual(suite, "native-runtime-candidate")
            ids = command[command.index("--run")+2::2]
            self.assertEqual(len(ids), 8)
            evidence = self.mod["ROOT"]/"workarea/promoted-suites"/suite/"fixture"
            evidence.mkdir(parents=True)
            log.write_text(f"PROMOTED SUITE EVIDENCE: {evidence}\n")
            results = {i: ("FAIL" if i == "nr-blib" else "PASS", "") for i in ids}
            self.promoted["finish"](suite, evidence, results, {}, ids)
            return 1
        report = self.invoke(["--test", "009-0014"], runner, 1)
        self.assertEqual(report["owner_counts"], {"009": {"PASS": 3}, "016": {"FAIL": 1, "PASS": 4}})
        entry = next(s for s in report["suites"] if s["name"] == "native-runtime-candidate")
        self.assertEqual(entry["status"], "FAIL")
        self.assertEqual([r["identity"] for r in entry["registry_cases"] if r["requested"]], ["009-0014"])
        self.assertEqual(entry["registry_cases"][0]["status"], "FAIL")

    def test_ncc_shared_failure(self):
        def runner(command, suite, log, env, progress, displays):
            self.assertEqual(suite, "native-compiler-equivalence")
            ids = command[command.index("--run")+2::2]
            self.assertEqual(ids, ["NC2VISIT-OFF", "NC2VISIT-P", "NC2VISIT-CP"])
            folder = self.mod["ROOT"]/"workarea"/suite/"fixture"
            jobs = {"NC2CGB":"11", "NC2SITES":"12", "NC2RUN":"13"}
            for job, number in jobs.items():
                (folder/job).mkdir(parents=True)
                (folder/job/"job.txt").write_text(number)
            rows = [dict(id=i, status="FAIL" if i.endswith("-CP") else "PASS") for i in ids]
            (folder/"summary.json").write_text(json.dumps(
                dict(schema=1, suite=suite, status="FAIL", cases=rows, jobs=jobs)))
            log.write_text(f"NCC EVIDENCE: {folder}\n")
            return 1
        report = self.invoke(["--test", "017-0017"], runner, 1)
        self.assertEqual(report["owner_counts"], {"017":{"PASS":2, "FAIL":1}})
        self.assertEqual(report["status"], "FAIL")

    def test_device_block_and_skip(self):
        def runner(command, suite, log, env, progress, displays):
            ident = command[-1]
            state = {"083": "SKIP", "175": "BLOCKED"}[ident]
            evidence = self.mod["ROOT"]/"workarea/test-suites"/suite
            evidence.mkdir(parents=True)
            log.write_text(f"Evidence: {evidence}\n")
            counts = {k: int(k == state) for k in ("PASS", "FAIL", "BLOCKED", "SKIP")}
            (evidence/"summary.json").write_text(json.dumps(dict(suite=suite, profile="production",
                counts=counts, cases=[dict(id=ident, status=state)])))
            return 2 if state == "BLOCKED" else 0
        report = self.invoke(["--test","083","--test","175","--test","009-0014",
                              "--profile","production"], runner, 2)
        self.assertEqual(report["owner_counts"], {"005":{"SKIP":1}, "008":{"BLOCKED":1},
                                                "009":{"NOT_RUN":3}, "016":{"NOT_RUN":5}})

    def test_device_pass_without_authorization_rejected(self):
        def runner(command, suite, log, env, progress, displays):
            self.assertNotIn("--allow-device", command)
            evidence = self.mod["ROOT"]/"workarea/test-suites"/suite
            evidence.mkdir(parents=True)
            log.write_text(f"Evidence: {evidence}\n")
            (evidence/"summary.json").write_text(json.dumps(dict(suite=suite, profile="production",
                counts=dict(PASS=1, FAIL=0, SKIP=0, BLOCKED=0), cases=[dict(id="175", status="PASS")])))
            return 0
        report = self.invoke(["--test", "175", "--profile", "production"], runner, 1)
        self.assertEqual(report["owner_counts"]["008"], {"UNKNOWN": 1})
        self.assertIn("device guard", report["suites"][7]["error"])

    def test_missing_receipt_never_passes(self):
        def runner(command, suite, log, *args):
            log.write_text("missing evidence")
            return 0
        report = self.invoke(["--test", "009-0014"], runner, 1)
        self.assertEqual(report["owner_counts"]["009"], {"UNKNOWN": 3})

    def test_invalid_profile_before_evidence(self):
        self.assertIsNone(self.invoke(["--suite", "009"], self.fail, 2))

    def test_integration_and_single_script(self):
        mod = self.promoted
        calls = []
        def fake(out, case, script, args):
            calls.append(case)
            return ("PASS", ""), "\n".join("PASS " + label for _, label in mod["INTEGRATION"])
        with patch.dict(mod, run_script=fake):
            ids = mod["IDS"]["native-runtime-candidate"]
            self.assertEqual(list(mod["run_runtime"](None, False, ids[:8])), list(ids[:8]))
            self.assertEqual(list(mod["run_runtime"](None, False, ids[-1:])), list(ids[-1:]))
        self.assertEqual(calls, ["integration", ids[-1]])

    def test_compiler_jobs_independent(self):
        mod = self.promoted
        ids = mod["IDS"]["native-compiler-build"]
        for subset, job in [(ids[:5], "CBR8RDC"), (ids[5:], "CBR5OBJ")]:
            run = Mock(return_value=(1, "report", "receipt"))
            with TemporaryDirectory() as folder, patch.dict(mod,
                    load=lambda _: {"COMPILER": Mock()},
                    build_deck_c=lambda *_: ({"JOB":"CBR8RDC"}, "deck", {}),
                    object_deck=lambda *_: ({"JOB":"CBR5OBJ"}, "deck"),
                    run_deck=run, judge_build=lambda *_: {}, judge_object=lambda *_: {}):
                mod["run_build"](Path(folder), False, selected=subset)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[2], job)

    def test_panel_selective(self):
        panel = script("checks/run-icint20-panel")
        run = Mock(return_value=True)
        with TemporaryDirectory() as folder, patch.dict(panel, ROOT=Path(folder), run_case=run,
                build=self.fail, supplemental_cases=lambda _: []), redirect_stdout(StringIO()), \
                patch.object(sys, "argv", ["panel","--case","bytes"]), patch("subprocess.Popen", side_effect=AssertionError):
            self.assertEqual(panel["main"](), 0)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[0], "bytes")
