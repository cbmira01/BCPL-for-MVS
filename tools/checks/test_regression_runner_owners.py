#!/usr/bin/env python3
"""Every registered native case must be owned by tools/bootstrap/run-regression.

run-regression keeps its own table of case directories (CASE_ROOTS). Its
discover() raises "unowned case" for a numbered directory outside the table,
which blocks every numbered native case, not only the new one. Cases 201 and
202 were added to the registry and to run-test.sh and run-suite, but not to
this table, so the first bench round failed with RC 65 before any job ran.
"""
from importlib.machinery import SourceFileLoader
import importlib.util
from pathlib import Path
import sys
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]
NATIVE_SUITES = ("005-bootstrap", "006-runtime-extensions", "007-bcpltime",
                 "008-bcplqsam", "009-coroutines")


def load_runner():
    source = ROOT / "tools" / "bootstrap" / "run-regression"
    spec = importlib.util.spec_from_loader(
        "run_regression_under_test", SourceFileLoader("run_regression_under_test", str(source)))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def registered_cases():
    cases = {}
    for name in NATIVE_SUITES:
        doc = yaml.safe_load((ROOT / "tests" / "registry" / f"{name}.yaml").read_text())
        for row in doc["tests"]:
            fixture = ROOT / row["fixture"]
            prefix = fixture.name.split("-", 1)[0]
            if prefix.isdigit():  # a few rows name a shared source, not a case directory
                cases[int(prefix, 10)] = fixture
    return cases


class RunnerOwnsRegisteredCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runner = load_runner()
        cls.registered = registered_cases()

    def test_discover_accepts_every_case_directory(self):
        # Raises RuntimeError("unowned case ...") when a directory has no owner.
        found, highest = self.runner.discover()
        self.assertEqual(highest, max(self.registered))

    def test_runner_and_registry_list_the_same_cases(self):
        found, _ = self.runner.discover()
        self.assertEqual(sorted(found), sorted(self.registered))

    def test_each_case_has_the_registered_directory(self):
        found, _ = self.runner.discover()
        for number, fixture in sorted(self.registered.items()):
            with self.subTest(case=number):
                self.assertEqual(self.runner.case_directory(number) / found[number], fixture)


if __name__ == "__main__":
    unittest.main()
