"""Host-only tests for REL.4 round A: generated compose file, probe deck, judge, refusals and a stubbed-docker run."""
from pathlib import Path
import os
import runpy
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/checks/run-rel4-round-a"
RUN = runpy.run_path(str(SCRIPT))

LOG = "".join(f"IEF142I RL4PRB {s} - STEP WAS EXECUTED - COND CODE 0000\n"
               for s in ("AH1", "AH2", "AH3", "AH4", "ASPACE", "AVOL"))


class Offline(unittest.TestCase):
    def test_compose_isolates_the_recipient_system(self):
        text = RUN["compose_text"](Path("/tmp/rel4state"))
        self.assertIn("container_name: mvs-recipient", text)
        self.assertIn("name: bcplrecipient", text)
        for forbidden in ("mvs38j\n", "/workspace", "dasd.usr", "mvs-state", "3270:3270", "3505:3505", "8038:8038"):
            self.assertNotIn(forbidden, text)
        for port in ('"3271:3270"', '"3506:3505"', '"8039:8038"'):
            self.assertIn(port, text)
        self.assertEqual(4, text.count("type: bind"))

    def test_mount_into_mvs_state_is_refused(self):
        with self.assertRaises(SystemExit):
            RUN["compose_text"](ROOT / "mvs-state" / "x")

    def test_deck_fits_card_and_leaves_nothing_behind(self):
        deck = RUN["probe_deck"]()
        RUN["check_deck"](deck)
        self.assertNotIn("CATLG", deck)
        self.assertEqual(6, deck.count("DISP=(NEW,DELETE)"))
        self.assertIn("VOL=SER=TSO002", deck)
        self.assertNotIn("HERC02.BCPL", deck)

    def test_overlong_record_refused(self):
        with self.assertRaises(SystemExit):
            RUN["check_deck"]("//" + "X" * 80 + "\n")

    def test_judge(self):
        v, _ = RUN["judge"](LOG)
        self.assertEqual({"ALLOCATED"}, set(v.values()))
        bad = LOG.replace("AH2 - STEP WAS EXECUTED - COND CODE 0000", "AH2 - STEP WAS EXECUTED - COND CODE 0008")
        v, _ = RUN["judge"](bad)
        self.assertEqual("RC 8", v["H2"])
        v, _ = RUN["judge"]("")
        self.assertEqual({"NOT REACHED"}, set(v.values()))

    def test_check_mode_runs_offline(self):
        r = subprocess.run([str(SCRIPT), "--check"], capture_output=True, text=True)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("offline check PASS", r.stdout)

    def test_run_refuses_without_docker_or_when_declined(self):
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / "docker"
            stub.write_text("#!/bin/sh\nexit 1\n")
            stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
            env = {**os.environ, "PATH": tmp + os.pathsep + os.environ["PATH"]}
            r = subprocess.run([str(SCRIPT), "--run"], capture_output=True, text=True, env=env, input="N\n")
            self.assertNotEqual(0, r.returncode)
            self.assertFalse((ROOT / "workarea/rel4").exists() and any((ROOT / "workarea/rel4").iterdir()))


if __name__ == "__main__":
    unittest.main()


class Rehearsal(unittest.TestCase):
    """End-to-end pass through main() with docker, Hercules, the reader and the printer replaced by stand-ins."""

    def load(self):
        from importlib.machinery import SourceFileLoader
        from importlib.util import module_from_spec, spec_from_loader
        loader = SourceFileLoader("rel4a", str(SCRIPT))
        mod = module_from_spec(spec_from_loader("rel4a", loader))
        loader.exec_module(mod)
        return mod

    def go(self, answer, log=LOG, up_rc=0):
        mod = self.load()
        calls, started = [], []
        with tempfile.TemporaryDirectory() as tmp:
            mod.WORK = Path(tmp) / "rel4"
            mod.ROOT = Path(tmp)
            def fake_run(cmd, **kw):
                calls.append(cmd)
                if cmd[:2] == ["docker", "compose"]:
                    started.append(1)
                rc = up_rc if cmd[:2] == ["docker", "compose"] else 0
                out = "true" if cmd[:2] == ["docker", "inspect"] and "-f" in cmd else ""
                if cmd[:2] == ["docker", "inspect"] and "-f" not in cmd:
                    rc = 1  # recipient container does not exist yet
                return subprocess.CompletedProcess(cmd, rc, out, "")
            prt = mod.WORK / "state/prt/prt00e.txt"
            def fake_submit(deck, port=0):
                self.assertIn("RL4PRB", deck)
                prt.write_text("@@RL4 END@@\n" + log)
            mod.run = fake_run
            mod.git_gate = lambda: None
            mod.port_free = lambda p: not (started and p == 3506)
            mod.hercules = lambda cmd, port=0: "HHC01603I devlist"
            mod.submit = fake_submit
            mod.time.sleep = lambda s: None
            mod.wait_for = lambda fn, sec, step=5: fn() or True
            with patch("builtins.input", return_value=answer), patch("sys.argv", ["x", "--run"]), \
                    patch("builtins.print"):
                rc = mod.main()
            made = sorted(p.name for p in mod.WORK.iterdir()) if mod.WORK.exists() else []
            result = None
            for r in mod.WORK.glob("round-a/*/result.json"):
                result = __import__("json").loads(r.read_text())
            text = (mod.WORK / "compose.rel4.yaml").read_text() if made else ""
        return rc, calls, made, result, text

    def test_declined_creates_nothing(self):
        rc, calls, made, _, _ = self.go("y")
        self.assertEqual(1, rc)
        self.assertEqual([], made)
        self.assertFalse([c for c in calls if c[:2] == ["docker", "compose"]])

    def test_pass_run_uses_only_the_second_project(self):
        rc, calls, made, result, text = self.go("Y")
        self.assertEqual(0, rc)
        self.assertEqual({"ALLOCATED"}, set(result["verdict"].values()))
        compose = [c for c in calls if c[:2] == ["docker", "compose"]]
        self.assertEqual(1, len(compose))
        self.assertEqual(["docker", "compose", "-p", "bcplrecipient", "-f"], compose[0][:5])
        self.assertEqual("up", compose[0][6])
        flat = " ".join(" ".join(c) for c in calls)
        for word in ("mvs38j ", " rm", " down", " stop", " rename", "prune"):
            self.assertNotIn(word, flat.replace("inspect -f {{.State.Running}} mvs38j", ""))
        self.assertIn("mvs-recipient", text)

    def test_compose_failure_halts_before_any_job(self):
        rc, _, _, result, _ = self.go("Y", up_rc=1)
        self.assertEqual(2, rc)
        self.assertIsNone(result)

    def test_refused_probe_is_reported_not_hidden(self):
        bad = LOG.replace("ASPACE - STEP WAS EXECUTED - COND CODE 0000", "ASPACE - STEP WAS EXECUTED - COND CODE 0012")
        rc, _, _, result, _ = self.go("Y", log=bad)
        self.assertEqual("RC 12", result["verdict"]["SPACE"])
