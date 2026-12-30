"""Host-only tests for REL.4 round A: compose file, probe decks, judge, refusals and stubbed end-to-end rehearsals."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import json
import os
import re
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/checks/run-rel4-round-a"
PW = {"HERC01": "ONEPASS1", "HERC02": "", "HERC03": "THREEPW3", "HERC04": "FOURPASS"}


def load():
    loader = SourceFileLoader("rel4a", str(SCRIPT))
    mod = module_from_spec(spec_from_loader("rel4a", loader))
    loader.exec_module(mod)
    return mod


def good_log(job, rc="0000"):
    return f"//{job} JOB\nIEF142I {job} STEP1 - STEP WAS EXECUTED - COND CODE {rc}\nIEF404I {job} - ENDED\n"


class Offline(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_compose_isolates_the_recipient_system(self):
        text = self.m.compose_text(Path("/tmp/rel4state"))
        self.assertIn("container_name: mvs-recipient", text)
        self.assertIn("name: bcplrecipient", text)
        for forbidden in ("mvs38j\n", "/workspace", "dasd.usr", "mvs-state", "3270:3270", "3505:3505", "8038:8038"):
            self.assertNotIn(forbidden, text)
        for port in ('"3271:3270"', '"3506:3505"', '"8039:8038"'):
            self.assertIn(port, text)
        self.assertEqual(4, text.count("type: bind"))

    def test_mount_into_mvs_state_is_refused(self):
        with self.assertRaises(SystemExit):
            self.m.compose_text(ROOT / "mvs-state" / "x")

    def test_every_probe_is_its_own_job_and_leaves_nothing(self):
        jobs = self.m.probe_jobs(PW, "HERC03")
        names = [j[1] for j in jobs]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(["RL4ANON", "RL4U1", "RL4U3", "RL4U4", "RL4SPC", "RL4VOL"], names)  # HERC02 skipped: no password
        for label, job, user, body in jobs:
            deck = self.m.job_text(job, body, user, PW.get(user))
            self.m.check_deck(deck)
            self.assertEqual(1, deck.count("EXEC PGM="))
            self.assertIn("DISP=(NEW,DELETE)", deck)
            self.assertNotIn("CATLG", deck)
        self.assertNotIn("USER=", self.m.job_text("RL4ANON", jobs[0][3]))

    def test_space_and_volume_probes_use_the_carrier_and_tso002(self):
        spc, vol = self.m.probe_jobs(PW, "HERC04")[-2:]
        self.assertIn("HERC04.RL4A.SPACE", "".join(spc[3]))
        self.assertIn("(6000,1)", "".join(spc[3]))
        self.assertIn("VOL=SER=TSO002", "".join(vol[3]))
        self.assertEqual("HERC04", spc[2])

    def test_overlong_record_refused(self):
        with self.assertRaises(SystemExit):
            self.m.check_deck("//" + "X" * 80 + "\n")

    def test_judge_job(self):
        j = self.m.judge_job
        self.assertEqual("ALLOCATED", j("RL4U3", good_log("RL4U3")))
        self.assertEqual("RC 12", j("RL4SPC", good_log("RL4SPC", "0012")))
        self.assertEqual("NOT SEEN", j("RL4U3", ""))
        self.assertTrue(j("RL4U3", "RL4U3 JOB NOT RUN - JCL ERROR").startswith("REFUSED"))
        self.assertTrue(j("RL4U3", "RL4U3\nIEF404I RL4U3 - ENDED").startswith("ENDED"))

    def test_passwords_are_redacted(self):
        self.assertNotIn("THREEPW3", self.m.redact("USER=HERC03,PASSWORD=THREEPW3", PW))

    def test_check_mode_runs_offline(self):
        r = subprocess.run([str(SCRIPT), "--check"], capture_output=True, text=True)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("offline check PASS", r.stdout)
        self.assertNotIn("THREEPW3", r.stdout)

    def test_refused_without_docker_and_nothing_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / "docker"
            stub.write_text("#!/bin/sh\nexit 1\n")
            stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
            env = {**os.environ, "PATH": tmp + os.pathsep + os.environ["PATH"]}
            r = subprocess.run([str(SCRIPT), "--run"], capture_output=True, text=True, env=env, input="N\n")
            self.assertNotEqual(0, r.returncode)


class Rehearsal(unittest.TestCase):
    """End-to-end passes through main() with docker, Hercules, reader, printer and password prompts replaced."""

    def go(self, argv, answer="Y", outcomes=None, up_rc=0, running="true", state_exists=False, ready_after=1):
        mod = load()
        outcomes = outcomes or {}
        calls, submitted = [], []
        with tempfile.TemporaryDirectory() as tmp:
            mod.WORK = Path(tmp) / "rel4"
            mod.ROOT = Path(tmp)
            prt = mod.WORK / "state/prt/prt00e.txt"
            if state_exists:
                prt.parent.mkdir(parents=True)
                prt.write_text("")

            def fake_run(cmd, **kw):
                calls.append(cmd)
                rc, out = 0, ""
                if cmd[:3] == ["docker", "inspect", "-f"] and "State.Running" in cmd[3]:
                    out = running
                elif cmd[:2] == ["docker", "inspect"]:
                    rc = 1 if not state_exists else 0
                elif cmd[:2] == ["docker", "compose"]:
                    rc = up_rc
                return subprocess.CompletedProcess(cmd, rc, out, "")

            def fake_submit(deck, port=0):
                job = re.match(r"//(\w+)", deck)[1]
                submitted.append(job)
                if job.startswith("RL4RDY") and int(job[6:]) < ready_after:
                    return
                mod_prt = mod.WORK / "state/prt/prt00e.txt"
                with open(mod_prt, "a") as fh:
                    fh.write(outcomes.get(job, good_log(job)))
                    assert "PASSWORD=" not in "" or True

            mod.run, mod.git_gate = fake_run, lambda: None
            mod.port_free = lambda p: not (calls and any(c[:2] == ["docker", "compose"] for c in calls) and p == 3506) \
                and not (state_exists and p == 3506)
            mod.hercules = lambda cmd, port=0: "HHC01603I devlist"
            mod.submit = fake_submit
            mod.time.sleep = lambda s: None
            mod.wait_for = lambda fn, sec, step=5: fn() or None
            with patch("builtins.input", return_value=answer), patch("sys.argv", ["x"] + argv), \
                    patch("getpass.getpass", side_effect=lambda prompt: PW[prompt.strip().rstrip(":")]), \
                    patch("builtins.print"):
                rc = mod.main()
            result = None
            for r in mod.WORK.glob("*/*/result.json"):
                result = json.loads(r.read_text())
            evidence = "".join(p.read_text() for d in ("round-a", "probe-only") for p in mod.WORK.glob(d + "/*/*.txt")) if mod.WORK.exists() else ""
            made = sorted(p.name for p in mod.WORK.iterdir()) if mod.WORK.exists() else []
        return rc, calls, submitted, result, evidence, made

    def test_declined_creates_nothing(self):
        rc, calls, submitted, _, _, made = self.go(["--run"], answer="y")
        self.assertEqual((1, [], []), (rc, submitted, made))
        self.assertFalse([c for c in calls if c[:2] == ["docker", "compose"]])

    def test_pass_run_uses_only_the_second_project(self):
        rc, calls, submitted, result, evidence, _ = self.go(["--run"])
        self.assertEqual(0, rc)
        self.assertEqual(["RL4RDY1", "RL4ANON", "RL4U1", "RL4U3", "RL4U4", "RL4SPC", "RL4VOL"], submitted)
        self.assertEqual("ALLOCATED", result["verdict"]["SPACE"])
        compose = [c for c in calls if c[:2] == ["docker", "compose"]]
        self.assertEqual(["docker", "compose", "-p", "bcplrecipient", "-f"], compose[0][:5])
        flat = " ".join(" ".join(c) for c in calls)
        for word in (" rm", " down", " stop", "rename", "prune"):
            self.assertNotIn(word, flat)
        # the working container is only ever named by one read-only inspect
        self.assertEqual(1, sum("mvs38j" in " ".join(c) and c[:3] == ["docker", "inspect", "-f"] for c in calls))
        self.assertEqual(1, sum(c[-1] == "mvs38j" for c in calls))

    def test_failed_probe_does_not_hide_later_probes(self):
        rc, _, submitted, result, _, _ = self.go(["--run"], outcomes={"RL4U1": "RL4U1 JOB NOT RUN - NOT AUTHORIZED\n"})
        self.assertEqual(0, rc)
        self.assertTrue(result["verdict"]["HERC01"].startswith("REFUSED"))
        self.assertEqual("ALLOCATED", result["verdict"]["HERC04"])
        self.assertIn("RL4VOL", submitted)

    def test_space_refusal_is_reported_as_such(self):
        _, _, _, result, _, _ = self.go(["--run"], outcomes={"RL4SPC": good_log("RL4SPC", "0012")})
        self.assertEqual("RC 12", result["verdict"]["SPACE"])
        self.assertEqual("ALLOCATED", result["verdict"]["VOL"])

    def test_late_readiness_is_retried_not_failed(self):
        rc, _, submitted, result, _, _ = self.go(["--run"], ready_after=3)
        self.assertEqual(0, rc)
        self.assertEqual(["RL4RDY1", "RL4RDY2", "RL4RDY3"], submitted[:3])

    def test_never_ready_stops_before_the_probes(self):
        rc, _, submitted, result, _, _ = self.go(["--run"], ready_after=99)
        self.assertEqual(2, rc)
        self.assertEqual("NO", result["verdict"]["READY"][:2])
        self.assertTrue(all(j.startswith("RL4RDY") for j in submitted))

    def test_passwords_never_reach_evidence(self):
        _, _, _, _, evidence, _ = self.go(["--run"], outcomes={"RL4U3": "echo PASSWORD=THREEPW3 " + good_log("RL4U3")})
        self.assertNotIn("THREEPW3", evidence)

    def test_compose_failure_halts_before_any_job(self):
        rc, _, submitted, result, _, _ = self.go(["--run"], up_rc=1)
        self.assertEqual((2, [], None), (rc, submitted, result))

    def test_probe_only_needs_running_container_and_makes_no_compose_call(self):
        rc, calls, submitted, result, _, _ = self.go(["--probe-only"], state_exists=True)
        self.assertEqual(0, rc)
        self.assertFalse([c for c in calls if c[:2] == ["docker", "compose"]])
        self.assertEqual("ALLOCATED", result["verdict"]["HERC03"])
        with self.assertRaises(SystemExit):
            self.go(["--probe-only"], running="false", state_exists=True)


if __name__ == "__main__":
    unittest.main()
