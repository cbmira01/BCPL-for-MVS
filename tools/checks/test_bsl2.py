"""Offline BSL.2 tests: manifest, registry, sources, test sources, name check, decks, judge. No MVS."""
import importlib.machinery
import importlib.util
import math
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "bcpl-standard-library"
sys.path.insert(0, str(Path(__file__).resolve().parent))


def load(name, filename):
    loader = importlib.machinery.SourceFileLoader(name, str(ROOT / "tools/checks" / filename))
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


S = load("run_bsl2_build", "run-bsl2-build")
NAMES = load("check_bsl_names", "check_bsl_names.py")
GLOBALS = re.compile(r"GLOBAL\s*\$\((.*?)\$\)", re.S)
# family ranges approved by the owner and recorded in the Global Number Registry
RANGES = {"conversion": (312, 319), "strings": (338, 349), "arrays": (391, 400), "mathematics": (434, 449)}
MASK = 0xFFFFFFFF
MATH_APPS = [f"BSLTM{k}" for k in range(1, 6)]
ARR_APPS = [f"BSLTA{k}" for k in range(1, 8)]
CASES = {"BSLTM1": 52, "BSLTM2": 56, "BSLTM3": 55, "BSLTM4": 56, "BSLTM5": 64,
         "BSLTA1": 15, "BSLTA2": 11, "BSLTA3": 13, "BSLTA4": 15, "BSLTA5": 13, "BSLTA6": 17,
         "BSLTA7": 17, "BSLTHDR": 19}


def source_of(prefix):
    return "".join((LIB / f"tests/{prefix}{k}.bcpl").read_text("ascii") for k in range(1, 8)
                   if (LIB / f"tests/{prefix}{k}.bcpl").exists())
MININT, MAXINT = -2**31, 2**31 - 1


def tasks():
    return S.prepare(S.N["CORE"]["load_config"]())


def all_modules():
    """The march 1 and 2 modules (BSL.3 modules are tested by test_bsl3)."""
    rows = yaml.safe_load((LIB / "modules.yaml").read_text("ascii"))["modules"]
    return [m for m in rows if m.get("march", 1) <= 2]


def summary(plan, bad=None):
    return "".join(f"{s:<8} PGM      RC={8 if s == bad else 0:04d}\n" for s in plan["steps"])


def report(lines):
    return "".join(f"@@STEP {k}@@\n{v}\n" for k, v in lines.items())


def s32(v):
    v &= MASK
    return v - 2**32 if v >= 2**31 else v


def number(text):
    text = text.strip()
    return s32(int(text[2:], 16)) if text.startswith("#X") else s32(int(text))


class ManifestTests(unittest.TestCase):
    def test_header_globals_match_manifest_and_ranges(self):
        for m in all_modules():
            lo, hi = RANGES[m["family"]]
            declared = {}
            for h in m["headers"]:
                declared.update(NAMES.header_globals(ROOT / h["source"]))
            wanted = {e["name"]: e["global"] for e in m["exports"]}
            self.assertEqual(declared, wanted, m["name"])
            self.assertTrue(all(lo <= g <= hi for g in wanted.values()), m["name"])

    def test_numbers_are_unique_and_filled_exactly(self):
        seen = [e["global"] for m in all_modules() for e in m["exports"]]
        self.assertEqual(len(seen), len(set(seen)))
        for family, (lo, hi) in RANGES.items():
            got = sorted(e["global"] for m in all_modules() if m["family"] == family for e in m["exports"])
            self.assertEqual(got, list(range(lo, hi + 1)), family)    # no spare number (M2)

    def test_registry_lists_every_routine_number(self):
        reg = (ROOT / "packaging/architecture/global-number-registry.md").read_text("utf-8")
        for m in all_modules():
            for e in m["exports"]:
                self.assertRegex(reg, rf"\| {e['name']} \| {e['global']} \|", e["name"])

    def test_every_module_routine_is_defined_in_its_source(self):
        for m in all_modules():
            src = (ROOT / m["source"]).read_text("ascii")
            for e in m["exports"]:
                self.assertRegex(src, rf"(?m)^(LET|AND) {e['name']}\(", e["name"])

    def test_sources_use_no_site_names_and_fit_cards(self):
        for path in LIB.rglob("*"):
            if path.is_file() and path.suffix in (".bcpl", ".yaml", "") and path.name != "README.md":
                text = path.read_text("ascii")
                self.assertNotIn("HERC02", text, path)
                if path.suffix != ".yaml":
                    self.assertTrue(all(len(r) <= 78 for r in text.splitlines()), path)

    def test_march_split_keeps_bsl1_unchanged(self):
        one = load("run_bsl1_build", "run-bsl1-build")
        self.assertEqual([m["name"] for m in one.manifest()], ["BSLSTR", "BSLCVT"])
        self.assertEqual([a["name"] for a in one.apps()], ["BSLTSTR", "BSLTCVT"])
        self.assertEqual([m["name"] for m in S.manifest()], ["BSLSTR", "BSLCVT", "BSLMATH", "BSLARR"])
        self.assertEqual([a["name"] for a in S.apps()], MATH_APPS + ARR_APPS + ["BSLTHDR"])

    def test_repeated_constants_agree_across_headers(self):
        seen = {}
        for path in (LIB / "include").iterdir():
            for block in re.findall(r"MANIFEST\s*\$\((.*?)\$\)", path.read_text("ascii"), re.S):
                for name, value in re.findall(r"(\w+)\s*=\s*(-?\w+)", block):
                    self.assertEqual(seen.setdefault(name, value), value, f"{name} in {path.name}")
        self.assertEqual(seen["BSLOK"], "0")
        self.assertEqual(seen["BSLINVAL"], "2")
        self.assertEqual(seen["BSLOVFL"], "3")

    def test_header_compat_program_includes_every_header_and_section(self):
        src = (LIB / "tests/thdr.bcpl").read_text("ascii")
        for member in ("BSLCHR", "BSLSTR", "BSLCVT", "BSLMATH", "BSLARR"):
            self.assertIn(f'GET "HEADERS({member})"', src)
        app = next(a for a in S.apps() if a["name"] == "BSLTHDR")
        self.assertEqual(app["sections"], ["BSLSTR", "BSLCVT", "BSLMATH", "BSLARR"])


class NameCheckTests(unittest.TestCase):
    def test_current_manifest_is_clean(self):
        reserved = NAMES.reserved_words(NAMES.LEX.read_text("ascii", "replace"))
        libhdr = NAMES.libhdr_names(NAMES.LIBHDR.read_text("ascii", "replace"))
        self.assertEqual(NAMES.check(all_modules(), reserved, libhdr), [])
        self.assertTrue({"ABS", "REM", "LSHIFT", "RSHIFT", "EQV", "NEQV", "VALOF", "TABLE"} <= reserved)
        self.assertTrue({"WRITES", "RESULT2", "MAXINT", "GETVEC"} <= libhdr)

    def test_bad_names_are_rejected(self):
        reserved = NAMES.reserved_words(NAMES.LEX.read_text("ascii", "replace"))
        libhdr = NAMES.libhdr_names(NAMES.LIBHDR.read_text("ascii", "replace"))
        base = all_modules()[2]

        def with_export(name, number=449):
            module = dict(base, exports=[e for e in base["exports"] if e["global"] != number]
                          + [{"name": name, "global": number}])
            return NAMES.check([module], reserved, libhdr)

        for bad, why in (("ABS", "reserved"), ("REM", "reserved"), ("WRITES", "LIBHDR"),
                         ("MAXINT", "LIBHDR"), ("TOOLONGNAME12", "11"), ("abc", "upper"), ("IMIN", "twice")):
            self.assertTrue(any(why in p for p in with_export(bad)), (bad, with_export(bad)))
        duplicate = dict(base, exports=base["exports"] + [{"name": "NEWONE", "global": 434}])
        self.assertTrue(any("G!434" in p for p in NAMES.check([duplicate], reserved, libhdr)))


class TestSourceTests(unittest.TestCase):
    def test_case_ids_are_unique_dense_and_literal(self):
        for a in S.apps():
            text = (ROOT / a["source"]).read_text("ascii")
            ids = [int(x) for x in re.findall(r"\b(?:CHECK|CK2)\(ST, (\d+),", text)]
            self.assertEqual(ids, list(range(1, len(ids) + 1)), a["name"])
            self.assertNotRegex(text, r"(?m)^\s*(FOR|WHILE|UNTIL)\b.*\bCHECK\(", a["name"])
            self.assertEqual(len(S.CHECKS.findall(text)), len(ids))

    def test_programs_stay_well_inside_the_compilers_workspace(self):
        """The first round A run failed: BSLTMATH (283 cases, 356 lines) gave 'Tree size 11248' and
        'Region too small' (error 145). The compiler's workspace is its fixed 16448-word stack minus
        3000 reserved words, 13448 words, shared by the parse tree (built first), the translator's
        name table and the OCODE buffer. Source tokens are a crude proxy for that storage. BSL.1's
        BSLTCVT (3909 tokens) is the largest program known to compile; every library section and
        test program of BSL.2 must stay under 55 percent of it, and the failing program is 4930."""
        def tokens(path):
            text = re.sub(r"(?m)//.*$", "", Path(path).read_text("ascii"))
            text = re.sub(r'"[^"]*"', " S ", text)
            return len(re.findall(r"#X[0-9A-F]+|\w+|:=|->|<=|>=|~=|<<|>>|/\\|\\/|[^\s\w]", text))
        reference = tokens(LIB / "tests/tcvt.bcpl")
        self.assertGreater(reference, 3800)
        for a in S.apps():
            self.assertLessEqual(tokens(ROOT / a["source"]), 0.55 * reference, a["name"])
        for m in all_modules():
            self.assertLessEqual(tokens(ROOT / m["source"]), 0.55 * reference, m["name"])

    def test_pass_line_literal_matches_manifest_and_failure_tag(self):
        for a in S.apps():
            text = (ROOT / a["source"]).read_text("ascii")
            self.assertIn(f'WRITES("{a["pass_prefix"]} ")', text, a["name"])
            self.assertIn('WRITES("BSL2 FAIL ")', text, a["name"])

    def test_math_expected_values_recomputed_independently(self):
        """Every constant-argument math case is re-evaluated from the contract text with plain
        Python integers (a different formulation from the generator that wrote the file)."""
        text = source_of("tm")

        def isqrt(n):
            r = 0
            while (r + 1) * (r + 1) <= n:
                r += 1 if n < 10**6 else 0
                if n >= 10**6:
                    return math.isqrt(n)
            return r

        def power(b, e):
            if e < 0:
                return 0, 2
            v = 1
            for _ in range(min(e, 70) if abs(b) > 1 else 0):
                v *= b
            if abs(b) <= 1:
                v = b ** e if e < 3 else (b if (b == -1 and e % 2) else (1 if b else 0))
            return (v, 0) if MININT <= v <= MAXINT else (0, 3)

        funcs = {
            "IGCD": lambda a, b: (0, 3) if math.gcd(a, b) > MAXINT else (math.gcd(a, b), 0),
            "ILCM": lambda a, b: (0, 0) if 0 in (a, b) else
            ((abs(a * b) // math.gcd(a, b), 0) if abs(a * b) // math.gcd(a, b) <= MAXINT else (0, 3)),
            "IPOW": power,
            "ISQRT": lambda n: (0, 2) if n < 0 else (isqrt(n), 0),
            "UDIV": lambda a, b: (0, 2) if b == 0 else ((a & MASK) // (b & MASK), 0),
            "UREM": lambda a, b: (0, 2) if b == 0 else ((a & MASK) % (b & MASK), 0),
        }
        checked = 0
        for m in re.finditer(r"CK2\(ST, (\d+), (\w+)\(([^)]*)\), ([^,]+), (\d)\)", text):
            n, name, args, want, code = m.groups()
            if name not in funcs:
                continue
            a = [number(x) for x in args.split(",")]
            if name in ("IGCD", "ILCM"):
                a = [abs(x) for x in a] if name == "IGCD" else a
            value, status = funcs[name](*a)
            self.assertEqual((s32(value), status), (number(want), int(code)), f"case {n} {name}{a}")
            checked += 1
        self.assertGreaterEqual(checked, 120)

    def test_boundary_values_present(self):
        math_src = source_of("tm")
        for needle in ("#X80000000", "2147483647", "IPOW(2, 31)", "IPOW(-2, 31)", "UDIV(-1, 3)", "BITCLZ(0)",
                       "BITSHL(1, 32)", "BITROTL(1, 32)", "ISQRT(2147483647)", "IGCD(#X80000000, 0)"):
            self.assertIn(needle, math_src)
        arr = source_of("ta")
        for needle in ("VECCOPY(V+1, V, 6)", "VECCOPY(V, V+1, 6)", "VECFILL(V, -1, 7)", "VECMIN(V, 0)", "GOK(W)"):
            self.assertIn(needle, arr)

    def test_array_cases_check_the_whole_area_and_the_guards(self):
        arr = source_of("ta")
        cases = len(re.findall(r"\bCHECK\(ST, \d+,", arr))
        self.assertEqual(len(re.findall(r"VEQ99\(V, (?:\d+, TABLE|0, 0\))", arr)), cases)
        self.assertEqual(len(re.findall(r"& GOK\(W\)\)", arr)), cases)
        self.assertEqual(len(re.findall(r"(?m)^   INIT\(W\)$", arr)), cases)


class DeckTests(unittest.TestCase):
    def test_two_jobs_no_bootstrap_under_step_limit(self):
        t = tasks()
        self.assertEqual(list(t), ["BSL2A", "BSL2B"])
        for name, (deck, plan) in t.items():
            self.assertLessEqual(len(plan["steps"]), 255)
            for word in S.FORBIDDEN:
                self.assertNotRegex(deck, rf"PGM={word}\b")
            self.assertIn("HEADERS  DD DSN=&&HDRLIB", deck)
            self.assertIn("EXTRN BSLMATH\n", deck)
            self.assertIn("EXTRN BSLARR\n", deck)
            self.assertIn("EXTRN BSLSTR,BSLCVT,BSLMATH,BSLARR\n", deck)

    def test_text_path_job_uses_ifox_and_direct_does_not_for_modules(self):
        t = tasks()
        self.assertIn("HM0", t["BSL2B"][1]["steps"])
        self.assertNotIn("HM0", t["BSL2A"][1]["steps"])

    def test_expected_counts_equal_source_counts(self):
        for name, (_, plan) in tasks().items():
            exp = plan["oracle"][1]
            names = MATH_APPS + ARR_APPS + ["BSLTHDR"]
            self.assertEqual(sorted(exp), sorted(f"RN{i}" for i in range(len(names))))
            for i, app in enumerate(names):
                self.assertTrue(exp[f"RN{i}"].endswith(f" PASS {CASES[app]}"), (app, exp[f"RN{i}"]))
            self.assertEqual(sum(CASES[a] for a in MATH_APPS), 283)
            self.assertEqual(sum(CASES[a] for a in ARR_APPS), 101)

    def test_judged_labels_are_written_by_real_steps_of_the_deck(self):
        """The BSL.1 first bench run failed because the judge looked for a label no step wrote.
        Here the labels come from the generated job deck itself: every judged label must be a
        marker the deck writes once, with a run step of that name, and a report assembled by
        walking the deck's own markers (not the oracle's keys) must satisfy the judge."""
        for name, (deck, plan) in tasks().items():
            written = re.findall(r"@@STEP (\w+)@@", deck)
            self.assertEqual(len(written), len(set(written)), f"{name}: a marker is written twice")
            for label in plan["oracle"][1]:
                self.assertEqual(written.count(label), 1, f"{name}: no marker step writes {label}")
                self.assertIn(label, plan["steps"], f"{name}: no step {label}")
            lines = {label: plan["oracle"][1].get(label, "") for label in written}
            rpt = report(lines)
            S.check(name, plan, rpt, summary(plan), None)
            segments = S.B["MAP"]["A"]["segments"](rpt)
            for label, line in plan["oracle"][1].items():
                self.assertIn(line, segments[label])

    def test_run_steps_follow_their_link_steps(self):
        for name, (deck, plan) in tasks().items():
            steps = plan["steps"]
            for i in range(len(S.apps())):
                self.assertLess(steps.index(f"LK{i}"), steps.index(f"RN{i}"))
                self.assertLess(steps.index(f"TB{i}"), steps.index(f"LK{i}"))


class IsolationTests(unittest.TestCase):
    def test_each_application_depends_only_on_its_own_chain_and_sections(self):
        for name, (deck, plan) in tasks().items():
            steps = plan["steps"]
            conds = {}
            for chunk in re.split(r"(?m)^(?=//\w+\s+EXEC\b)", deck):
                head = re.match(r"//(\w+)\s+EXEC\b", chunk)
                if head and head[1][:2] in ("CA", "TB", "LK", "RN", "MK"):
                    exec_text = re.split(r"(?m)^//\w+\s+DD\b", chunk)[0]
                    conds[head[1]] = re.findall(r"\(0,NE,(\w+)\)", exec_text)
            self.assertEqual(len(S.apps()) * 6, len(conds))   # CA TB LK RN and two markers each
            for step, deps in conds.items():
                self.assertTrue(1 <= len(deps) <= 8, (step, deps))
                self.assertEqual(len(deps), len(set(deps)))
                for dep in deps:
                    self.assertIn(dep, steps)
                    self.assertLess(steps.index(dep), steps.index(step), (step, dep))
                n = re.sub(r"\D", "", step)
                for dep in deps:                    # never another application's steps
                    self.assertTrue(dep.startswith("CM") or re.sub(r"\D", "", dep) == n, (step, dep))
            self.assertEqual(conds["CA0"], ["CM2"])
            self.assertEqual(conds["CA12"], ["CM0", "CM1", "CM2", "CM3"])
            self.assertEqual(conds["MKEN12"], ["CM0", "CM1", "CM2", "CM3", "CA12", "TB12", "LK12", "RN12"])

    def test_a_failing_compile_leaves_the_other_applications_runnable(self):
        deck, plan = tasks()["BSL2A"]
        failed = "CA0"
        dependent = [s for s in plan["steps"]
                     if failed in re.findall(r"\(0,NE,(\w+)\)", deck.split(f"//{s} ", 1)[1].split("\n//SYS")[0])]
        self.assertTrue(set(dependent) <= {"TB0", "LK0", "RN0", "MKRN0", "MKEN0"}, dependent)
        self.assertIn("RN0", dependent)

    def test_failure_report_shows_compiler_messages(self):
        report = "".join(f"line {i}\n" for i in range(300)) + "Error near line 283:  Region too small\n" + "end\n"
        lines = S.failure_lines(report, "CA0      CBRCOMP      RC=0008\nCM0 RC=0000\n")
        self.assertTrue(any("Region too small" in x for x in lines))
        self.assertTrue(any("RC=0008" in x for x in lines))
        self.assertLessEqual(len(lines), 170)


class JudgeTests(unittest.TestCase):
    def judge(self, plan, rpt, bad=None, name="BSL2A"):
        S.check(name, plan, rpt, summary(plan, bad), None)

    def lines(self, plan, extra=None):
        out = dict(plan["oracle"][1])
        out.update(extra or {})
        return report(out)

    def test_passes_when_all_zero_and_pass_lines(self):
        for name in ("BSL2A", "BSL2B"):
            plan = tasks()[name][1]
            self.judge(plan, self.lines(plan), name=name)

    def test_rejects_bad_step_missing_count_and_fail_lines(self):
        plan = tasks()["BSL2A"][1]
        exp = plan["oracle"][1]
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan), bad="CM2")
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan, {"RN0": "BSL2 MATH1 PASS 51"}))
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan, {"RN1": exp["RN1"] + "\nBSL2 FAIL 7"}))
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan, {"RN2": exp["RN2"] + "\n" + exp["RN2"]}))
        with self.assertRaises(Exception):
            self.judge(plan, report({k: v for k, v in exp.items() if k != "RN9"}))


if __name__ == "__main__":
    unittest.main()
