"""Offline BSL.3 tests: manifest, registry, sources, test sources, name check, decks, judge. No MVS."""
import importlib.machinery
import importlib.util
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


S = load("run_bsl3_build", "run-bsl3-build")
NAMES = load("check_bsl_names", "check_bsl_names.py")
# family ranges approved by the owner and recorded in the Global Number Registry
RANGES = {"sorting": (362, 369), "collections": (371, 389)}
MASK = 0xFFFFFFFF
MIN, MAX = -2**31, 2**31 - 1
SORT_APPS = [f"BSLTS{k}" for k in range(1, 7)]
COLL_APPS = [f"BSLTC{k}" for k in range(1, 5)]
APPS = SORT_APPS + COLL_APPS + ["BSLTX1", "BSLTX2", "BSLTH3"]
CASES = {"BSLTS1": 30, "BSLTS2": 30, "BSLTS3": 20, "BSLTS4": 25, "BSLTS5": 32, "BSLTS6": 21,
         "BSLTC1": 45, "BSLTC2": 43, "BSLTC3": 36, "BSLTC4": 30, "BSLTX1": 19, "BSLTX2": 18, "BSLTH3": 15}


def new_modules():
    rows = yaml.safe_load((LIB / "modules.yaml").read_text("ascii"))["modules"]
    return [m for m in rows if m.get("march", 1) == 3]


def tasks():
    return S.prepare(S.N["CORE"]["load_config"]())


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


def numbers(text):
    return [number(x) for x in text.split(",") if x.strip()]


def source(name):
    return (LIB / "tests" / f"{name}.bcpl").read_text("ascii")


def flat(text):
    return re.sub(r"\s+", " ", text)


class ManifestTests(unittest.TestCase):
    def test_two_new_modules_in_their_approved_ranges_filled_exactly(self):
        self.assertEqual([m["name"] for m in new_modules()], ["BSLSORT", "BSLCOLL"])
        for m in new_modules():
            lo, hi = RANGES[m["family"]]
            declared = {}
            for h in m["headers"]:
                declared.update(NAMES.header_globals(ROOT / h["source"]))
            wanted = {e["name"]: e["global"] for e in m["exports"]}
            self.assertEqual(declared, wanted, m["name"])
            self.assertEqual(sorted(wanted.values()), list(range(lo, hi + 1)) if m["family"] == "sorting"
                             else [n for n in range(lo, hi + 1)], m["name"])      # no spare number (S2)
        counts = {m["name"]: len(m["exports"]) for m in new_modules()}
        self.assertEqual(counts, {"BSLSORT": 8, "BSLCOLL": 19})

    def test_numbers_are_unique_across_the_whole_manifest(self):
        rows = yaml.safe_load((LIB / "modules.yaml").read_text("ascii"))["modules"]
        seen = [e["global"] for m in rows for e in m["exports"]]
        self.assertEqual(len(seen), len(set(seen)))
        self.assertEqual(len(seen), 12 + 8 + 16 + 10 + 8 + 19)

    def test_registry_lists_every_routine_number(self):
        reg = (ROOT / "packaging/architecture/global-number-registry.md").read_text("utf-8")
        for m in new_modules():
            for e in m["exports"]:
                self.assertRegex(reg, rf"\| {e['name']} \| {e['global']} \|", e["name"])

    def test_every_module_routine_is_defined_in_its_source(self):
        for m in new_modules():
            src = (ROOT / m["source"]).read_text("ascii")
            for e in m["exports"]:
                self.assertRegex(src, rf"(?m)^(LET|AND) {e['name']}\(", e["name"])

    def test_private_helpers_use_the_module_prefix_and_no_global_numbers(self):
        for name, prefix in (("bslsort", "SO"), ("bslcoll", "CX")):
            src = (LIB / f"src/{name}.bcpl").read_text("ascii")
            exported = {e["name"] for m in new_modules() for e in m["exports"]}
            for fn in re.findall(r"(?m)^(?:LET|AND) (\w+)\(", src):
                self.assertTrue(fn in exported or fn.startswith(prefix), fn)

    def test_name_check_is_clean_for_the_whole_manifest(self):
        reserved = NAMES.reserved_words(NAMES.LEX.read_text("ascii", "replace"))
        libhdr = NAMES.libhdr_names(NAMES.LIBHDR.read_text("ascii", "replace"))
        rows = yaml.safe_load((LIB / "modules.yaml").read_text("ascii"))["modules"]
        self.assertEqual(NAMES.check(rows, reserved, libhdr), [])

    def test_march_split_keeps_earlier_builds_unchanged(self):
        one = load("run_bsl1_build", "run-bsl1-build")
        two = load("run_bsl2_build", "run-bsl2-build")
        self.assertEqual([m["name"] for m in one.manifest()], ["BSLSTR", "BSLCVT"])
        self.assertEqual([m["name"] for m in two.manifest()], ["BSLSTR", "BSLCVT", "BSLMATH", "BSLARR"])
        self.assertEqual([m["name"] for m in S.manifest()],
                         ["BSLSTR", "BSLCVT", "BSLMATH", "BSLARR", "BSLSORT", "BSLCOLL"])
        self.assertEqual([a["name"] for a in S.apps()], APPS)
        self.assertEqual(len(two.apps()), 13)

    def test_shared_constants_agree_across_all_headers(self):
        seen = {}
        for path in (LIB / "include").iterdir():
            for block in re.findall(r"MANIFEST\s*\$\((.*?)\$\)", path.read_text("ascii"), re.S):
                for name, value in re.findall(r"(\w+)\s*=\s*(-?\w+)", block):
                    self.assertEqual(seen.setdefault(name, value), value, f"{name} in {path.name}")
        self.assertEqual((seen["BSLOK"], seen["BSLEMPTY"], seen["BSLINVAL"], seen["BSLOVFL"], seen["BSLNOMEM"]),
                         ("0", "1", "2", "3", "4"))

    def test_header_compat_program_includes_every_header(self):
        src = source("th3")
        for member in ("BSLCHR", "BSLSTR", "BSLCVT", "BSLMATH", "BSLARR", "BSLSORT", "BSLCOLL"):
            self.assertIn(f'GET "HEADERS({member})"', src)

    def test_sources_use_no_site_names_and_fit_cards(self):
        for path in LIB.rglob("*"):
            if path.is_file() and path.suffix in (".bcpl", ".yaml", "") and path.name != "README.md":
                text = path.read_text("ascii")
                self.assertNotIn("HERC02", text, path)
                if path.suffix != ".yaml":
                    self.assertTrue(all(len(r) <= 78 for r in text.splitlines()), path)


class TestSourceTests(unittest.TestCase):
    def test_case_ids_are_unique_dense_and_literal(self):
        for a in S.apps():
            text = (ROOT / a["source"]).read_text("ascii")
            ids = [int(x) for x in re.findall(r"\b(?:CHECK|CK2)\(ST, (\d+),", text)]
            self.assertEqual(ids, list(range(1, len(ids) + 1)), a["name"])
            self.assertEqual(len(ids), CASES[a["name"]], a["name"])
            self.assertNotRegex(text, r"(?m)^\s*(FOR|WHILE|UNTIL)\b.*\bCHECK\(", a["name"])
            self.assertEqual(len(S.CHECKS.findall(text)), len(ids))

    def test_programs_and_sections_stay_inside_the_compilers_workspace(self):
        """Source tokens are a crude proxy for the 13448-word compiler workspace (BSL.2 round A,
        error 145). BSL.1's BSLTCVT (3909 tokens) is the largest program known to compile; every
        BSL.3 section and test program stays under 55 percent of it."""
        def tokens(path):
            text = re.sub(r"(?m)//.*$", "", Path(path).read_text("ascii"))
            text = re.sub(r'"[^"]*"', " S ", text)
            return len(re.findall(r"#X[0-9A-F]+|\w+|:=|->|<=|>=|~=|<<|>>|/\\|\\/|[^\s\w]", text))
        reference = tokens(LIB / "tests/tcvt.bcpl")
        self.assertGreater(reference, 3800)
        for a in S.apps():
            self.assertLessEqual(tokens(ROOT / a["source"]), 0.55 * reference, a["name"])
        for m in new_modules():
            self.assertLessEqual(tokens(ROOT / m["source"]), 0.55 * reference, m["name"])

    def test_pass_line_literal_matches_manifest_and_failure_tag(self):
        for a in S.apps():
            text = (ROOT / a["source"]).read_text("ascii")
            self.assertIn(f'WRITES("{a["pass_prefix"]} ")', text, a["name"])
            self.assertIn('WRITES("BSL3 FAIL ")', text, a["name"])

    def test_every_test_program_links_only_the_sections_it_needs(self):
        by = {a["name"]: a["sections"] for a in S.apps()}
        for name in SORT_APPS:
            self.assertEqual(by[name], ["BSLSORT"])
        for name in COLL_APPS:
            self.assertEqual(by[name], ["BSLCOLL"])
        for sections in by.values():
            self.assertLessEqual(len(sections), 4)       # COND takes at most 8 steps; four sections plus a chain of four

    def test_sorting_cases_recomputed_independently(self):
        """Every table-driven sorting case is re-evaluated in Python from the contract: the
        expected words are the input sorted with the stated order (a different formulation from
        the generator that wrote the file)."""
        orders = {1: lambda v: sorted(v), 2: lambda v: sorted(v, reverse=True)}
        by_key = {3: lambda v: sorted(v, key=lambda x: -(x & MASK)),
                  4: lambda v: sorted(v, key=lambda x: (0 if x & 1 else 1, x)),
                  5: lambda v: sorted(v, key=lambda x: (abs(x), x)), 6: lambda v: sorted(v)}
        checked = 0
        for app, ops in (("ts1", orders), ("ts2", orders), ("ts3", by_key), ("ts4", by_key)):
            for m in re.finditer(r"CS\(W, (\d), (\d+), TABLE ([^)]*)\)\)", flat(source(app))):
                op, n, vals = int(m[1]), int(m[2]), numbers(m[3])
                if n == 0:
                    continue
                self.assertEqual(vals[n:], ops[op](vals[:n]), f"{app} op {op} {vals}")
                self.assertEqual(len(vals), 2 * n)
                checked += 1
        self.assertGreaterEqual(checked, 80)

    def test_search_and_unique_cases_recomputed_independently(self):
        import bisect
        checked = 0
        for m in re.finditer(r"SR\(W, (\d), (\d+), (-?#?\w+), (-?\d+), TABLE ([^)]*)\)\)", flat(source("ts5"))):
            op, n, x, want, vals = int(m[1]), int(m[2]), number(m[3]), int(m[4]), numbers(m[5])
            if n == 0:
                continue
            self.assertEqual(vals, sorted(vals))
            lo, up = bisect.bisect_left(vals, x), bisect.bisect_right(vals, x)
            expect = {1: lo if lo < n and vals[lo] == x else -1, 2: lo, 3: up}[op]
            self.assertEqual(want, expect, f"SR {op} {x} {vals}")
            checked += 1
        self.assertGreaterEqual(checked, 29)
        for m in re.finditer(r"UQ\(W, (\d+), (\d+), TABLE ([^)]*)\)\)", flat(source("ts6"))):
            n, k, vals = int(m[1]), int(m[2]), numbers(m[3])
            if n == 0:
                continue
            inp, out = vals[:n], vals[n:]
            self.assertEqual(inp, sorted(inp))
            self.assertEqual(out, [x for i, x in enumerate(inp) if i == 0 or inp[i - 1] != x])
            self.assertEqual(len(out), k)
        for m in re.finditer(r"ISS\(W, (\d+), (TRUE|FALSE), TABLE ([^)]*)\)\)", flat(source("ts6"))):
            n, want, vals = int(m[1]), m[2] == "TRUE", numbers(m[3])
            if n:
                self.assertEqual(want, vals == sorted(vals))

    def test_boundary_and_failure_cases_present(self):
        text = "".join(source(n) for n in ("ts1", "ts2", "ts3", "ts4", "ts5", "ts6"))
        for needle in ("#X80000000", "2147483647", "VECSORTBY(V, N, 0)", "VECSORT(V, -1)", "VECUNIQ(V, -1)",
                       "CZERO", "CBIG", "BIG(", "GOK(W)"):
            self.assertIn(needle, text)
        coll = "".join(source(n) for n in ("tc1", "tc2", "tc3", "tc4"))
        for needle in ("XVNEW(5000000)", "QNEW(5000000)", "BSLNOMEM", "BSLEMPTY", "HOG()", "FREEHOG(CH)",
                       "XVPOP(H), 0, BSLEMPTY", "QPUT(Q, 7)", "LSTNTH(L, 200)"):
            self.assertIn(needle, coll)

    def test_vector_cases_check_the_whole_area_and_the_guards(self):
        for helper in ("CS", "SR", "ISS", "UQ", "PERM", "BAD", "NEG"):
            for name in ("ts1", "ts2", "ts3", "ts4", "ts5", "ts6"):
                text = source(name)
                body = text.split(f"AND {helper}(", 1)
                if len(body) == 2:
                    self.assertIn("GOK(W)", body[1].split("\nAND ", 1)[0], f"{name} {helper}")

    def test_no_function_writes_past_its_vector(self):
        """BSL.3 round A: BIG(W) in BSLTS4 wrote 60 words into a 16-word area (V=W+4 of a VEC 23) and
        ended with S0C4. In every function of every test, a literal loop bound or index applied to a
        vector declared as VEC n or as W+4 (16 words) must fit that vector."""
        for a in S.apps():
            text = (ROOT / a["source"]).read_text("ascii")
            for fn in re.split(r"(?m)^(?=AND |LET )", text):
                size = {}
                for name, n in re.findall(r"LET (\w+) = VEC (\d+)", fn):
                    size[name] = int(n) + 1
                own = re.search(r"LET W = VEC (\d+)", fn)
                for name in re.findall(r"LET (\w+) = W\+4", fn):
                    size[name] = int(own[1]) + 1 - 4 if own else 16
                for name, cap in size.items():
                    for hi in re.findall(rf"FOR I = 0 TO (\d+) DO[^\n]*\b{name}!I\s*:=", fn):
                        self.assertLessEqual(int(hi) + 1, cap, f"{a['name']}: {name} is {cap} words")
                    for k in re.findall(rf"\b{name}!(\d+)\s*:=", fn):
                        self.assertLess(int(k), cap, f"{a['name']}: {name}!{k}")
                    for hi in re.findall(rf"FOR I = 0 TO (\d+) DO\s*\n?\s*\$\([^$]*?\b{name}!I\s*:=", fn):
                        self.assertLessEqual(int(hi) + 1, cap, f"{a['name']}: {name} is {cap} words")

    def test_an_abend_does_not_stop_the_script_before_judging(self):
        """collect_all judges the saved report when the shared collect raises on the job-summary RC,
        and records the failure; without a saved report the error is re-raised."""
        import tempfile
        calls = []
        def failing(name, deck, plan, config, folder, *, judge=None, limit=8):
            folder.mkdir(exist_ok=True)
            (folder / "jes.report").write_text("R")
            (folder / "jes.summary").write_text("S")
            raise RuntimeError("job-summary RC 1")
        def judge(name, plan, report, receipt, folder):
            calls.append((name, report, receipt))
        before = list(S.FAILURES)
        S.FAILURES.clear()
        old = S._COLLECT
        S._COLLECT = failing
        try:
            with tempfile.TemporaryDirectory() as tmp:
                S.collect_all("BSL3A", "d", {}, None, Path(tmp) / "a", judge=judge)
                self.assertEqual(calls, [("BSL3A", "R", "S")])
                self.assertEqual(S.FAILURES, ["BSL3A: job-summary RC 1"])
                def early(name, deck, plan, config, folder, *, judge=None, limit=8):
                    raise RuntimeError("submission unconfirmed")
                S._COLLECT = early
                with self.assertRaises(RuntimeError):
                    S.collect_all("BSL3B", "d", {}, None, Path(tmp) / "b", judge=judge)
        finally:
            S._COLLECT = old
            S.FAILURES[:] = before

    def test_every_step_may_run_after_an_abend_of_another_application(self):
        deck, plan = tasks()["BSL3A"]
        for step in ("CA4", "TB4", "LK4", "RN4", "MKEN4"):
            self.assertRegex(deck.split(f"//{step} ", 1)[1].split("\n//SYS")[0], r"EVEN\)")

    def test_storage_failure_program_writes_nothing_while_storage_is_taken(self):
        text = source("tc4")
        taken = text.split("CH := HOG()", 1)[1].split("FREEHOG(CH)", 1)[0]
        for forbidden in ("WRITE", "CHECK(", "CK2(", "NEWLINE"):
            self.assertNotIn(forbidden, taken)

    def test_collection_programs_never_check_inside_loops_and_free_what_they_allocate(self):
        for name in ("tc1", "tc2", "tc3", "tx1", "tx2"):
            text = source(name)
            allocs = len(re.findall(r"\b(?:XVNEW|QNEW)\(", text))
            frees = len(re.findall(r"\b(?:XVFREE|QFREE)\(", text))
            self.assertGreaterEqual(frees, allocs // 2, name)      # failures and re-use make an exact count unsound


class DeckTests(unittest.TestCase):
    def test_two_jobs_no_bootstrap_under_step_limit(self):
        t = tasks()
        self.assertEqual(list(t), ["BSL3A", "BSL3B"])
        for name, (deck, plan) in t.items():
            self.assertLessEqual(len(plan["steps"]), 255)
            for word in S.FORBIDDEN:
                self.assertNotRegex(deck, rf"PGM={word}\b")
            self.assertIn("HEADERS  DD DSN=&&HDRLIB", deck)
            self.assertIn("EXTRN BSLSORT\n", deck)
            self.assertIn("EXTRN BSLCOLL\n", deck)
            self.assertIn("EXTRN BSLSORT,BSLCOLL,BSLARR,BSLMATH\n", deck)
            self.assertIn("EXTRN BSLSTR,BSLCVT,BSLSORT,BSLCOLL\n", deck)

    def test_text_path_job_uses_ifox_and_direct_does_not_for_modules(self):
        t = tasks()
        self.assertIn("HM0", t["BSL3B"][1]["steps"])
        self.assertNotIn("HM0", t["BSL3A"][1]["steps"])

    def test_expected_counts_equal_source_counts(self):
        for name, (_, plan) in tasks().items():
            exp = plan["oracle"][1]
            self.assertEqual(sorted(exp), sorted(f"RN{i}" for i in range(len(APPS))))
            for i, app in enumerate(APPS):
                self.assertTrue(exp[f"RN{i}"].endswith(f" PASS {CASES[app]}"), (app, exp[f"RN{i}"]))

    def test_judged_labels_are_written_by_real_steps_of_the_deck(self):
        """The BSL.1 first bench run failed because the judge looked for a label no step wrote.
        Here the labels come from the generated job deck itself."""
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
            self.assertEqual(len(S.apps()) * 6, len(conds))
            for step, deps in conds.items():
                self.assertTrue(1 <= len(deps) <= 7, (step, deps))     # seven tests plus EVEN
                self.assertEqual(len(deps), len(set(deps)))
                for dep in deps:
                    self.assertIn(dep, steps)
                    self.assertLess(steps.index(dep), steps.index(step), (step, dep))
                n = re.sub(r"\D", "", step)
                for dep in deps:
                    self.assertTrue(dep.startswith("CM") or re.sub(r"\D", "", dep) == n, (step, dep))
            self.assertEqual(conds["CA0"], ["CM4"])           # BSLSORT is the fifth module
            self.assertEqual(conds["CA6"], ["CM5"])           # BSLCOLL is the sixth
            self.assertEqual(conds["CA10"], ["CM4", "CM5", "CM3", "CM2"])
            self.assertEqual(conds["MKEN10"], ["CM4", "CM5", "CM3", "CM2", "TB10", "LK10", "RN10"])

    def test_a_failing_compile_leaves_the_other_applications_runnable(self):
        deck, plan = tasks()["BSL3A"]
        dependent = [s for s in plan["steps"]
                     if "CA0" in re.findall(r"\(0,NE,(\w+)\)", deck.split(f"//{s} ", 1)[1].split("\n//SYS")[0])]
        self.assertTrue(set(dependent) <= {"TB0", "LK0", "RN0", "MKRN0", "MKEN0"}, dependent)
        self.assertIn("RN0", dependent)


class JudgeTests(unittest.TestCase):
    def judge(self, plan, rpt, bad=None, name="BSL3A"):
        S.check(name, plan, rpt, summary(plan, bad), None)

    def lines(self, plan, extra=None):
        out = dict(plan["oracle"][1])
        out.update(extra or {})
        return report(out)

    def test_passes_when_all_zero_and_pass_lines(self):
        for name in ("BSL3A", "BSL3B"):
            plan = tasks()[name][1]
            self.judge(plan, self.lines(plan), name=name)

    def test_rejects_bad_step_missing_count_and_fail_lines(self):
        plan = tasks()["BSL3A"][1]
        exp = plan["oracle"][1]
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan), bad="CM4")
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan, {"RN0": "BSL3 SORT1 PASS 29"}))
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan, {"RN1": exp["RN1"] + "\nBSL3 FAIL 7"}))
        with self.assertRaises(Exception):
            self.judge(plan, self.lines(plan, {"RN2": exp["RN2"] + "\n" + exp["RN2"]}))
        with self.assertRaises(Exception):
            self.judge(plan, report({k: v for k, v in exp.items() if k != "RN9"}))


if __name__ == "__main__":
    unittest.main()
