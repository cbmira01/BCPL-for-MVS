"""Host-only tests for REL.4 round C: the target guard, the plan, every judge, and a stubbed end-to-end rehearsal in
which a fake MVS prints realistic printer text (START/END banners, a form feed in front of every SYSOUT data set,
CRLF variants, LISTDS and directory text, IEF142I job logs). The accepted NCC.5 judge and the sample judge are
exercised by their own suites; here they are stubbed so the rehearsal checks the transport, parsing and judging
that round C adds."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/checks/run-rel4-round-c"
sys.path.insert(0, str(ROOT / "tools/distribution"))


def load():
    loader = SourceFileLoader("rel4c", str(SCRIPT))
    mod = module_from_spec(spec_from_loader("rel4c", loader))
    loader.exec_module(mod)
    return mod


M = load()
PLAN, PROFILES = M.build_plan("R8")
CASES = M.REL.read_mr10_panel(ROOT, ROOT / "mr10-kit-compiler/tests/00-regression-panel/manifest.tsv",
                              ROOT / "mr10-kit-compiler/jcl/run-regression-tests.jcl")
SOURCES = M.suite_sources()


class FakeMVS:
    """Prints what the recipient's JES would, for the decks round C submits. `fault` changes one thing."""

    def __init__(self, printer, crlf=False, fault=None):
        self.printer, self.crlf, self.fault = printer, crlf, fault
        self.n = 100
        self.submitted = []
        printer.write_text("")

    # --- member text the installed system would hold
    def member_text(self, dsn, member):
        prefix = re.match(r"(HERC03\.BCPL\.R\d[A-Z]{2})\.", dsn)[1]
        if dsn.endswith(".DIST.DOCS"):
            return PLAN["docs"][member]
        if dsn.endswith(".MR10KIT.JCL") and member in SOURCES:
            return M.CR.expected_installed(SOURCES[member], member, prefix, True)
        body = [f"//* installed member {member}", f"//{member[:8]} JOB-BODY", "//S1 EXEC PGM=IEBGENER",
                f"//SYSUT1 DD DSN={prefix}.SOME.INPUT,DISP=SHR", f"//SYSUT2 DD DSN={prefix}.SOME.OUTPUT,DISP=OLD", "//S2 EXEC PGM=IEWL"]
        if self.fault == "herc02" and member == "BLDBMAIN":
            body.append("//X DD DSN=HERC02.BCPL.MR10KIT.LOAD,DISP=SHR")
        if self.fault == "token" and member == "BLDBMAIN":
            body.append("//X DD DSN=@HLQ@.BCPL.@SITE@.LOAD,DISP=SHR")
        if self.fault == "oldsite" and member == "BLDBMAIN":
            body.append("//* installed under R0007MR")
        return "\n".join(body) + "\n"

    def sysout(self, text):
        lines = text.rstrip("\n").split("\n")
        return "\f" + "\n".join(lines) + "\n"

    def run(self, deck):
        job = re.match(r"//(\w+)\s+JOB", deck)[1]
        self.n += 1
        steps = re.findall(r"(?m)^//(\w+)\s+EXEC\s+(?:PGM=)?(\w+)", deck)
        data = []
        if "IKJEFT01" in deck:
            kind = "LABEL" if " LABEL" in deck else "MEMBERS"
            for dsn in re.findall(r"LISTDS '([^']+)'", deck):
                row = self.rows[dsn]
                if self.fault == "missing" and dsn.endswith(".EXT.MAC") and kind == "LABEL":
                    data.append(f" LISTDS '{dsn}' {kind}\nDATASET {dsn} NOT IN CATALOG\n")
                    continue
                dcb = {"recfm": "FB", "lrecl": 80, "blksize": 800} if row[0] == 2 else row[3]
                text = f" LISTDS '{dsn}' {kind}\n{dsn}\n--RECFM-LRECL-BLKSIZE-DSORG\n  {dcb['recfm']}  {dcb['lrecl']}  {dcb['blksize']}  PO\n--VOLUMES--\n  TSO002\n"
                if kind == "MEMBERS":
                    members = list(row[2])
                    if self.fault == "member" and dsn.endswith(".EXT.MAC"):
                        members = members[:-1]
                    text += "--MEMBERS--\n" + "".join(f"  {m}\n" for m in members) + "END\n"
                data.append(text)
        elif "@@RL4C" in deck:
            for tag, dsn_member in re.findall(r"@@RL4C (\S+)@@\nZ8\n//SYSUT2.*\n//G\d{4}.*\n//SYSPRINT.*\n//SYSIN.*\n//SYSUT1   DD DSN=([^,]+),DISP=SHR", deck):
                dsn, member = re.match(r"(.+)\((\w+)\)", dsn_member).groups()
                data.append(f"@@RL4C {tag}@@\n")
                data.append(self.member_text(dsn, member))
            data.append("@@RL4C END@@\n")
        else:
            data.append(self.step_output(deck, steps))
        codes = "".join(f"IEF142I {job} {s} - STEP WAS EXECUTED - COND CODE {self.code(job, s)}\n" for s, _ in steps)
        log = f"IEF403I {job} - STARTED - TIME=00.07.25\n{codes}IEF404I {job} - ENDED - TIME=00.07.26\n"
        banner = lambda kind: f"****A  {kind} JOB {self.n:5d} {job:<8} ROOM  NCC1  12.07.25 AM 30 DEC 26  ****\n"
        text = banner("START") * 2 + self.sysout(log) + "".join(self.sysout(d) for d in data) + banner(" END ") * 2
        if self.crlf:
            text = text.replace("\n", "\r\n")
        return text

    def code(self, job, step):
        return "0008" if self.fault == "rc" and step == "STAT" and job == "RL4C01" else "0000"

    def step_output(self, deck, steps):
        out = []
        if any(p == "ICINT19" for _, p in steps):
            # a suite: one CODE per interpreted step; demo records or the regression panel's TEST/RP/EXP/CODE
            n19 = sum(p == "ICINT19" for _, p in steps)
            if len(steps) == 63:  # MRREGRES
                for i, case in enumerate(CASES):
                    out.append(f"TEST: {case['title']}")
                    out += case["golden"]
                    out += [x.replace("RP:", "EXP:", 1) for x in case["golden"]]
                    code = case["expected_code"] + (1 if self.fault == "case" and i == 3 else 0)
                    out.append(f"EXECUTION CYCLES = 5, CODE = {code}")
            else:
                sel = next(s[4] for s in M.CR.SUITES if s[3] == len(steps))
                out += [f"DEMO: {x}" for x in sel]
                out += ["EXECUTION CYCLES = 5, CODE = 0"] * n19
        else:
            out.append("recipient job output")
        return "\n".join(out) + "\n"


def rehearse(fault=None, crlf=False, halt_after=None):
    """Run every check live against FakeMVS in a temp tree; returns (results, folder, fake, source)."""
    tmp = tempfile.mkdtemp()
    work = Path(tmp) / "rel4"
    (work / "state/prt").mkdir(parents=True)
    printer = work / "state/prt/prt00e.txt"
    fake = FakeMVS(printer, crlf=crlf, fault=fault)
    fake.rows = {dsn: (n, dsn, members, *rest) for p in PROFILES.values() for n, dsn, members, *rest in p["rows"]}
    folder = work / "round-c/x"
    folder.mkdir(parents=True)

    def submit(deck):
        fake.submitted.append(deck)
        if halt_after is not None and len(fake.submitted) > halt_after:
            return  # the job is lost: nothing is ever printed for it
        with open(printer, "ab") as f:
            f.write(fake.run(deck).encode("latin-1"))

    patches = [patch.object(M.A, "WORK", work), patch.object(M.A, "submit", submit),
               patch.object(M.A, "wait_for", lambda fn, seconds, step=5: fn()), patch.object(M.time, "sleep", lambda s: None),
               patch.dict(M.J, {"judge": lambda member, summary, report, body: f"PASS {member}"}),
               patch.dict(M.P, {"sample_judge": lambda prefix, body: (lambda *a: None)})]
    for p in patches:
        p.start()
    try:
        src = M.Source(folder, True, "SECRET99", 1)
        res = M.Results()
        with patch("builtins.print"):
            M.run_checks(src, PLAN, PROFILES, res, "SECRET99")
    finally:
        for p in patches:
            p.stop()
    return res, folder, fake, src


def status(res):
    return {name: (s, d) for name, s, d in res.rows}


class Plan(unittest.TestCase):
    def test_counts_and_names(self):
        counts = {k: (len(p["rows"]), sum(len(r[2]) for r in p["rows"])) for k, p in PROFILES.items()}
        self.assertEqual({"MR10": (11, 94), "NATIVE": (20, 139), "COMBINED": (29, 218)}, counts)
        self.assertEqual(26, len(M.JOB_NAMES))
        self.assertEqual(26, len(set(M.JOB_NAMES.values())))
        self.assertTrue(all(len(n) <= 8 for n in M.JOB_NAMES.values()))
        for p in PROFILES.values():
            self.assertTrue(all(d.startswith(p["prefix"] + ".") and "HERC02" not in d for _, d, *_ in p["rows"]))

    def test_decks_fit_the_card_and_name_no_bench_state(self):
        for label, job in M.JOB_NAMES.items():
            if label.startswith("cat-"):
                p = PROFILES[label.split("-")[1]]
                deck = M.with_card(job, M.tso_deck([d for _, d, *_ in p["rows"]], "LABEL"), "pw")
                self.assertTrue(all(len(x) <= 71 for x in deck.splitlines() if x.startswith("//")))
        with self.assertRaises(SystemExit):
            M.check_deck("//X JOB\n//D DD DSN=mvs-state/x,DISP=SHR\n")


class Guard(unittest.TestCase):
    def test_refuses_the_working_system(self):
        with patch.object(M.A, "CONTAINER", "mvs38j"), self.assertRaises(SystemExit):
            M.target_guard()
        with patch.dict(M.A.PORTS, {"3505": 3505}), self.assertRaises(SystemExit):
            M.target_guard()
        with patch.dict(M.A.PORTS, {"8038": 8038}), self.assertRaises(SystemExit):
            M.target_guard()

    def test_refuses_a_printer_outside_the_recipient_tree(self):
        with patch.object(M.A, "WORK", ROOT / "mvs-state"), self.assertRaises(SystemExit):
            M.target_guard()

    def test_banner_names_the_recipient_and_its_ports(self):
        text = M.banner()
        self.assertIn("mvs-recipient", text)
        self.assertIn("3506", text)
        self.assertIn("8039", text)
        self.assertNotIn("127.0.0.1:3505", text)


class Rehearsal(unittest.TestCase):
    def test_a_clean_run_passes_every_check_and_never_leaks_the_password(self):
        res, folder, fake, _ = rehearse()
        got = status(res)
        self.assertTrue(res.ok(), [r for r in res.rows if r[1] != "PASS"])
        self.assertEqual(3 * 3 + 2 * 3 + 7 + 1, len(res.rows))
        self.assertEqual("80 of 80 cases passed", got["MR10 cases in total"][1])
        self.assertEqual(26, len(fake.submitted))
        for f in folder.iterdir():
            self.assertNotIn("SECRET99", f.read_text(errors="replace"), f.name)
        self.assertTrue(all("USER=HERC03" in d for d in fake.submitted))
        self.assertFalse(any("HERC02" in d for d in fake.submitted))

    def test_crlf_printer_text_judges_the_same(self):
        res, *_ = rehearse(crlf=True)
        self.assertTrue(res.ok(), [r for r in res.rows if r[1] != "PASS"])

    def test_a_wrong_regression_case_fails_that_check_and_hides_nothing(self):
        res, *_ = rehearse(fault="case")
        got = status(res)
        self.assertEqual("FAIL", got["MR10 MRREGRES"][0])
        self.assertEqual("FAIL", got["COMBINED MRREGRES"][0])
        self.assertEqual("PASS", got["MR10 MRLANGDM"][0])
        self.assertEqual("PASS", got["COMBINED NCCAPP"][0])
        self.assertEqual("FAIL", got["MR10 cases in total"][0])

    def test_tailoring_faults_are_not_hidden_by_zero_step_codes(self):
        for fault, text in (("herc02", "HERC02"), ("token", "placeholder"), ("oldsite", "R0007MR")):
            res, *_ = rehearse(fault=fault)
            got = status(res)
            bad = [n for n, (s, d) in got.items() if n.endswith("documents and tailoring") and s == "FAIL"]
            self.assertTrue(bad, fault)
            self.assertTrue(any(text in got[n][1] for n in bad), (fault, [got[n][1] for n in bad]))
            self.assertEqual("PASS", got["MR10 catalog and DCBs"][0])

    def test_a_missing_dataset_and_a_missing_member_are_found(self):
        res, *_ = rehearse(fault="missing")
        got = status(res)
        self.assertEqual("FAIL", got["NATIVE catalog and DCBs"][0])
        res, *_ = rehearse(fault="member")
        self.assertEqual("FAIL", status(res)["NATIVE member directories"][0])

    def test_a_job_that_never_prints_stops_submission_and_reports_not_run(self):
        res, folder, fake, src = rehearse(halt_after=4)
        got = status(res)
        self.assertEqual(5, len(fake.submitted))
        self.assertIn("did not end", src.halted)
        self.assertEqual("PASS", got["MR10 catalog and DCBs"][0])
        self.assertTrue(any(s == "FAIL" for s, _ in got.values()))
        self.assertFalse(res.ok())
        self.assertEqual("FAIL", got["MR10 cases in total"][0])

    def test_replay_rejudges_saved_slices_and_submits_nothing(self):
        res, folder, fake, _ = rehearse()
        with patch.object(M.A, "submit", side_effect=AssertionError("replay must not submit")), patch("builtins.print"), \
                patch.dict(M.J, {"judge": lambda member, summary, report, body: f"PASS {member}"}), \
                patch.dict(M.P, {"sample_judge": lambda prefix, body: (lambda *a: None)}):
            again = M.Results()
            M.run_checks(M.Source(folder, False), PLAN, PROFILES, again, "XXXXXXXX")
        self.assertEqual([r[:2] for r in res.rows], [r[:2] for r in again.rows])

    def test_replay_with_a_missing_slice_is_not_run_never_pass(self):
        res, folder, fake, _ = rehearse()
        (folder / "cat-NATIVE.printer.txt").unlink()
        with patch("builtins.print"):
            again = M.Results()
            M.run_checks(M.Source(folder, False), PLAN, PROFILES, again, "XXXXXXXX")
        got = status(again)
        self.assertEqual("FAIL", got["NATIVE catalog and DCBs"][0])
        self.assertIn("no saved report", got["NATIVE catalog and DCBs"][1])
        self.assertEqual("PASS", got["COMBINED catalog and DCBs"][0])


class Printer(unittest.TestCase):
    def test_view_takes_the_job_between_its_banners_and_turns_form_feeds_into_breaks(self):
        text = ("****A  START JOB     7 RL4C01   ROOM X 12.07.25 AM 30 DEC 26 ****\n\f@@RL4C a@@\nline\n"
                "****A   END  JOB     7 RL4C01   ****\n****A  START JOB     8 OTHER   ROOM X 12.07.25 AM 30 DEC 26 ****\nzz\n")
        no, report, ended = M.view_of(text, "RL4C01")
        self.assertEqual((7, True), (no, ended))
        self.assertIn("\n@@RL4C a@@\n", "\n" + report)
        self.assertNotIn("zz", report)
        self.assertEqual({"a": "\nline\n"}, M.segments(report))

    def test_a_job_without_its_end_banner_is_not_judged(self):
        text = "****A  START JOB     7 RL4C01   ROOM X 12.07.25 AM 30 DEC 26 ****\nIEF142I RL4C01 S - STEP WAS EXECUTED - COND CODE 0000\n"
        no, report, ended = M.view_of(text, "RL4C01")
        self.assertFalse(ended)
        with self.assertRaises(RuntimeError):
            M.judge_steps(M.View("x", "RL4C01", no, report, "", ended, "no END banner"))

    def test_closure_finds_other_users_sites_and_names(self):
        body = "//A DD DSN=HERC03.BCPL.R8NT.X,DISP=SHR\n//B DD DSN=HERC03.BCPL.R8CB.X,DISP=SHR\n//C DD DSN=USER.LIB,DISP=SHR\n"
        problems = M.site_closure("m", body, "HERC03", "HERC03.BCPL.R8NT", "R8NT")
        self.assertTrue(any("R8CB" in p for p in problems))
        self.assertTrue(any("USER.LIB" in p for p in problems))
        self.assertEqual([], M.site_closure("m", "//A DD DSN=HERC03.BCPL.R8NT.X,DISP=SHR\n//B DD DSN=SYS1.LINKLIB,DISP=SHR\n",
                                            "HERC03", "HERC03.BCPL.R8NT", "R8NT"))


if __name__ == "__main__":
    unittest.main()
