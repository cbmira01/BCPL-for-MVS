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


# older console text before any offset: a complete earlier devlist that shows the right tape mounted
STALE = ("23:59:50 HHC01603I devlist\n23:59:50 HHC02279I 0:0480 3420 /tk5/tape/bcpl-0.2.0-rc1-BC0007.aws [1:0] IO[0] open\n"
         "23:59:51 HHC01603I devinit 480 /tk5/tape/old.aws\n")


def printed_report(member_text, job, crlf=False):
    """A job's printer output as the printer file holds it: banner pages, a form feed glued to the front of the first
    line of every SYSOUT data set, IEBGENER's blank first record, the job log after the data sets."""
    text = ("****A  START JOB    10 RL4P ****\n\f@@RL4B MEMBER@@\n"
            "\f\n" + member_text + "\f@@RL4B END@@\n" + log(job, 3) + "****A   END  JOB    10 RL4P ****\n")
    return text.replace("\n", "\r\n") if crlf else text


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

    def test_member_is_read_from_a_printer_report_with_form_feeds(self):
        m = member("native-only")
        for crlf in (False, True):
            body = self.m.member_text(printed_report(m, "RL4PNT", crlf))
            self.assertEqual(m, body)
            self.assertTrue(self.m.check_member(body))
        self.assertIsNone(self.m.member_text("no markers here\n"))

    def test_member_with_a_stray_carriage_control_character_still_reads(self):
        m = member("mr10-only")
        report = "\f@@RL4B MEMBER@@\n\f1" + m + "\f@@RL4B END@@\n"
        self.assertEqual(m, self.m.member_text(report))

    def test_truncated_member_is_refused(self):
        m = member("native-only")
        cut = "\n".join(m.splitlines()[:-1]) + "\n"
        self.assertFalse(self.m.check_member(self.m.member_text(printed_report(cut, "J"))))

    def test_check_report_offline_on_a_saved_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "MR10-print.report.txt"
            f.write_text(printed_report(member("mr10-only"), "RL4PMR"), newline="")
            r = subprocess.run([str(SCRIPT), "--check-report", str(f), "--profile", "MR10", "--site-prefix", "R8"],
                               capture_output=True, text=True)
            self.assertEqual(0, r.returncode, r.stderr)
            self.assertIn("//GO EXEC M10PROC,HLQ=HERC03,SITE=R8MR", r.stdout)
            self.assertIn("4 EDIT steps", r.stdout)
            f.write_text("garbage")
            r = subprocess.run([str(SCRIPT), "--check-report", str(f)], capture_output=True, text=True)
            self.assertNotEqual(0, r.returncode)

    def test_check_mode(self):
        r = subprocess.run([str(SCRIPT), "--check"], capture_output=True, text=True)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("HERC03.BCPL.R7MR.DIST.INST", r.stdout)

    def test_bad_site_prefix_refused(self):
        r = subprocess.run([str(SCRIPT), "--check", "--site-prefix", "X"], capture_output=True, text=True)
        self.assertNotEqual(0, r.returncode)


class Rehearsal(unittest.TestCase):
    """End-to-end passes through main(). The stand-in tape drive unloads after every job that reads the tape,
    and a tape job submitted to an empty drive never finishes, as on the bench."""

    def go(self, argv_extra=(), fail_job=None, answers=("Y",) * 4, containers="true", pre_zip=False, mounted=False,
           ro_ok=True, foreign=False, keep=None, no_echo=False, replay_after=None):
        m = load()
        m.A = m.load_round_a()
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            z = tmp / "a.zip"
            sha = make_zip(z)
            m.A.WORK = keep or (tmp / "rel4")
            m.A.ROOT = m.ROOT = m.A.WORK.parent
            (m.A.WORK / "state/tape").mkdir(parents=True, exist_ok=True)
            (m.A.WORK / "state/prt").mkdir(parents=True, exist_ok=True)
            (m.A.WORK / "state/prt/prt00e.txt").write_text("")
            if pre_zip:
                (m.A.WORK / "zip").mkdir(exist_ok=True)
            seen, cmds = [], []
            drive = {"mounted": mounted, "foreign": foreign}
            members = {"MR": member("mr10-only"), "NT": member("native-only"), "CB": member("combined")}

            logdir = m.A.WORK / "state/log"
            logdir.mkdir(parents=True, exist_ok=True)
            real = logdir / "3033-20261230T000000.000000000Z.log"
            real.write_text(STALE)
            link = logdir / "3033.log"
            if link.exists() or link.is_symlink():
                link.unlink()
            link.symlink_to(real.name)

            def rows(mounted, foreign):
                if foreign:
                    return "HHC02279I 0:0480 3420 /tk5/tape/other.aws IO[0] open\n"
                if mounted:
                    return f"HHC02279I 0:0480 3420 /tk5/tape/{NAME} [1:00000000] IO[0] open\n"
                return "HHC02279I 0:0480 3420 * IO[0] maxsize=0\n"

            def hercules(cmd, port=0):
                cmds.append(cmd)
                with open(real, "a") as fh:
                    if cmd.startswith("devinit"):
                        if " ro" in cmd and not ro_ok:
                            fh.write(f"00:00:01 HHC01603I {cmd}\n00:00:01 HHC00000E option error\n")
                            return "<html>stale body</html>"
                        drive["mounted"] = True
                        fh.write(f"00:00:01 HHC01603I {cmd}\n00:00:01 HHC01300I tape mounted\n")
                        return "<html>stale body</html>"
                    if no_echo:
                        return "<html>a clean-looking but unlogged body</html>"
                    resp = (f"00:00:02 HHC01603I devlist\n00:00:02 HHC02279I 0:000E 1403 prt/prt00e.txt open\n"
                            + "00:00:02 " + rows(drive["mounted"], drive["foreign"])
                            + "00:00:02 HHC02279I 0:0390 3390 dasd/tk5res.390 open\n")
                    fh.write(resp)
                    fh.write(replay_after.get("text", "") if replay_after else "")
                    fh.write(resp)  # a replayed copy of the same response
                return "<html>stale body</html>"

            def submit(deck, port=0):
                job = re.match(r"//(\w+)", deck)[1]
                seen.append((job, deck))
                uses_tape = "UNIT=480" in deck or "UNIT=&TU" in deck
                if uses_tape and not drive["mounted"]:
                    return  # waits for a mount that never comes
                prt = m.A.WORK / "state/prt/prt00e.txt"
                if "@@RL4B MEMBER@@" in deck:
                    suffix = re.search(r"BCPL\.R\d(\w\w)\.DIST\.INST", deck)[1]
                    out = printed_report(members[suffix], job)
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
                if uses_tape:
                    drive["mounted"] = False  # unload at the end of the job

            m.registry_digests = lambda: (sha, hashlib.sha256(AWS).hexdigest())
            m.default_zip = lambda: z
            m.A.git_gate = lambda: None
            m.A.container_state = lambda: containers
            m.A.hercules = hercules
            m.A.submit = submit
            m.A.wait_for = lambda fn, sec, step=5: fn() or None
            m.time.sleep = lambda s: None
            m.CONSOLE_WAIT = 0.2 if no_echo else 20
            answers = iter(answers)
            with patch("builtins.input", side_effect=lambda p: next(answers)), patch("getpass.getpass", return_value="PWD12345"), \
                    patch("sys.argv", ["x", "--run", "--zip", str(z), *argv_extra]), patch("builtins.print") as pr:
                try:
                    rc = m.main()
                except SystemExit as e:
                    rc = str(e)
            res = None
            for r in sorted(m.A.WORK.glob("round-b/*/result.json")):
                res = json.loads(r.read_text())
            edits = None
            for r in sorted(m.A.WORK.glob("round-b/*/edits.json")):
                edits = json.loads(r.read_text())
            evidence = "".join(p.read_text() for p in m.A.WORK.glob("round-b/*/*") if p.is_file())
            printed = "\n".join(str(c.args[0]) for c in pr.call_args_list if c.args)
        return rc, seen, res, edits, evidence, printed, cmds

    def test_full_pass_installs_three_profiles_and_remounts_between_jobs(self):
        rc, seen, res, edits, evidence, printed, cmds = self.go()
        self.assertEqual(0, rc)
        jobs = [j for j, _ in seen]
        self.assertEqual(["RL4BOOT", "RL4BMR", "RL4PMR", "RL4IMR", "RL4BNT", "RL4PNT", "RL4INT", "RL4BCB", "RL4PCB", "RL4ICB"], jobs)
        mounts = [c for c in cmds if c.startswith("devinit")]
        self.assertEqual(7, len(mounts))  # boot, 3 BT2 restores, 3 installs: the drive unloads after each
        self.assertTrue(all(c.endswith(" ro") for c in mounts))
        self.assertTrue(res["tape_image_unchanged"])
        self.assertIn("round b pass", printed.lower())
        deck = dict(seen)["RL4INT"]
        self.assertIn("//GO EXEC NATPROC,HLQ=HERC03,SITE=R7NT", deck)
        self.assertIn("USER=HERC03,PASSWORD=PWD12345", deck)
        self.assertIn("HERC03.BCPL.R7NT.DIST.INST", dict(seen)["RL4BNT"])
        self.assertNotIn("PWD12345", evidence)
        self.assertIn("the zip's own guide", printed)

    def test_ro_not_accepted_falls_back_and_says_so(self):
        rc, _, res, _, _, _, cmds = self.go(ro_ok=False)
        self.assertEqual(0, rc)
        self.assertIn("mounted without ro", json.dumps(res["mounts"]))
        self.assertTrue(any(c.startswith("devinit") and not c.endswith(" ro") for c in cmds))

    def test_already_mounted_tape_is_not_remounted(self):
        rc, _, _, _, _, _, cmds = self.go(mounted=True)
        self.assertEqual(0, rc)
        self.assertEqual(6, len([c for c in cmds if c.startswith("devinit")]))  # the first job found it mounted

    def test_foreign_media_is_never_displaced(self):
        rc, seen, _, _, _, _, cmds = self.go(foreign=True)
        self.assertIn("other media", str(rc))
        self.assertEqual([], seen)
        self.assertFalse([c for c in cmds if c.startswith("devinit")])

    def test_failed_bt2_stops_the_round_and_names_the_next_step(self):
        rc, seen, res, _, _, printed, _ = self.go(fail_job="RL4BNT")
        self.assertEqual(2, rc)
        self.assertEqual("RL4BNT", seen[-1][0])
        self.assertIn("--site-prefix R8", printed)
        self.assertIn("NATIVE BT2", res["stopped"])
        self.assertTrue(res["tape_image_unchanged"])

    def test_failed_install_does_not_start_the_next_profile(self):
        rc, seen, *_ = self.go(fail_job="RL4IMR")
        self.assertEqual(2, rc)
        self.assertNotIn("RL4BNT", [j for j, _ in seen])

    def test_retry_with_fresh_site_reuses_the_verified_folder(self):
        with tempfile.TemporaryDirectory() as keep:
            work = Path(keep) / "rel4"
            rc, *_ = self.go(fail_job="RL4BNT", keep=work)
            self.assertEqual(2, rc)
            rc, seen, res, _, _, printed, _ = self.go(["--site-prefix", "R8"], keep=work)
            self.assertEqual(0, rc, printed)
            self.assertIn("reusing the verified folder", printed)
            self.assertIn("HERC03.BCPL.R8NT.DIST.INST", dict(seen)["RL4BNT"])

    def test_modified_extracted_folder_is_refused_on_rerun(self):
        with tempfile.TemporaryDirectory() as keep:
            work = Path(keep) / "rel4"
            self.go(fail_job="RL4BNT", keep=work)
            (work / "zip/BT2.jcl").write_text("changed")
            rc, seen, *_ = self.go(["--site-prefix", "R8"], keep=work)
            self.assertIn("differs from the verified zip", str(rc))
            self.assertEqual([], seen)

    def test_stale_log_rows_before_the_offset_are_ignored(self):
        # STALE says the right tape is mounted; the drive is really empty, so a mount must happen
        rc, _, _, _, _, _, cmds = self.go()
        self.assertEqual(0, rc)
        self.assertTrue(any(c.startswith("devinit") for c in cmds))

    def test_a_replayed_conflicting_response_after_the_first_is_ignored(self):
        conflicting = ("00:00:03 HHC01603I devlist\n"
                       "00:00:03 HHC02279I 0:0480 3420 /tk5/tape/other.aws IO[0] open\n")
        rc, seen, *_ = self.go(replay_after={"text": conflicting})
        self.assertEqual(0, rc)
        self.assertEqual(10, len(seen))

    def test_body_of_the_http_response_is_never_trusted(self):
        rc, seen, *_ = self.go(no_echo=True)
        self.assertIn("cannot read the state", str(rc))
        self.assertEqual([], seen)

    def test_first_devlist_after_a_mount_is_not_the_one_before_it(self):
        mod = load()
        mod.A = mod.load_round_a()
        text = ("00:00:01 HHC01603I devlist\n00:00:01 HHC02279I 0:0480 3420 * IO[0]\n"
                "00:00:02 HHC01603I devinit 480 /tk5/tape/x.aws\n"
                "00:00:03 HHC01603I devlist\n00:00:03 HHC02279I 0:0480 3420 /tk5/tape/x.aws [1:0] open\n")
        before_mount = mod.first_response(text[:text.index("00:00:02")], "devlist")
        after_offset = text[text.index("00:00:02"):]
        self.assertEqual("EMPTY", mod.drive_row(before_mount)[0])
        self.assertEqual("MOUNTED", mod.drive_row(mod.first_response(after_offset, "devlist"))[0])
        self.assertIsNone(mod.first_response("00:00:01 HHC01603I devlist other\n", "devlist"))

    def test_declined_stage_one_creates_nothing(self):
        rc, seen, *_ = self.go(answers=("n",))
        self.assertEqual((1, []), (rc, seen))

    def test_requires_running_container(self):
        rc, seen, *_ = self.go(containers=None)
        self.assertIn("not running", str(rc))


if __name__ == "__main__":
    unittest.main()
