import importlib.machinery
import importlib.util
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "bcpl-standard-library"
loader = importlib.machinery.SourceFileLoader("run_bsl1_build", str(ROOT / "tools/checks/run-bsl1-build"))
spec = importlib.util.spec_from_loader("run_bsl1_build", loader)
S = importlib.util.module_from_spec(spec)
loader.exec_module(S)
GLOBALS = re.compile(r"GLOBAL\s*\$\((.*?)\$\)", re.S)
# family ranges approved by the owner and recorded in the Global Number Registry
RANGES = {"conversion": (312, 319), "strings": (338, 349)}


def tasks():
    return S.prepare(S.N["CORE"]["load_config"]())


def header_globals(path):
    out = {}
    for block in GLOBALS.findall(path.read_text("ascii")):
        for name, num in re.findall(r"(\w+)\s*:\s*(\d+)", block):
            out[name] = int(num)
    return out


def summary(plan, bad=None):
    return "".join(f"{s:<8} PGM      RC={8 if s == bad else 0:04d}\n" for s in plan["steps"])


def report(lines):
    return "".join(f"@@STEP {k}@@\n{v}\n" for k, v in lines.items())


class ManifestTests(unittest.TestCase):
    def test_header_globals_match_manifest_and_ranges(self):
        for m in S.manifest():
            lo, hi = RANGES[m["family"]]
            declared = {}
            for h in m["headers"]:
                declared.update(header_globals(ROOT / h["source"]))
            wanted = {e["name"]: e["global"] for e in m["exports"]}
            self.assertEqual(declared, wanted, m["name"])
            self.assertTrue(all(lo <= g <= hi for g in wanted.values()), m["name"])
            self.assertEqual(len(set(wanted.values())), len(wanted))

    def test_ranges_do_not_overlap_and_sources_exist(self):
        seen = [e["global"] for m in S.manifest() for e in m["exports"]]
        self.assertEqual(len(seen), len(set(seen)))
        for m in S.manifest():
            self.assertTrue((ROOT / m["source"]).is_file())
            self.assertLessEqual(len(m["name"]), 8)

    def test_registry_lists_every_routine_number(self):
        reg = (ROOT / "packaging/architecture/global-number-registry.md").read_text("utf-8")
        for m in S.manifest():
            for e in m["exports"]:
                self.assertRegex(reg, rf"\b{e['name']}\b.*\b{e['global']}\b|\b{e['global']}\b.*\b{e['name']}\b")

    def test_every_module_routine_is_defined_in_its_source(self):
        for m in S.manifest():
            src = (ROOT / m["source"]).read_text("ascii")
            for e in m["exports"]:
                self.assertRegex(src, rf"(?m)^(LET|AND) {e['name']}\(", e["name"])

    def test_sources_use_no_site_names_and_fit_cards(self):
        for path in LIB.rglob("*"):
            if path.is_file() and path.suffix in (".bcpl", ".yaml", "") and path.name != "README.md":
                text = path.read_text("ascii")
                self.assertNotIn("HERC02", text, path)
                if path.suffix != ".yaml":          # sources and headers become 80-column cards
                    self.assertTrue(all(len(r) <= 78 for r in text.splitlines()), path)


class TestSourceTests(unittest.TestCase):
    def test_case_ids_are_unique_and_dense(self):
        for a in S.apps():
            ids = [int(x) for x in re.findall(r"CHECK\(ST, (\d+),", (ROOT / a["source"]).read_text("ascii"))]
            self.assertEqual(sorted(ids), list(range(1, len(ids) + 1)), a["name"])

    def test_known_values_in_tests_come_from_arithmetic(self):
        cvt = (LIB / "tests/tcvt.bcpl").read_text("ascii")
        for needle in ('"4294967295"', '"-2147483648"', '"FFFFFFFF"', "#X80000000"):
            self.assertIn(needle, cvt)
        self.assertEqual(2**32 - 1, 4294967295)
        self.assertEqual(-2**31, -2147483648)


class DeckTests(unittest.TestCase):
    def test_two_jobs_no_bootstrap_under_step_limit(self):
        t = tasks()
        self.assertEqual(list(t), ["BSL1A", "BSL1B"])
        for name, (deck, plan) in t.items():
            self.assertLessEqual(len(plan["steps"]), 255)
            for word in S.FORBIDDEN:
                self.assertNotRegex(deck, rf"PGM={word}\b")
            self.assertIn("HEADERS  DD DSN=&&HDRLIB", deck)
            self.assertIn("EXTRN BSLSTR", deck)
            self.assertIn("EXTRN BSLCVT", deck)

    def test_text_path_job_uses_ifox_and_direct_does_not_for_modules(self):
        t = tasks()
        self.assertIn("HM0", t["BSL1B"][1]["steps"])
        self.assertNotIn("HM0", t["BSL1A"][1]["steps"])

    def test_marker_labels_match_the_judged_run_labels(self):
        for name, (deck, plan) in tasks().items():
            for label in plan["oracle"][1]:
                self.assertIn(f"@@STEP {label}@@", deck)

    def test_expected_counts_equal_source_counts(self):
        for name, (_, plan) in tasks().items():
            exp = plan["oracle"][1]
            self.assertEqual(exp["RN0"], "BSL1 STRINGS PASS 132")
            self.assertEqual(exp["RN1"], "BSL1 CONVERSION PASS 130")


class JudgeTests(unittest.TestCase):
    def judge(self, plan, rpt, bad=None):
        S.check("BSL1A", plan, rpt, summary(plan, bad), None)

    def lines(self, plan, extra=None):
        out = {"RN0": plan["oracle"][1]["RN0"], "RN1": plan["oracle"][1]["RN1"]}
        out.update(extra or {})
        return report(out)

    def test_passes_when_all_zero_and_pass_lines(self):
        plan = tasks()["BSL1A"][1]
        self.judge(plan, self.lines(plan))

    def test_rejects_bad_step_missing_count_and_fail_lines(self):
        plan = tasks()["BSL1A"][1]
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan), bad="CM0")
        with self.assertRaises(Exception):
            self.judge(plan, report({"RN0": "BSL1 STRINGS PASS 131", "RN1": plan["oracle"][1]["RN1"]}))
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan, {"RN1": plan["oracle"][1]["RN1"] + "\nBSL1 FAIL 7"}))


if __name__ == "__main__":
    unittest.main()
