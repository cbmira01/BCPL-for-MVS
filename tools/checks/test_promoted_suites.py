"""Offline checks of the promoted suites: no MVS job is submitted."""
import json
import os
from pathlib import Path
import re
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/tests/run-promoted-suite"))
SCOPE = RUN["float_deck"].__globals__
LOAD = SCOPE["load"]


def offline_load(name):
    """Every loaded tool gets a dummy batch password (no config/dspal.local.yaml here)."""
    namespace = LOAD(name)
    compiler = namespace.get("COMPILER")
    if compiler is not None:
        compiler.core.batch_password = lambda config: "OFFLINE"
    return namespace


def decks():
    os.chdir(ROOT)
    SCOPE["load"] = offline_load
    try:
        config = offline_load("install-icint20g")["COMPILER"].core.load_config()
        with tempfile.TemporaryDirectory(dir=ROOT / "workarea") as work:
            out = Path(work)
            return {"float": RUN["float_deck"](out, config)[1],
                    "checking": RUN["checking_deck"](out, config)[1],
                    "build": RUN["build_deck_c"](out, config)[1],
                    "object": RUN["object_deck"](out, config)[1]}
    finally:
        SCOPE["load"] = LOAD


# The five suites this runner was first written for. The runner has since gained the
# NCC, core-diagnostics and BSL suites (NCC.3 to BSL.4); the older assertions below are
# scoped to the original five, and the later suites are checked by their own tests.
ORIGINAL = ("icint20-interp", "native-float", "native-checking",
            "native-compiler-build", "native-runtime-candidate")


class Manifests(unittest.TestCase):
    def test_every_suite_checks(self):
        for suite in RUN["IDS"]:
            self.assertEqual(RUN["checker"](suite), list(RUN["IDS"][suite]), suite)

    def test_case_counts(self):
        # native-checking grew from 12 to 30 cases in NCC.3 (registry suite 014 owns 30).
        self.assertEqual({k: len(RUN["IDS"][k]) for k in ORIGINAL},
                         {"icint20-interp": 42, "native-float": 5, "native-checking": 30,
                          "native-compiler-build": 8, "native-runtime-candidate": 17})
        self.assertTrue(set(ORIGINAL) <= set(RUN["IDS"]))

    def test_ids_unique_and_prefixed(self):
        prefixes = {"icint20-interp": "ii-", "native-float": "nf-", "native-checking": "nk-",
                    "native-compiler-build": "ncb-", "native-runtime-candidate": "nr-"}
        seen = set()
        for suite, ids in RUN["IDS"].items():
            for case in ids:
                self.assertNotIn(case, seen, case)  # unique across every promoted suite
                seen.add(case)
                if suite in prefixes:
                    self.assertTrue(case.startswith(prefixes[suite]), case)

    def test_retired_paths_are_not_named(self):
        for suite in RUN["IDS"]:
            text = str(RUN["manifest"](suite))
            for retired in ("BOOTHOST", "CAMBCOMP", "CBR6COMP", "ICINT19"):
                self.assertNotIn(retired, text, f"{suite} names {retired}")


class Decks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decks = decks()

    def test_compiler_runs_the_installed_image_only(self):
        counts = {"float": 4, "checking": 11, "object": 2}
        for name, expected in counts.items():
            text = self.decks[name]
            self.assertEqual(text.count("(RSTCOMP),DISP=SHR"), expected, name)
            jcl = "\n".join(l for l in text.splitlines() if l.startswith("//"))  # not the ICINT20 source
            for retired in ("CBR6COMP", "CAMBCOMP", "BOOTHOST", "ICINT19"):
                self.assertNotIn(retired, jcl, f"{name} names {retired}")
            self.assertNotIn("DISP=(NEW,KEEP)", text)
        build = self.decks["build"]
        self.assertEqual(build.count("(RSTCOMP),DISP=SHR"), 1)
        self.assertIn("//STGR     EXEC PGM=IEBGENER", build)
        self.assertNotIn("CBR6COMP", build)

    def test_native_programs_link_installed_objects(self):
        text = self.decks["checking"]
        self.assertNotIn("MAINASM", text)
        self.assertNotIn("MAINOBJ", text)
        self.assertEqual(text.count(" INCLUDE OBJ(BCPLMAIN)\n"), 11)
        for name in ("float", "object"):
            self.assertIn("INCLUDE OBJ(BCPLMAIN)", self.decks[name])
            self.assertIn("HERC02.BCPL.BOOT.OBJ", self.decks[name])

    def test_jcl_records_fit(self):
        for name, text in self.decks.items():
            self.assertTrue(all(len(l) <= (71 if l.startswith("//") else 80) for l in text.splitlines()), name)
            self.assertTrue(text.rstrip().endswith("//"), name)

    def test_build_deck_links_the_native_compiler_but_never_runs_it(self):
        text = self.decks["build"]
        self.assertEqual(len(re.findall(r"(?m)^//LNK[TD] +EXEC PGM=IEWL", text)), 2)
        self.assertNotIn("PGM=*.LNK", text)  # the linked module is never executed

    def test_checking_step_list_drops_only_the_private_main(self):
        ns = LOAD("run-cbr7-native")
        steps = RUN["checking_steps"](ns)
        self.assertNotIn("MAINASM", steps)
        self.assertEqual(len(steps), len(ns["expected_steps"]()) - 1)


class Judging(unittest.TestCase):
    def test_float_cases_follow_check_lines_and_steps(self):
        ns = LOAD("run-cbr6-native")
        text = "".join(f"PASS JOB 9 {s} {l}: 5/5 records match\n" for s in ("CBR6OPS", "CBR6EXP")
                       for l in ("textual CODE", "direct SYSGO"))
        receipt = "\n".join(f"  {s} X RC=0000" for s in ns["expected_steps"]()) + "\n"
        original = RUN["judge_float"].__globals__["captured"]
        RUN["judge_float"].__globals__["captured"] = lambda *a: text
        try:
            with tempfile.TemporaryDirectory(dir=ROOT / "workarea") as work:
                out = Path(work)
                self.assertEqual({v[0] for v in RUN["judge_float"](ns, 9, "", receipt, out).values()}, {"PASS"})
                bad = receipt.replace("RD1 X RC=0000", "RD1 X RC=0012")
                self.assertEqual(RUN["judge_float"](ns, 9, "", bad, out)["nf-ops-direct"][0], "FAIL")
                self.assertEqual(RUN["judge_float"](ns, 9, "", bad, out)["nf-ops-text"][0], "PASS")
        finally:
            RUN["judge_float"].__globals__["captured"] = original

    def test_checking_cases_use_the_cbr7_analyzer(self):
        ns = LOAD("run-cbr7-native")
        self.assertEqual(RUN["checking_case_id"]("N", "D"), "nk-plain-direct")
        self.assertEqual(RUN["checking_case_id"]("CK", "T"), "nk-ck-text")
        ids = [RUN["checking_case_id"](label, arm) for _, arm, _, label, _, _ in ns["cases"]()]
        # the original twelve cases lead the list; NCC.3 appended the nk-rb-* cases after them
        self.assertEqual(ids + ["nk-frames-agree"], list(RUN["IDS"]["native-checking"])[:12])


class ObjectJudging(unittest.TestCase):
    def test_check_receipt_gets_its_keyword_only_argument(self):
        ns = LOAD("run-cbr5-object")
        seen = {}

        def fake(job, report, receipt, out=None, *, private):
            seen["private"] = private
            print(f"PASS JOB {job} T object: ok\nPASS JOB {job} D object: ok\n"
                  f"PASS JOB {job} native output: both programs printed A0")

        ns["check_receipt"] = fake
        receipt = "\n".join(f"  {s} X RC=0000" for s in ("ASM", "LKED", "TEXT", "ASAPP", "HEXASM", "HEXLINK",
                                                      "HEXT", "LINKT", "DIRECT", "HEXD", "LINKD", "RUNT", "RUND"))
        with tempfile.TemporaryDirectory(dir=ROOT / "workarea") as work:
            results = RUN["judge_object"](ns, 7, "", receipt, Path(work))
        self.assertIs(seen["private"], False)
        self.assertEqual({v[0] for v in results.values()}, {"PASS"}, results)

    def test_saved_job_reads_evidence(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "workarea") as work:
            folder = Path(work)
            (folder / "CBR5OBJ.summary").write_text("JOB 12 CBR5OBJ\n")
            (folder / "CBR5OBJ.report").write_text("report")
            self.assertEqual(RUN["saved_job"](folder, "CBR5OBJ"), (12, "report", "JOB 12 CBR5OBJ\n"))


class Coordinator(unittest.TestCase):
    COORD = runpy.run_path(str(ROOT / "tools/tests/run-project-regressions"))

    def test_registered_with_the_runner_identities(self):
        suites = self.COORD["SUITES"]
        first = suites.index(ORIGINAL[0])
        self.assertEqual(suites[first:first + len(ORIGINAL)], ORIGINAL)  # registered together, in order
        for suite, ids in RUN["IDS"].items():
            self.assertIn(suite, suites)
            self.assertEqual(self.COORD["promoted_cases"](suite), list(ids))
            self.assertEqual(self.COORD["suite_command"](suite, {}, None, False)[-3:],
                             [str(ROOT / "tools/tests/run-promoted-suite"), suite, "--run"])

    def test_parse_reads_summary_and_fails_closed(self):
        suite = "native-float"
        root = ROOT / "workarea/promoted-suites" / suite
        root.mkdir(parents=True, exist_ok=True)
        ids = list(RUN["IDS"][suite])
        with tempfile.TemporaryDirectory(dir=root) as work:
            cases = [{"id": i, "status": "PASS"} for i in ids]
            payload = {"schema": 1, "suite": suite, "status": "PASS", "jobs": {"CBR6NAT": 1},
                       "counts": {"PASS": len(ids), "FAIL": 0}, "cases": cases}
            (Path(work) / "summary.json").write_text(json.dumps(payload))
            log = f"PROMOTED SUITE EVIDENCE: {work}\n"
            parse = self.COORD["parse_promoted"]
            self.assertEqual(parse(log, suite, ids, 0)["status"], "PASS")
            with self.assertRaises(ValueError):
                parse(log, suite, ids, 1)
            with self.assertRaises(ValueError):
                parse(log, suite, list(reversed(ids)), 0)
            with self.assertRaises(ValueError):
                parse(log.replace(suite, "native-checking"), suite, ids, 0)


if __name__ == "__main__":
    unittest.main()
