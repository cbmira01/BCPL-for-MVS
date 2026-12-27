"""Offline end-to-end tests of `cleanup-datasets.py delete`.

Real: the script's argument parsing and main flow, the audit parsers and
classification, the JCL generator, the real jes-idle command line.
Faked: only the MVS connection (collect, job submission, managed inventory,
console idle answers) and the operator's typed answers."""
import contextlib
import importlib.util
import io
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


clean = load("clean_flow", HERE / "cleanup-datasets.py")
audit = load("audit_flow", HERE / "audit-datasets.py")
fixt = load("fixt", HERE / "test_cleanup_datasets.py")
core = audit.load_core()
CONFIG = core.load_config()
MANAGED = sorted(audit.managed_names(core, CONFIG))


class FakeMVS:
    """A tiny MVS: a set of datasets, a job counter and scripted failures."""

    def __init__(self, fail_on_job=None, hide_managed_after=None):
        unmatched, protected = fixt.fixture_names()
        extra = ["HERC02.BCPL.R4CB.EXT.OBJ", "HERC02.BCPL.T7NT.BOOT.ASM", "HERC02.BCPL.TA1A.FBREST",
                 "HERC02.BCPL.TA4R1.LOAD", "HERC02.BCPL.TPTEST.SRC", "HERC02.BCPL.TPOBJ.RESTORE",
                 "HERC02.BCPL.NATIVE.OBJ", "HERC02.BCPL.TEST", "HERC02.BCPL.OBJ", "HERC02.BCPL.ASM"]
        self.stale = set(unmatched + extra)
        self.protected = set(protected)
        self.managed = set(MANAGED)
        self.other = {"SYS1.PROCLIB", "SMF.DAILY.G0001V00"}
        self.jobs = 0
        self.decks = []
        self.fail_on_job = fail_on_job
        self.hide_managed_after = hide_managed_after
        self.audits = 0
        self.tmp = Path(tempfile.mkdtemp(prefix="k3test-"))

    def row(self, name, date="27926"):
        vol = "TSO001" if name.startswith("HERC02") else "TK5RES"
        return f"{name:<46}{date}   00000    PARTITIONED   00001     {vol:<6}       00001      RACF"

    def collect(self):
        self.audits += 1
        d = self.tmp / f"audit{self.audits}"
        d.mkdir()
        names = self.stale | self.protected | self.other
        managed = set(self.managed)
        if self.hide_managed_after is not None and self.audits > self.hide_managed_after:
            managed.discard(MANAGED[0])
        rows = [self.row(n) for n in sorted(names)] + [self.row(n, "36026") for n in sorted(managed)]
        (d / "volumes.txt").write_text("TSO001 3390\nTK5RES 3390\n")
        (d / "listvtoc-report.txt").write_text("\n".join(rows) + "\nIEHLIST RC= 0000\nIEHLIST RC= 0000\n")
        cat = "\n".join(f"NONVSAM ------- {n}" for n in sorted(names | managed))
        (d / "listcat-report.txt").write_text("ALIAS --------- HERC02\n")
        (d / "listalias-report.txt").write_text(cat + "\n")
        return d

    def submit(self, config, deck, max_rc=0, **kw):
        self.jobs += 1
        self.decks.append(deck)
        if self.fail_on_job == self.jobs:
            raise core.DspalError(f"JOB {self.jobs} failed: step RC 0008")
        for n in re.findall(r" DELETE '([^']+)'", deck):
            self.stale.discard(n)
        return 4400 + self.jobs, ""

    def inventory(self, config):
        inv = {}
        for k, spec in config["datasets"].items():
            n = core.full_dsn(config, spec)
            hidden = self.hide_managed_after is not None and self.audits > self.hide_managed_after \
                and n == MANAGED[0]
            inv[k] = None if (n not in self.managed or hidden) else {"dsorg": "PO"}
        return 1, "", inv


def run_delete(fake, answers, idle=("clear", "")):
    audit_mod = load("audit_patched", HERE / "audit-datasets.py")
    patched = audit_mod.load_core()
    patched.batch_password = lambda config: "TESTPASS"
    patched.require_reader_ready = lambda config: None
    patched.submit_and_wait = fake.submit
    patched.managed_inventory = fake.inventory
    audit_mod.load_core = lambda: patched
    audit_mod.repo_evidence = lambda: {}   # the 2026 creation date alone makes these leftovers; skips a slow git scan
    clean.load = lambda path, name: audit_mod
    clean.collect = fake.collect
    clean.run_idle_check = lambda: idle
    clean.time.sleep = lambda s: None
    it = iter(answers)
    out, err = io.StringIO(), io.StringIO()
    argv = sys.argv
    sys.argv = ["cleanup-datasets.py", "delete"]
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            import builtins
            real_input = builtins.input
            builtins.input = lambda prompt="": next(it)
            try:
                rc = clean.main()
            finally:
                builtins.input = real_input
    finally:
        sys.argv = argv
    return rc, out.getvalue(), err.getvalue()


class DeleteFlowTests(unittest.TestCase):
    def check_decks(self, fake):
        for deck in fake.decks:
            lines = deck.splitlines()
            self.assertTrue(all(len(l) <= 71 for l in lines), "JCL record over 71 columns")
            self.assertEqual(sum(1 for l in lines if " EXEC " in l), 1, "one step per job")
            self.assertTrue(lines[0].startswith("//CLEANK3  JOB"))
            self.assertIn("USER=HERC02,PASSWORD=TESTPASS", deck)
            self.assertLessEqual(len(re.findall(r" DELETE '", deck)), 40)
            for n in re.findall(r" DELETE '([^']+)'", deck):
                self.assertTrue(n.startswith("HERC02.BCPL."))
                self.assertNotIn("*", n)
                self.assertLessEqual(len(n), 44)
                self.assertNotIn(n, MANAGED)
                self.assertFalse(re.match(r"HERC02\.BCPL\.TA\d+R\d+S\.", n))

    def test_all_yes(self):
        fake = FakeMVS()
        rc, out, err = run_delete(fake, ["Y"] * 5)
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(fake.stale, set())
        self.assertEqual(fake.protected | fake.other | fake.managed,
                         fake.protected | fake.other | set(MANAGED))
        self.check_decks(fake)
        self.assertEqual(len(re.findall(r" DELETE '", fake.decks[0])), 1, "first job is a one-dataset canary")
        self.assertIn(f"managed datasets in the VTOCs: {len(MANAGED)} of {len(MANAGED)}", out)
        self.assertIn("kept on purpose", out.lower())
        self.assertIn("deleted names still present: none", out)

    def test_one_family_declined(self):
        fake = FakeMVS()
        rc, out, err = run_delete(fake, ["Y", "Y", "Y", "Y", "N"])   # old-naming declined
        self.assertEqual(rc, 0, out + err)
        self.assertTrue({"HERC02.BCPL.TEST", "HERC02.BCPL.OBJ"} <= fake.stale)
        self.assertNotIn("HERC02.BCPL.R4CB.EXT.OBJ", fake.stale)
        self.assertIn("skipped old-naming", out)

    def test_wrong_answer_is_not_yes(self):
        fake = FakeMVS()
        rc, out, err = run_delete(fake, ["y", "yes", "", "N", "n"])
        self.assertEqual(rc, 0)
        self.assertEqual(fake.jobs, 0)

    def test_nonzero_rc_partway_stops(self):
        fake = FakeMVS(fail_on_job=2)
        rc, out, err = run_delete(fake, ["Y"] * 5)
        self.assertEqual(rc, 7, out + err)
        self.assertEqual(fake.jobs, 2, "nothing is submitted after the failing job")
        self.assertIn("STOP:", err)
        self.assertTrue(fake.stale, "later datasets are untouched")

    def test_managed_missing_afterwards(self):
        fake = FakeMVS(hide_managed_after=1)
        rc, out, err = run_delete(fake, ["Y"] * 5)
        self.assertEqual(rc, 5, out + err)
        self.assertIn(f"{len(MANAGED) - 1} of {len(MANAGED)}", out)

    def test_busy_jes_deletes_nothing(self):
        fake = FakeMVS()
        rc, out, err = run_delete(fake, ["Y"] * 5, idle=("busy", "BLOCKED: x"))
        self.assertEqual(rc, 6)
        self.assertEqual(fake.jobs, 0)


class IdleToolTests(unittest.TestCase):
    """The real jes-idle command line, not a copy of its output."""

    def test_wait_for_idle_retries_busy_but_not_tool_errors(self):
        calls = []
        orig = clean.run_idle_check
        try:
            seq = iter([("busy", "BLOCKED: JES2 inquiry"), ("busy", "BLOCKED: x"), ("clear", "")])
            clean.run_idle_check = lambda: calls.append(1) or next(seq)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(clean.wait_for_idle(attempts=4, wait=0, sleep=lambda s: None))
            self.assertEqual(len(calls), 3)
            calls.clear()
            clean.run_idle_check = lambda: calls.append(1) or ("tool-error", "usage: jes-idle")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertFalse(clean.wait_for_idle(attempts=4, wait=0, sleep=lambda s: None))
            self.assertEqual(len(calls), 1, "a tool error is not retried")
            clean.run_idle_check = lambda: calls.append(1) or ("busy", "BLOCKED: y")
            calls.clear()
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertFalse(clean.wait_for_idle(attempts=3, wait=0, sleep=lambda s: None))
            self.assertEqual(len(calls), 3)
        finally:
            clean.run_idle_check = orig

    def test_real_command_line(self):
        script = str(ROOT / "tools/reconstruction/jes-idle")
        bad = subprocess.run([sys.executable, script], capture_output=True, text=True)   # no --live
        self.assertEqual(clean.classify_idle(bad.returncode, bad.stdout, bad.stderr)[0], "tool-error")
        self.assertEqual(bad.returncode, 2)      # same exit code as a busy system: output decides
        # our own invocation parses (no usage error); without Docker the transport is "blocked"
        cp = subprocess.run([sys.executable, script, "--live", "--diagnose"], capture_output=True, text=True)
        self.assertNotIn("usage:", cp.stderr)
        self.assertEqual(clean.classify_idle(cp.returncode, cp.stdout, cp.stderr)[0], "busy")
        self.assertEqual(clean.classify_idle(0, "Two fresh idle responses observed; x", "")[0], "clear")


if __name__ == "__main__":
    unittest.main()
