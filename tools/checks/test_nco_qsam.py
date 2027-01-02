"""Offline checks for the BCPLQSAM and native coroutine round (run-nco-qsam): decks, oracles, verdicts."""
from pathlib import Path
import re
import runpy
import unittest

HERE = Path(__file__).resolve().parent
S = runpy.run_path(str(HERE / "run-nco-qsam"))
ROOT = S["ROOT"]
TDIR = ROOT / S["TDIR"]


def deck(name):
    return S["JOBS"][name](name)


class SourceTests(unittest.TestCase):
    def test_programs_fit_and_end_with_finish_or_stop(self):
        for path in TDIR.glob("*.bcpl"):
            rows = path.read_text("ascii").splitlines()
            self.assertTrue(all(len(r) <= 80 for r in rows), path.name)
            self.assertNotIn("Z9", path.read_text("ascii"))
            self.assertIn("FINISH", path.read_text("ascii"), path.name)
            text = path.read_text("ascii")
            self.assertEqual(text.count("$("), text.count("$)"), path.name)

    def test_records_match_the_write_order_of_the_programs(self):
        ncq1 = S["lines_of"](S["TDIR"] + "/ncq1.records")
        self.assertEqual(ncq1, ["CO0-0", "CO1-0", "CO1-1", "CO2-0", "CO2-1", "CO0-1", "CO1-2", "CO1-3", "CO2-2"])
        got = [r for r in S["lines_of"](S["TDIR"] + "/ncq2.expected") if re.match(r"NCQ2 \d+$", r)]
        self.assertEqual([int(r.split()[1]) for r in got], [0, 10, 11, 20, 21, 1, 12, 13, 22])
        self.assertIn("NCQ2 EOF 9", S["lines_of"](S["TDIR"] + "/ncq2.expected"))


class DeckTests(unittest.TestCase):
    def test_decks_lint_and_only_read_installed_datasets(self):
        for name in S["JOBS"]:
            text, _ = deck(name)
            S["lint"](name, "//J JOB PASSWORD=REDACTED\n" + text)
            for row in text.splitlines():
                if row.startswith("//") and "DSN=HERC02" in row:
                    self.assertIn("DISP=SHR", row, row)
            self.assertNotIn("DISP=(NEW,CATLG)", text)
            self.assertEqual(text.count("PARM='/C/'"), text.count("EXEC PGM=CBRCOMP"))

    def test_combined_job_links_every_piece(self):
        text, expect = deck("NCQA")
        self.assertEqual(list(expect), ["R1", "R2", "R3", "R4"])
        self.assertEqual(text.count("INCLUDE BOOT(BCPLCO)"), 4)
        self.assertNotIn("INCLUDE BOOT(BCPLREG)", text)
        self.assertEqual(text.count("//EXTLIB   DD DSN=HERC02.BCPL.EXT.OBJ,DISP=SHR"), 4)
        self.assertNotIn("&&PUQ", text)          # no punched one-card dataset (OBJECT,NODECK never writes it)
        self.assertEqual(text.count(" INCLUDE EXTLIB(BCPLQSAM)\n"), 0)   # the card reaches IEWL inside &&OSQ
        self.assertIn("BCXSEL BCPLQSAM", text)
        self.assertIn("//END", text.replace("@@STEP END@@", "//END"))    # end marker after the last listing
        self.assertIn("//SYSPUNCH DD DUMMY", text)
        self.assertEqual(text.count("DSN=&&OTBL,DISP=(OLD,PASS)"), 4)
        self.assertIn("//LS4      EXEC PGM=IEBGENER,COND=EVEN", text)
        self.assertNotIn("INCLUDE OBJ(NCCTEMPT)", text)  # the empty BCPLSTB would duplicate the real table
        self.assertIn("//QIN      DD DSN=&&QT1,DISP=(OLD,PASS)", text)
        self.assertEqual(len(re.findall(r"//QOUT     DD DSN=&&QT\d,", text)), 3)

    def test_run_steps_do_not_use_referback_and_sources_have_no_section_card(self):
        text, _ = deck("NCQA")
        self.assertNotIn("SYSLMOD,", text.replace("//SYSLMOD  DD", ""))
        self.assertNotRegex(text, r"PGM=\*\.")
        self.assertEqual(len(re.findall(r"//STEPLIB  DD DSN=&&LLK\d,DISP=\(OLD,PASS\)", text)), 4)
        for path in TDIR.glob("*.bcpl"):
            self.assertNotIn("SECTION", path.read_text("ascii"), path.name)
            self.assertEqual(text.count(f'SECTION "{path.name[:4].upper()}"'), 1, path.name)

    def test_repro_job_links_without_and_with_bcplco(self):
        text, _ = deck("NCQC")
        self.assertEqual(text.count("INCLUDE BOOT(BCPLCO)"), 2)
        self.assertEqual(text.count("EXEC PGM=IEWL"), 5)
        self.assertEqual(text.count("DSN=&&PUQ,DISP=(OLD,PASS)"), 3)   # one listing, two links
        self.assertEqual(text.count(" INCLUDE EXTLIB(BCPLQSAM)\n"), 2)
        self.assertLess(text.index("//ABR "), text.index("//LP0 "))

    def test_compare_job_is_read_only_and_has_all_steps(self):
        text, _ = deck("NCQB")
        steps = set(re.findall(r"(?m)^//(\w+)\s+EXEC", text))
        for s in ("SRC", "ASI", "ASR", "RDB", "CMI", "CMR", "CMX", "LKA", "LKB", "LKC", "LKD"):
            self.assertIn(s, steps)
        repo = (ROOT / S["QSRC"]).read_text("ascii").rstrip("\n")
        self.assertIn(repo, text)
        self.assertNotIn("DISP=OLD", text.replace("DISP=(OLD,PASS)", ""))
        self.assertNotRegex(text, r"DSN=HERC02[^\n]*DISP=\(NEW")


class VerdictTests(unittest.TestCase):
    RC = re.compile(r"(\w+) RC=(\d+)")

    def setUp(self):
        S["B"]["RC"] = self.RC

    def combined(self, mutate=None):
        rows = {}
        recs = {}
        for k in (1, 2, 3, 4):
            rows[f"R{k}"] = S["lines_of"](S["TDIR"] + f"/ncq{k}.expected")
        for k in (1, 3, 4):
            rows[f"L{k}"] = S["lines_of"](S["TDIR"] + f"/ncq{k}.records")
        rc = {"R1": "0000", "R2": "0000", "R3": "0000", "R4": "0008"}
        if mutate:
            mutate(rows, rc)
        report = "".join(f"@@STEP {k}@@\n" + "".join(r + "\n" for r in v) for k, v in rows.items())
        receipt = "".join(f"{k} RC={v}\n" for k, v in rc.items())
        return report, receipt

    def test_good_report_passes(self):
        report, receipt = self.combined()
        S["check_combined"]({}, report, receipt)

    def test_wrong_record_order_fails(self):
        def m(rows, rc):
            rows["L1"] = rows["L1"][::-1]
        with self.assertRaises((RuntimeError, ValueError)):
            S["check_combined"]({}, *self.combined(m))

    def test_stop_must_end_rc8(self):
        def m(rows, rc):
            rc["R4"] = "0000"
        with self.assertRaises((RuntimeError, ValueError)):
            S["check_combined"]({}, *self.combined(m))

    def test_missing_flush_and_unresolved_fail(self):
        def m(rows, rc):
            rows["L3"] = rows["L3"][:-1]
        with self.assertRaises((RuntimeError, ValueError)):
            S["check_combined"]({}, *self.combined(m))
        report, receipt = self.combined()
        with self.assertRaises((RuntimeError, ValueError)):
            S["check_combined"]({}, report + "IEW0461 CO2INIT\n", receipt)

    def test_findings_report_differences(self):
        repo = (ROOT / S["QSRC"]).read_text("ascii").splitlines()
        same = "@@STEP SRC@@\n" + "\n".join(repo) + "\n"
        diff = "@@STEP SRC@@\n" + "\n".join(repo[:10] + ["      CHANGED"] + repo[11:]) + "\n"
        tail = ("@@STEP CMI@@\n@@STEP CMR@@\n@@STEP CMX@@\n@@STEP LKA@@\nIEW0461 CO2INIT\nIEW0461 CHANGECO\n"
                "@@STEP LKB@@\n@@STEP LKC@@\n@@STEP LKD@@\n")
        receipt = "CMI RC=0008\nCMR RC=0008\nCMX RC=0000\nLKA RC=0004\nLKB RC=0000\nLKC RC=0000\nLKD RC=0000\n"
        out = S["findings"](same + tail, receipt)
        self.assertIn("equals the repository file", out[0])
        self.assertIn("unresolved ['CHANGECO', 'CO2INIT']", "\n".join(out))
        self.assertIn("OBJECT CMI: DIFFER", "\n".join(out))
        out = S["findings"](diff + tail, receipt)
        self.assertIn("DIFFERS", out[0])
        self.assertIn("record 11", out[0])


class FailureOutputTests(unittest.TestCase):
    def test_failed_compile_prints_its_messages(self):
        import contextlib
        import io
        S["B"]["RC"] = re.compile(r"(\w+) RC=(\d+)")
        report = "@@STEP C1@@\nSYNTAX ERROR NEAR LINE 7\n@@STEP K1@@\n@@STEP R1@@\n"
        receipt = "CP1 RC=0008\n"
        out = io.StringIO()
        before = len(S["FAILURES"])
        with contextlib.redirect_stdout(out):
            S["judge"]("NCQA", {"steps": []}, report, receipt, None)
        del S["FAILURES"][before:]
        self.assertIn("FAIL NCQA", out.getvalue())
        self.assertIn("CP1 RC 0008; its messages", out.getvalue())
        self.assertIn("SYNTAX ERROR NEAR LINE 7", out.getvalue())


class ReplayTests(unittest.TestCase):
    """End to end through the real argument parser: saved folders built from the plan, judged by --replay."""

    def run_replay(self, tmp, good_run_rc="0008"):
        import json
        import subprocess
        import sys
        config = S["N"]["CORE"]["load_config"]()
        tasks = S["prepare"](config)
        for name, (deck, plan) in tasks.items():
            folder = Path(tmp) / name
            folder.mkdir()
            (folder / "review.jcl").write_text(deck)
            (folder / "plan.json").write_text(json.dumps(plan))
            (folder / "submission.log").write_text("JOB 9001\n")
            (folder / "printer.cursor").write_text("0\n")
            (folder / "job.txt").write_text("9001\n")
            report, rc = "", {}
            if name == "NCQC":
                report = ("@@STEP PQ@@\n INCLUDE EXTLIB(BCPLQSAM)\n@@STEP P0@@\nIEW0461  CO2INIT\n  NCCOGLB 39C0 70\n"
                          "@@STEP P1@@\n@@STEP P2@@\n@@STEP P3@@\n@@STEP P4@@\n")
                rc = {"LP0": "0004", "LP1": "0000", "LP2": "0000", "LP3": "0000", "LP4": "0000"}
            elif name == "NCQA":
                rows = {f"R{k}": S["lines_of"](S["TDIR"] + f"/ncq{k}.expected") for k in (1, 2, 3, 4)}
                for k in (1, 3, 4):
                    rows[f"L{k}"] = S["lines_of"](S["TDIR"] + f"/ncq{k}.records")
                rc = {"R1": "0000", "R2": "0000", "R3": "0000", "R4": good_run_rc}
                report = "".join(f"@@STEP {k}@@\n" + "".join(r + "\n" for r in v) for k, v in rows.items())
            else:
                repo = (ROOT / S["QSRC"]).read_text("ascii")
                report = "@@STEP SRC@@\n" + repo + "".join(f"@@STEP {x}@@\n" for x in ("CMI", "CMR", "CMX", "LKA", "LKB", "LKC", "LKD"))
                rc = {x: "0000" for x in ("SRC", "ASI", "ASR", "LKA", "LKB", "LKC", "LKD")}
                rc.update(CMI="0000", CMR="0000", CMX="0000")
            (folder / "jes.report").write_text(report)
            (folder / "jes.summary").write_text(f"JOB 9001 {name}\n" + "".join(f"{k} PGM RC={v}\n" for k, v in rc.items()))
        return subprocess.run([sys.executable, "-B", str(HERE / "run-nco-qsam"), "--replay", str(tmp)],
                              capture_output=True, text=True, cwd=ROOT)

    def test_replay_accepts_a_good_saved_run_and_rejects_a_bad_one(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out = self.run_replay(tmp)
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            self.assertIn("PASS NCQA", out.stdout)
            self.assertIn("equals the repository file", out.stdout)
            self.assertIn("PASS NCQC", out.stdout)
            self.assertIn("SUPPORTED", out.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            out = self.run_replay(tmp, good_run_rc="0000")
            self.assertNotEqual(out.returncode, 0)
            self.assertIn("FAIL NCQA", out.stdout)


class RegistryChainTests(unittest.TestCase):
    """Suite 026 test 0006 (job NCOF) through the registry's own deck builder and judge."""

    def test_ncof_through_the_promoted_suite_judge(self):
        import sys
        import tempfile
        sys.path.insert(0, str(ROOT / "tools/tests"))
        try:
            import ncc3_registry as R
        finally:
            sys.path.remove(str(ROOT / "tools/tests"))
        config = S["N"]["CORE"]["load_config"]()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (name, plan, limit), = [(n, p, lim) for n, d, p, lim in R.decks(config, out, R.IDS[R.NCO]) if n == "NCOF"]
            self.assertEqual(limit, 8)          # NCQ4 ends RC 8 by design; no other job may
            rows = {f"R{k}": S["lines_of"](S["TDIR"] + f"/ncq{k}.expected") for k in (1, 2, 3, 4)}
            for k in (1, 3, 4):
                rows[f"L{k}"] = S["lines_of"](S["TDIR"] + f"/ncq{k}.records")
            report = "".join(f"@@STEP {k}@@\n" + "".join(r + "\n" for r in v) for k, v in rows.items())

            def receipt(r4):
                return ("JOB 7001  NCOF\nJOB RESULT: SUCCESS\n" +
                        "".join(f"{x:<10} PGM        RC={r4 if x == 'R4' else '0000'}\n" for x in plan["steps"]))
            folder = Path(tmp) / "NCOF"
            folder.mkdir()
            (folder / "job.txt").write_text("7001\n")
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                good = R.judge("NCOF", plan, report, receipt("0008"), folder)
                bad = R.judge("NCOF", plan, report, receipt("0000"), folder)
            self.assertEqual(good, {"nco-qsam-coroutines": ("PASS", "")})
            self.assertEqual(bad["nco-qsam-coroutines"][0], "FAIL")


if __name__ == "__main__":
    unittest.main()
