"""Host-only tests for REL.4 round B: zip verification, edits, judging and a stubbed end-to-end rehearsal
that uses the real installer renderer and the real bootstrap decks."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/checks/run-rel4-round-b"
sys.path.insert(0, str(ROOT / "tools/distribution"))
import mvs_release as mvs  # noqa: E402
import release as rel  # noqa: E402

MANIFEST = yaml.safe_load((ROOT / "packaging/distribution/manifest/releases/BCPL-0.2.0-rc1.yaml").read_text())
SIZES = {int(k): tuple(v) for k, v in MANIFEST["producer_inputs"]["allocations"].items()}
AWS = b"fake tape image"
NAME = "bcpl-0.2.0-rc1-BC0007.aws"


def load():
    loader = SourceFileLoader("rel4b", str(SCRIPT))
    mod = module_from_spec(spec_from_loader("rel4b", loader))
    loader.exec_module(mod)
    return mod


def member(profile):
    return rel.render_install_jcl(MANIFEST, SIZES, profile, hlq="HERC02", site={"mr10-only": "R0007MR", "native-only": "R0007NT",
                                  "combined": "R0007CB"}[profile], tape_unit="480", dasd_unit="SYSDA", dasd_vol="TSO002", tailor=True)


def make_zip(path, tamper=None):
    boot, bt2 = mvs.bootstrap_decks("HERC02.BCPL.R0007MR", volser="BC0007", tape_unit="480", dasd_unit="SYSDA", dasd_vol="TSO002")
    entries = {NAME: AWS, "README.md": b"# guide\nMount the AWS read-only.\n", "BOOT.jcl": boot.encode(), "BT2.jcl": bt2.encode(),
               "VERIFICATION.json": b"{}\n"}
    entries["SHA256SUMS"] = "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in sorted(entries.items())).encode()
    if tamper:
        entries[tamper] = b"changed"
    with zipfile.ZipFile(path, "w") as z:
        for n, b in sorted(entries.items()):
            z.writestr(n, b)
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def log(job, steps, rc="0000"):
    body = "".join(f"IEF142I {job} S{i:04d} - STEP WAS EXECUTED - COND CODE {rc}\n" for i in range(steps))
    return f"{body}IEF404I {job} - ENDED\n"


class Offline(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_zip_verifies_and_tampering_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            z = Path(tmp) / "a.zip"
            sha = make_zip(z)
            entries, aws = self.m.verify_zip(z, sha, hashlib.sha256(AWS).hexdigest())
            self.assertEqual(NAME, aws)
            with self.assertRaises(SystemExit):
                self.m.verify_zip(z, "0" * 64, hashlib.sha256(AWS).hexdigest())
            with self.assertRaises(SystemExit):
                self.m.verify_zip(z, sha, "1" * 64)
            z2 = Path(tmp) / "b.zip"
            sha2 = make_zip(z2, tamper="BT2.jcl")
            with self.assertRaises(SystemExit):
                self.m.verify_zip(z2, sha2, hashlib.sha256(AWS).hexdigest())

    def test_install_deck_edits_only_what_the_guide_names(self):
        edits = self.m.Edits()
        m = member("native-only")
        deck = self.m.install_deck(m, "NATPROC", "R7NT", "R0007NT", edits, "NATIVE member")
        go = deck.index("\n//GO EXEC NATPROC") + 1
        head, tail = deck[:go], deck[go:]
        self.assertEqual(m[:m.index("\n//GO EXEC NATPROC") + 1], head)  # the PROC is untouched
        self.assertIn("//GO EXEC NATPROC,HLQ=HERC03,SITE=R7NT", tail)
        self.assertNotIn("HERC02", tail)
        self.assertNotIn("R0007NT", tail)
        self.assertEqual(10, len(re.findall(r"(?m)^//T\d{4} EXEC", deck)))
        self.assertEqual(4, len(edits.rows))  # GO card, dataset names, HLQ change, SITE change
        for line in deck.splitlines():
            self.assertTrue(len(line) <= 71 or not line.startswith("//") or line.startswith("//*"))

    def test_unexpected_go_card_is_refused(self):
        with self.assertRaises(SystemExit):
            self.m.install_deck(member("combined").replace("//GO EXEC ALLPROC", "//GO EXEC ALLPROC,SITE=X"),
                                "ALLPROC", "R7CB", "R0007CB", self.m.Edits(), "x")

    def test_judge(self):
        j = self.m.judge_job
        self.assertTrue(j("J", log("J", 3), 3)[0])
        self.assertFalse(j("J", log("J", 3, "0008"), 3)[0])
        self.assertFalse(j("J", log("J", 2), 3)[0])
        self.assertFalse(j("J", "", 1)[0])
        self.assertFalse(j("J", log("J", 1) + "IEF450I J ABEND", 1)[0])

    def test_check_mode(self):
        r = subprocess.run([str(SCRIPT), "--check"], capture_output=True, text=True)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("HERC03.BCPL.R7MR.DIST.INST", r.stdout)

    def test_bad_site_prefix_refused(self):
        r = subprocess.run([str(SCRIPT), "--check", "--site-prefix", "X"], capture_output=True, text=True)
        self.assertNotEqual(0, r.returncode)


class Rehearsal(unittest.TestCase):
    def go(self, fail_job=None, answers=("Y",) * 4, containers="true", pre_zip=False):
        m = load()
        m.A = m.load_round_a()
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            z = tmp / "a.zip"
            sha = make_zip(z)
            m.A.WORK = tmp / "rel4"
            m.A.ROOT = tmp
            m.ROOT = tmp
            (m.A.WORK / "state/tape").mkdir(parents=True)
            (m.A.WORK / "state/prt").mkdir(parents=True)
            (m.A.WORK / "state/prt/prt00e.txt").write_text("")
            if pre_zip:
                (m.A.WORK / "zip").mkdir()
            seen = []
            members = {"MR": member("mr10-only"), "NT": member("native-only"), "CB": member("combined")}

            def submit(deck, port=0):
                job = re.match(r"//(\w+)", deck)[1]
                seen.append((job, deck))
                prt = m.A.WORK / "state/prt/prt00e.txt"
                if "@@RL4B MEMBER@@" in deck:
                    suffix = re.search(r"BCPL\.R7(\w\w)\.DIST\.INST", deck)[1]
                    out = "\n@@RL4B MEMBER@@\n\n" + members[suffix] + "@@RL4B END@@\n" + log(job, 3)
                elif job.startswith("RL4I"):
                    r = len(re.findall(r"(?m)^//R\d{4} EXEC", deck))
                    t = len(re.findall(r"(?m)^//T\d{4} EXEC", deck))
                    out = log(job, r + t)
                else:
                    out = log(job, 1)
                if job == fail_job:
                    out = log(job, 1, "0008")
                with open(prt, "a") as fh:
                    fh.write(out)

            m.registry_digests = lambda: (sha, hashlib.sha256(AWS).hexdigest())
            m.A.git_gate = lambda: None
            m.A.container_state = lambda: containers
            m.A.hercules = lambda cmd, port=0: f"0480 3420 /tk5/tape/{NAME} " if "devlist" in cmd or "devinit" in cmd else ""
            m.A.submit = submit
            m.A.wait_for = lambda fn, sec, step=5: fn() or None
            m.time.sleep = lambda s: None
            answers = iter(answers)
            with patch("builtins.input", side_effect=lambda p: next(answers)), patch("getpass.getpass", return_value="PWD12345"), \
                    patch("sys.argv", ["x", "--run", "--zip", str(z)]), patch("builtins.print") as pr:
                try:
                    rc = m.main()
                except SystemExit as e:
                    rc = str(e)
            res = None
            for r in m.A.WORK.glob("round-b/*/result.json"):
                res = json.loads(r.read_text())
            edits = None
            for r in m.A.WORK.glob("round-b/*/edits.json"):
                edits = json.loads(r.read_text())
            evidence = "".join(p.read_text() for p in m.A.WORK.glob("round-b/*/*") if p.is_file())
            printed = "\n".join(str(c.args[0]) for c in pr.call_args_list if c.args)
        return rc, seen, res, edits, evidence, printed

    def test_full_pass_installs_three_profiles(self):
        rc, seen, res, edits, evidence, printed = self.go()
        self.assertEqual(0, rc)
        jobs = [j for j, _ in seen]
        self.assertEqual(["RL4BOOT", "RL4BMR", "RL4PMR", "RL4IMR", "RL4BNT", "RL4PNT", "RL4INT", "RL4BCB", "RL4PCB", "RL4ICB"], jobs)
        self.assertIn("round b pass".lower(), printed.lower())
        deck = dict(seen)["RL4INT"]
        self.assertIn("//GO EXEC NATPROC,HLQ=HERC03,SITE=R7NT", deck)
        self.assertIn("USER=HERC03,PASSWORD=PWD12345", deck)
        bt2 = dict(seen)["RL4BNT"]
        self.assertIn("HERC03.BCPL.R7NT.DIST.INST", bt2)
        self.assertNotIn("PWD12345", evidence)
        self.assertTrue(all("edit" in e or e["n"] for e in edits))
        self.assertIn("the zip's own guide", printed)

    def test_failed_bt2_stops_the_round_and_names_the_next_step(self):
        rc, seen, res, _, _, printed = self.go(fail_job="RL4BNT")
        self.assertEqual(2, rc)
        self.assertEqual("RL4BNT", seen[-1][0])
        self.assertIn("--site-prefix R8", printed)
        self.assertIn("NATIVE BT2", res["stopped"])

    def test_failed_install_does_not_start_the_next_profile(self):
        rc, seen, _, _, _, _ = self.go(fail_job="RL4IMR")
        self.assertEqual(2, rc)
        self.assertNotIn("RL4BNT", [j for j, _ in seen])

    def test_declined_stage_one_creates_nothing(self):
        rc, seen, res, _, _, _ = self.go(answers=("n",))
        self.assertEqual((1, []), (rc, seen))

    def test_existing_zip_directory_is_not_overwritten(self):
        rc, seen, *_ = self.go(pre_zip=True)
        self.assertIn("exists", str(rc))
        self.assertEqual([], seen)

    def test_requires_running_container(self):
        rc, seen, *_ = self.go(containers=None)
        self.assertIn("not running", str(rc))


if __name__ == "__main__":
    unittest.main()
