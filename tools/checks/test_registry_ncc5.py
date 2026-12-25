"""Offline NCC.5 suite 021 dispatch and verdict tests. No MVS access."""
from pathlib import Path
import contextlib
import io
import json
import re
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ncc3_registry as nc3                      # noqa: E402
import test_ncc5_judge as T                      # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUN = runpy.run_path(str(ROOT / "tools/tests/run-promoted-suite"))
COORD = runpy.run_path(str(ROOT / "tools/tests/run-project-regressions"))
JOBS = nc3.BUILD_JOBS


def config():
    return runpy.run_path(str(ROOT / "tools/checks/prepare-ncc1-startup.py"))["CORE"]["load_config"]()


class Registration(unittest.TestCase):
    def test_inventory_one_job_per_identity(self):
        ids = RUN["IDS"][nc3.BUILD]
        self.assertEqual(ids, ("nc5-library", "nc5-applications", "nc5-rebuild", "nc5-source-change"))
        self.assertEqual(nc3.expected_jobs(ids), list(JOBS))
        self.assertEqual(RUN["selection"](nc3.BUILD, ids), ids)
        self.assertEqual(RUN["selection"](nc3.BUILD, ["nc5-rebuild"]), ("nc5-rebuild",))

    def test_no_bootstrap_prerequisites(self):
        self.assertNotIn("rstcomp", nc3.BUILD_REQUIRES.split())
        self.assertNotIn("icint20g", nc3.BUILD_REQUIRES.split())

    def test_fixture_scripts_exist(self):
        for script in RUN["FIXTURE_SCRIPTS"][nc3.BUILD]:
            self.assertTrue((ROOT / script).is_file(), script)

    def test_decks_are_the_checked_in_jobs_with_a_redacted_card(self):
        out = Path(tempfile.mkdtemp(dir=ROOT / "tools/checks"))
        try:
            got = list(nc3.decks(config(), out, nc3.IDS[nc3.BUILD]))
        finally:
            out.rmdir()
        self.assertEqual([g[0] for g in got], list(JOBS))
        for name, deck, plan, limit in got:
            self.assertTrue(deck.startswith(f"//{name} "), name)
            self.assertEqual(deck.count("PASSWORD="), 1)
            self.assertEqual(limit, 4 if name == "NCCRT" else 0)
            self.assertEqual(plan["steps"], T.J.STEP.findall(T.body(name)))
            long = [l for l in deck.splitlines() if len(l) > (71 if l.startswith("//") else 80)]
            self.assertEqual([l[:20] for l in long if "PASSWORD=" not in l], [], name)  # the card is redacted by run()
            RUN["check_jcl"](re.sub(r"(?m)^(// +USER=[^,\n]+,PASSWORD=)[^,\n]+,", r"\g<1>REDACTED,", deck), plan["steps"])


class Verdicts(unittest.TestCase):
    def judge(self, job, probe="", **kw):
        plan = {"steps": T.J.STEP.findall(T.body(job)), "body": T.body(job)}
        receipt = f"JOB   750 {job}\nJOB RESULT: SUCCESS\n" + T.summary(job, kw.get("bad"))
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "job.txt").write_text("750\n")
            return nc3.judge(job, plan, T.report(job, probe, **{k: v for k, v in kw.items() if k != "bad"}),
                             receipt, Path(tmp))

    def test_predicted_results_pass(self):
        for job, probe in (("NCCRT", ""), ("NCCAPP", ""), ("NCCREB", "COMPILATION SUCCESSFUL"),
                           ("NCCMOD", "COMPILATION SUCCESSFUL NCC5MOD")):
            self.assertEqual(self.judge(job, probe), {nc3.GROUPS[job][0]: ("PASS", "")}, job)

    def test_failures_are_reported_per_identity(self):
        for job, probe, kw in (("NCCRT", "", {"lib": False}), ("NCCAPP", "", {"twice": True}),
                               ("NCCMOD", "COMPILATION SUCCESSFUL", {}), ("NCCREB", "", {"bad": "G2BC"})):
            (status, reason), = self.judge(job, probe, **kw).values()
            self.assertEqual(status, "FAIL", job)
            self.assertTrue(reason, job)


class Inputs(unittest.TestCase):
    """A clean rebuild deletes workarea/, so a suite must not read its inputs from there (found at the first gate)."""

    def test_job606_image_comes_from_the_committed_seed(self):
        apps = runpy.run_path(str(ROOT / "tools/checks/run-ncc2-apps"))
        self.assertEqual(apps["IMAGE"], ROOT / "native-cambridge-compiler/seed/ncc2-job606.intcode")
        self.assertTrue(apps["candidate"](apps["IMAGE"]))   # the digest is checked inside

    def test_suite_020_decks_prepare_without_any_workarea_run_folder(self):
        text = (ROOT / "tools/tests/ncc3_registry.py").read_text()
        self.assertIn('apps["candidate"](apps["IMAGE"])', text)
        out = Path(tempfile.mkdtemp(dir=ROOT / "tools/checks"))
        try:
            got = list(nc3.decks(config(), out, nc3.IDS[nc3.SELFCOMP]))
        finally:
            out.rmdir()
        self.assertEqual([g[0] for g in got], ["NC4FIX"])


class Coordinator(unittest.TestCase):
    """The coordinator reads suite 021's own summary.json and re-checks the job receipts it names."""

    def evidence(self, work, jobs, *, summary_job=None):
        ids = list(RUN["IDS"][nc3.BUILD])
        for (name, number), _ in zip(jobs.items(), ids):
            (Path(work) / name).mkdir()
            (Path(work) / name / "job.txt").write_text(f"{number}\n")
            (Path(work) / name / "jes.summary").write_text(f"JOB {summary_job or number} {name}\nJOB RESULT: SUCCESS\n")
        payload = {"schema": 1, "suite": nc3.BUILD, "status": "PASS", "jobs": jobs,
                   "counts": {"PASS": len(ids), "FAIL": 0}, "cases": [{"id": i, "status": "PASS"} for i in ids]}
        (Path(work) / "summary.json").write_text(json.dumps(payload))
        return ids, f"PROMOTED SUITE EVIDENCE: {work}\n"

    def test_parse_promoted_checks_the_job_receipts_of_an_nc3_suite(self):
        root = ROOT / "workarea/promoted-suites" / nc3.BUILD
        root.mkdir(parents=True, exist_ok=True)
        jobs = {"NCCRT": 750, "NCCAPP": 752, "NCCREB": 779, "NCCMOD": 781}
        with tempfile.TemporaryDirectory(dir=root) as work:
            ids, log = self.evidence(work, jobs)
            self.assertEqual(COORD["parse_promoted"](log, nc3.BUILD, ids, 0)["status"], "PASS")
        with tempfile.TemporaryDirectory(dir=root) as work:
            ids, log = self.evidence(work, jobs, summary_job=1)       # receipt names another job
            with self.assertRaises(ValueError):
                COORD["parse_promoted"](log, nc3.BUILD, ids, 0)
        with tempfile.TemporaryDirectory(dir=root) as work:
            ids, log = self.evidence(work, {**jobs, "NCCMOD": 781})
            (Path(work) / "NCCMOD" / "jes.summary").unlink()
            with self.assertRaises((ValueError, OSError)):
                COORD["parse_promoted"](log, nc3.BUILD, ids, 0)

    def test_icint20g_parser_has_no_undefined_names(self):
        import ast
        import builtins
        tree = ast.parse((ROOT / "tools/tests/run-project-regressions").read_text())
        node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "parse_icint20g")
        local = {a.arg for a in node.args.args} | {n.id for n in ast.walk(node)
                                                   if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        used = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        missing = {n for n in used - local if n not in COORD and not hasattr(builtins, n)}
        self.assertEqual(missing, set())


if __name__ == "__main__":
    unittest.main()


class DateStamp(unittest.TestCase):
    """The compiler stamps the job DATE into sections; the frozen digests must tolerate only that."""

    def setUp(self):
        sys.path.insert(0, str(ROOT/"tools/tests"))
        import ncc_equivalence
        self.c = ncc_equivalence

    def test_job_date_from_receipt(self):
        self.assertEqual(self.c.job_date("JOB 1862  NC2SITES\nNCC2 PRIVATE\n24 DEC 26  23.09.58 - 23.10.56\n"), "  24 DEC 26")
        self.assertEqual(self.c.job_date("\n3 JAN 27  01.02.03\n"), "   3 JAN 27")

    def test_object_only_the_stamp_changes(self):
        live = "  24 DEC 26"
        raw = b"AB" + b"\x0b" + live.encode("cp037") + b"CD"
        out = self.c.retime_object(raw, live)
        self.assertEqual(out, b"AB\x0b" + self.c.FROZEN_DATE.encode("cp037") + b"CD")
        self.assertEqual(len(out), len(raw))
        with self.assertRaises(ValueError):
            self.c.retime_object(raw + raw, live)       # two stamps are refused
        with self.assertRaises(ValueError):
            self.c.retime_object(b"no stamp here", live)

    def test_source_stamp_across_dc_cards(self):
        live = "  24 DEC 26"
        rows = [" DC X'0B4040F2'", " DC X'F440C4C5'", " DC X'C340F2F6'", " DC X'08D5C3F2'"]
        raw = b"".join(r.ljust(80).encode("cp037") for r in rows)
        out = self.c.retime_source(raw, live)
        got = [out[i:i+80].decode("cp037").rstrip() for i in range(0, len(out), 80)]
        self.assertEqual(got, [" DC X'0B4040F2'", " DC X'F340C4C5'", " DC X'C340F2F6'", " DC X'08D5C3F2'"])
        with self.assertRaises(ValueError):
            self.c.retime_source(raw, "  25 DEC 26")        # a different date is not the job's stamp

    def test_frozen_digests_unchanged_by_this_change(self):
        # The fixture file itself is not edited to follow the date.
        import json
        d = json.loads((ROOT/"native-cambridge-compiler/tests/ncc2/visits-624.json").read_text())
        self.assertEqual(d["sha256"]["OFF"]["SRCIT"], "eb31289ff9241a0013c995ef0429a2b4abdb1bd21842c0333775dd07df84bbf3")

    def test_assembled_object_idr_date(self):
        live, frozen = "  24 DEC 26", self.c.FROZEN_DATE
        end = lambda ddd: ("\x02END".ljust(30) + "15741SC103 0201" + ddd).ljust(80).encode("cp037")
        stamp = lambda d: b"\x0b" + d.encode("cp037")
        body = b"T" * 80
        raw = body + stamp(live).ljust(80, b"\x40") + end("26358")
        out = self.c.retime_object(raw, live, assembled=True)
        self.assertEqual(out, body + stamp(frozen).ljust(80, b"\x40") + end("26357"))
        # a job on another date, across a year end and in a leap year, is judged by its own date
        for day, ddd in (("  25 DEC 26", "26359"), ("   1 JAN 27", "27001"), ("  29 FEB 28", "28060")):
            r = body + stamp(day).ljust(80, b"\x40") + end(ddd)
            self.assertEqual(self.c.retime_object(r, day, assembled=True)[-80:], end("26357"))
        with self.assertRaises(ValueError):
            self.c.retime_object(raw.replace(end("26358"), end("26001")), live, assembled=True)  # not the job's date
        with self.assertRaises(ValueError):
            self.c.retime_object(raw + end("26358"), live, assembled=True)                        # two END records
        with self.assertRaises(ValueError):
            self.c.retime_object(body + stamp(live).ljust(80, b"\x40"), live, assembled=True)     # no END record
        # a direct object has no assembler IDR and is not touched there
        direct = body + stamp(live).ljust(80, b"\x40")
        self.assertEqual(self.c.retime_object(direct, live), body + stamp(frozen).ljust(80, b"\x40"))
        self.assertEqual(self.c.yyddd(self.c.FROZEN_DATE), "26357")


class RawBytes(unittest.TestCase):
    """A JES report can hold non-UTF-8 bytes (found at suite 021: 0xBD in the NCCRT object dump)."""

    RAW = b"\xbd\xff\x80 raw object bytes \xc2"

    def setUp(self):
        self.B = runpy.run_path(str(ROOT / "tools/checks/run-ncc1-startup-build"))

    def test_execute_does_not_abort_on_non_utf8_output(self):
        done = self.B["execute"]([sys.executable, "-c",
                                  "import sys; sys.stdout.buffer.write(b'A\\xbdB\\xff')"])
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stdout, "A\ufffdB\ufffd")

    def test_capture_and_judge_all_four_jobs_with_raw_bytes(self):
        real = self.B["execute"]
        for job in JOBS:
            body = T.body(job)
            plan = {"steps": T.J.STEP.findall(body), "body": body}
            probe = {"NCCREB": "COMPILATION SUCCESSFUL", "NCCMOD": "COMPILATION SUCCESSFUL NCC5MOD"}.get(job, "")
            report = (f"****A  START JOB 1896 {job}\n".encode() + b"\xbd\xff raw \x80\n"
                      + T.report(job, probe).encode() + b"\xbd\n")
            receipt = f"JOB 1896  {job}\nBCPL {job}\n25 DEC 26  01.45.00 - 01.46.00\n\nSTEP PROGRAM RESULT\n" \
                      + T.summary(job) + "\nJOB RESULT: SUCCESS\nHIGHEST RC: 0004\n"

            def fake(cmd, **kw):
                tool = cmd[0] if cmd[0] != "python3" else cmd[1]
                if tool.endswith("dump-report-for-job"):
                    data = report
                elif tool.endswith("printer-window.py"):
                    data = f"****A  START JOB 1896 {job}   \n".encode() + self.RAW
                else:                                   # job-summary
                    data = receipt.encode()
                return real([sys.executable, "-c", f"import sys; sys.stdout.buffer.write({data!r})"])

            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                (folder / "job.txt").write_text("1896\n")
                seen = {}
                with patch.dict(self.B["capture"].__globals__, execute=fake), \
                        contextlib.redirect_stdout(io.StringIO()):     # capture echoes the receipt; keep it off the bench output
                    self.B["capture"](job, plan, folder, "1896",
                                      judge=lambda *a: seen.update(nc3.judge(*a)), limit=4)
                self.assertEqual(seen, {nc3.GROUPS[job][0]: ("PASS", "")}, job)
                text = (folder / "jes.report").read_text()
                self.assertIn("\ufffd", text, job)
                # the coordinator's own reader of the receipt tolerates raw bytes as well
                (folder / "jes.summary").write_bytes(receipt.encode() + b"\xbd\n")
                self.assertTrue(nc3.re.search(rf"(?m)^JOB +1896 +{job}\s*$",
                                              (folder / "jes.summary").read_text(errors="replace")))
