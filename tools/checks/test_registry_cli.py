"""RTR.2 host CLI checks. All execution paths are intercepted."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch


class RegistryCliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = Path(__file__).resolve().parents[1] / "tests/run-project-regressions"
        cls.coordinator = runpy.run_path(str(script))["main"].__globals__
        cls.reg = cls.coordinator["Registry"]()
        cls.observed = cls.coordinator["adapter_inventory"]()

    def invoke(self, *args, expected=0):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err), patch.dict(
                self.coordinator, Registry=lambda: self.reg, adapter_inventory=lambda reg=None: self.observed,
                execute=self.fail, run_logged=self.fail), patch("subprocess.Popen", side_effect=AssertionError):
            try:
                rc = self.coordinator["main"](args)
            except SystemExit as exc:
                rc = exc.code
        self.assertEqual(rc, expected, err.getvalue())
        return out.getvalue() if not expected else err.getvalue()

    def test_scope(self):
        self.assertIn("mr10-probes\t11\t", self.invoke("--check", "--suite", "mr10-probes"))
        self.assertIn("owner 004\trequested=6\tplanned=6", self.invoke("--list", "--suite", "004"))

    def test_family(self):
        out = self.invoke("--list", "--family", "mr10-kit", "--verbose")
        self.assertEqual(out.count("REQUESTED "), 24)
        self.assertEqual(out.count("policy=diagnostic"), 1)

    def test_alias_and_new_id(self):
        out = self.invoke("--check", "--test", "160", "--test", "mr10/bytes")
        self.assertIn("007-0002 bcpldemo-bcpltime (160)", out)
        self.assertIn("bytes (data-movement/bytes)", out)
        self.assertIn("PROJECT SUITE CHECK: PASS", out)

    def test_cross_suite(self):
        out = self.invoke("--list", "--test", "009-0014")
        self.assertEqual(out.count("REQUESTED "), 1)
        self.assertEqual(out.count("ADDITIONAL "), 7)
        self.assertEqual(out.count("adapter=native-runtime-candidate unit=run-cbr4-integration"), 8)

    def test_policy_display(self):
        out = self.invoke("--check", "--suite", "005", "--suite", "008", "--verbose")
        self.assertEqual(out.count("policy=skip-installed"), 1)
        self.assertEqual(out.count("policy=device-opt-in"), 2)

    def test_reject_before_run(self):
        for args in (("--list", "--suite", "999"), ("--check", "--family", "missing"),
                     ("--check", "--test", "160", "--test", "007-0002"),
                     ("--list", "--test", "160", "--suite", "007"),
                     ("--list", "--suite", "004", "--suite", "mr10-probes"),
                     ("--check", "--allow-device", "--test", "175"),
                     ("--run", "--suite", "000"), ("--run", "--test", "999-0001"),
                     ("--run", "--family", "unknown")):
            with self.subTest(args=args):
                self.invoke(*args, expected=2)

    def test_adapter_drift(self):
        self.observed = deepcopy(self.observed)
        self.observed["bcpltime"].reverse()
        self.assertIn("bcpltime", self.invoke("--check", expected=2))
