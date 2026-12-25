"""Offline checks of suite 017. All submission and live commands are intercepted."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch, Mock

SCRIPT = Path(__file__).resolve().parents[1]/"tests/run-native-compiler-equivalence"
R = runpy.run_path(str(SCRIPT))["main"].__globals__
C = R["contract"]


class Equivalence(unittest.TestCase):
    def test_plan(self):
        self.assertEqual(len(C.jobs(C.IDS)), 18)
        self.assertEqual(C.jobs(["NCCEMPTY"]), ["NC2CGB", "NC2ENTRY"])
        self.assertEqual(C.jobs(C.COMPILER), ["NC2CGB", *C.COMPILER])
        self.assertEqual(C.jobs(C.VISITS), ["NC2CGB", "NC2SITES", "NC2RUN"])
        for bad in (["NC2LIB"], ["NC2VISIT-P"], ["NC2CHK"]*2, ["NC2CGB"]):
            with self.assertRaises(ValueError):
                C.selection(bad)

    def test_preflight_no_submission(self):
        with patch.dict(R["B"], collect=self.fail, execute=self.fail), redirect_stdout(StringIO()) as out:
            R["preflight"](R["N"]["CORE"]["load_config"](), C.IDS)
        names = [l.split()[1] for l in out.getvalue().splitlines() if l.startswith("CHECK ")]
        self.assertEqual(names, C.jobs(C.IDS))

    def test_campaign(self):
        # Use the real private templates, intercept the boundary to JES.
        config = R["N"]["CORE"]["load_config"]()
        calls = []

        def collect(job, deck, plan, cfg, folder, *, judge, limit):
            self.assertEqual(limit, 0)
            self.assertEqual(folder, root/job)
            folder.mkdir()
            calls.append(job)
            (folder/"job.txt").write_text(str(len(calls)))
            if job == "NC2CGB":
                (folder/"candidate.intcode").write_text("Z\n")
            judge(job, plan, "", "", folder)

        def visits(*args, objects, outcomes):
            self.assertEqual(objects, decks)
            outcomes.update(dict.fromkeys(C.VISITS, "PASS"))

        decks = {a: bytes(1360 if mode == "OFF" else 1680)
                 for a, (mode, _) in R["V"]["ARMS"].items()}
        inventory = Mock()
        def compiler(name, *args, repaired):
            self.assertTrue(repaired)
            return {name: []}
        with TemporaryDirectory() as tmp, patch.dict(R["B"], collect=collect), \
                patch.dict(R["R"], check_build=lambda *a, **kw: None), \
                patch.dict(R["A"], candidate=lambda f: f.read_text()), \
                patch.dict(R["G"], judge=compiler, inventory=inventory), \
                patch.dict(R["V"], judge=visits), patch.dict(R["S"], judge=lambda *a: None), \
                patch.dict(R, fresh_objects=lambda path: decks):
            root = Path(tmp)
            ids = [*C.COMPILER, *C.VISITS]
            states = dict.fromkeys(ids, "NOT_RUN")
            R["campaign"](config, ids, root, states, {})
            self.assertEqual(calls, C.jobs(ids))
            self.assertEqual(states, dict.fromkeys(ids, "PASS"))
            inventory.assert_called_once_with({k: [] for k in C.COMPILER})

    def test_fresh_site_objects(self):
        live, frozen = "  24 DEC 26", C.FROZEN_DATE
        stamp = lambda d: b"\x0b" + d.encode("cp037")
        with TemporaryDirectory() as tmp, patch.dict(R["V"]["FROZEN"], sha256={}):
            root = Path(tmp)
            (root/"jes.summary").write_text("JOB 1862  NC2SITES\nNCC2 PRIVATE\n24 DEC 26  23.09.58 - 23.10.56\n")
            for mode in R["V"]["MODES"]:
                folder = root/mode
                folder.mkdir()
                sites = [] if mode == "OFF" else [
                    dict(bal=s["bal"], counter=s["bal"]+4, proc=s["proc"],
                         kind="entry" if s["block"] == "entry" else "site")
                    for s in R["V"]["SITES"]]
                (folder/"sites.json").write_text(json.dumps(sites))
                pins = R["V"]["FROZEN"]["sha256"][mode] = {}
                for key in ("SRCIT", "SRCNT", "OBJIT", "OBJID", "OBJNT", "OBJND"):
                    body = (mode+key).encode()
                    if key.startswith("SRC"):
                        card = lambda d: ("".join(f" DC X'{c}'".ljust(80) for c in
                                                  [(stamp(d).hex().upper())[i:i+8] for i in range(0, 24, 8)])).encode("cp037")
                        raw, pinned = card(live), card(frozen)
                        raw, pinned = raw, pinned
                    else:
                        end = lambda ddd: ("\x02END".ljust(30) + "15741SC103 0201" + ddd).ljust(80).encode("cp037")
                        if key in ("OBJIT", "OBJNT"):
                            raw, pinned = (body + stamp(live)).ljust(80, b"\x40") + end("26358"), (body + stamp(frozen)).ljust(80, b"\x40") + end("26357")
                        else:
                            raw, pinned = body + stamp(live), body + stamp(frozen)
                    (folder/key).write_bytes(raw)
                    pins[key] = R["R"]["digest"](pinned)
            objects = R["fresh_objects"](root)
            self.assertEqual(len(objects), 12)
            self.assertEqual(objects["L"], b"CPOBJND" + stamp(live))   # transferred unchanged, not retimed
            self.assertEqual(objects["K"][:7], b"CPOBJNT")
            (root/"CP/OBJND").write_bytes(b"changed" + stamp(live))
            self.assertRaisesRegex(ValueError, "CP OBJND", R["fresh_objects"], root)
            (root/"CP/OBJND").write_bytes(b"CPOBJND" + stamp("  25 DEC 26"))
            self.assertRaisesRegex(ValueError, "section stamp", R["fresh_objects"], root)

    def test_failed_prerequisite_stops_submission(self):
        with TemporaryDirectory() as tmp, patch.dict(R["B"], collect=Mock(side_effect=ValueError("stop"))):
            ids = ["NC2STORE", "NC2SECTS"]
            states = dict.fromkeys(ids, "NOT_RUN")
            with self.assertRaisesRegex(ValueError, "stop"):
                R["campaign"](R["N"]["CORE"]["load_config"](), ids, Path(tmp), states, {})
            self.assertEqual(R["B"]["collect"].call_count, 1)
            self.assertEqual(set(states.values()), {"NOT_RUN"})

    def test_invalid_evidence(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root/"workarea"/C.NAME/"run"
            folder.mkdir(parents=True)
            log = f"NCC EVIDENCE: {folder}\n"
            ids = ["NC2WORDS"]
            data = dict(schema=1, suite=C.NAME, status="PASS",
                        cases=[dict(id=ids[0], status="PASS")], jobs={})
            summary = folder/"summary.json"
            summary.write_text(json.dumps(data))
            self.assertRaisesRegex(ValueError, "inventory", C.parse, log, ids, 0, root)
            self.assertRaisesRegex(ValueError, "status", C.parse, log, ids, 1, root)
            self.assertRaises(ValueError, C.parse, log+log, ids, 0, root)
            for job in C.jobs(ids):
                (folder/job).mkdir()
                data["jobs"][job] = str(len(data["jobs"])+1)
                (folder/job/"job.txt").write_text(data["jobs"][job])
            summary.write_text(json.dumps(data))
            self.assertEqual(C.parse(log, ids, 0, root)["status"], "PASS")
            (folder/"NC2WORDS/job.txt").write_text("3")
            self.assertRaisesRegex(ValueError, "identity", C.parse, log, ids, 0, root)
