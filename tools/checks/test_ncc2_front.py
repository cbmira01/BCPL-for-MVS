"""JOB 614 boundaries, using synthetic records and sections."""
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

from ncc2_compare import Section, Relocation, check_code
from ncc2_fb80 import compare
from ncc2_review import review
from test_ncc2_fb80 import card

R = runpy.run_path(str(Path(__file__).with_name("run-ncc2-compiler")))


def decks(direct):
    ids = bytes.fromhex("00010001")
    full = [ids+bytes([12, 0, 0, i*4]) for i in range(13)]
    last = bytes.fromhex("000200010c00000c")
    if direct:
        bodies = [b"".join(full[:7]), b"".join(full[7:])+last]
    else:
        bodies = [ids+b"".join(bytes([13 if i < 12 else 12, 0, 0, i*4]) for i in range(13)), last]
    rows = [card("RLD", x) for x in bodies]+[card("END")]
    return b"".join(c[:72]+(f"BCPL{i:04}" if direct else f"{i:08}").encode("cp037")
                    for i, c in enumerate(rows, 1))


class Front(unittest.TestCase):
    def test_equal_size(self):
        a, b = decks(False), decks(True)
        raw, counts, bad = review("BCPL", a, b, True)
        self.assertFalse(bad)
        self.assertGreater(counts["RLD packing across cards"], 0)
        self.assertEqual(review("BCPL", a, b, False)[2], raw)
        for i in (6, 20, 23, 72, 80+17, 160+15, 160+32, 239):
            changed = b[:i]+b"!"+b[i+1:]
            self.assertTrue(review("BCPL", a, changed, True)[2])

    def test_instructions(self):
        for name, pos, last in (("SYN", 0x456, 16), ("SYN", 0x4a0, 16), ("LEX", 0x126c, 17),
                                ("TRNA", 0x08c, 16), ("CGC", 0xf44, 0)):
            def fragment(direct):
                inst = bytes([0x41, 0x70 if direct else 0x72, 0x27 if direct else 7, last])
                if name == "CGC":
                    inst = bytes.fromhex("41701000" if direct else "41710000")
                image = bytes.fromhex("5840f00c" if direct else "584f000c")
                data = dict(enumerate(image, 4))
                data.update(enumerate(inst, pos))
                return card("TXT", inst, 1, pos), Section(name, pos+4, data, (), None)
            x, a = fragment(False)
            y, b = fragment(True)
            self.assertEqual(len(compare(a, b, True)), 8)
            self.assertFalse(review(name, x, y, True)[2])
            self.assertTrue(review("BCPL", x, y, True)[2])
            with self.assertRaises(ValueError):
                compare(a, b, False)
            for i in (16, 19):
                u, v = [z[:i]+b"!"+z[i+1:] for z in (x, y)]
                self.assertTrue(review(name, u, v, True)[2])
            a.relocations = b.relocations = (Relocation(pos, name, 4, 1),)
            with self.assertRaises(ValueError):
                compare(a, b, True)
            a.relocations = b.relocations = ()
            a.data[pos] = b.data[pos] = 0x58
            with self.assertRaises(ValueError):
                compare(a, b, True)

    def test_lex_constant(self):
        def source(s):
            return b"@"*(2065*80) + s.ljust(80).encode("cp037") + b"@"*(47*80)
        files = dict(SRCIT=source(" DC X'80000000'"), SRCNT=source(" DC F'-2147483648'"),
                     OBJIT=b"T", OBJNT=b"T", OBJID=b"D", OBJND=b"D")
        self.assertIn("2066", check_code("LEX", files))
        for name, changes in (("SYN", {}), ("LEX", {"OBJID": b"!"}),
                              ("LEX", {"SRCNT": source(" DC F'-2147483647'")}),
                              ("LEX", {"SRCIT": files["SRCIT"][80:]+b"@"*80})):
            with self.assertRaises(ValueError):
                check_code(name, dict(files, **changes))

    def test_cgd_constant(self):
        def source(s):
            return b"@"*(2004*80) + s.ljust(80).encode("cp037") + b"@"*(72*80)
        files = dict(SRCIT=source(" DC X'80000000'"), SRCNT=source(" DC F'-2147483648'"),
                     OBJIT=b"T", OBJNT=b"T", OBJID=b"D", OBJND=b"D")
        self.assertIn("2005", check_code("CGD", files))
        for change in ({"OBJNT": b"!"}, {"OBJND": b"!"},
                       {"SRCNT": source(" DC F'-2147483647'")},
                       {"SRCIT": files["SRCIT"][80:]+b"@"*80},
                       {"SRCIT": files["SRCNT"], "SRCNT": files["SRCIT"]}):
            with self.assertRaises(ValueError):
                check_code("CGD", dict(files, **change))

    def test_replay_guard(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(R["N"], {"ROOT": Path(tmp)}):
            root = Path(tmp)
            (root/"workarea").mkdir()
            src = root/"NC2FRONT"
            src.mkdir()
            for key, value in {"revision.txt": "ba88b93929164c29e8821905d60a76d1d36cca94",
                               "NC2FRONT/review.jcl": "deck", "NC2FRONT/plan.json": "{}",
                               "NC2FRONT/job.txt": "614", "NC2FRONT/printer.cursor": "",
                               "NC2FRONT/submission.log": "JOB 614", "NC2FRONT/jes.report": "",
                               "NC2FRONT/jes.summary": "JOB 614  NC2FRONT\n"}.items():
                (root/key).write_text(value)

            def fake(name, plan, report, receipt, folder, *, repaired=False):
                self.assertEqual(repaired, name == "NC2LIB")
                for unit in R["JOBS"][name]:
                    (folder/unit).mkdir()
                    for key in ("SRCIT", "SRCNT", "OBJIT", "OBJID", "OBJNT", "OBJND"):
                        (folder/unit/key).write_bytes(b"data")
                return {"BCPL": [1, 3]}

            fake("NC2FRONT", {}, "", "", src)
            with patch.dict(R["replay_saved"].__globals__, {"judge": fake}), patch("builtins.print"):
                self.assertEqual(R["replay_saved"]("614", root, "deck", {}), {"BCPL": [1, 3]})
                (src/"LEX/OBJND").write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "retained"):
                    R["replay_saved"]("614", root, "deck", {})
                self.assertEqual((src/"LEX/OBJND").read_bytes(), b"changed")
                (src/"job.txt").write_text("612")
                with self.assertRaises(ValueError):
                    R["replay_saved"]("614", root, "deck", {})

                lib = root/"NC2LIB"
                lib.mkdir()
                (root/"revision.txt").write_text(R["RETAINED"]["627"][1])
                for key, value in {"review.jcl": "repaired", "plan.json": "{}",
                                   "job.txt": "627", "printer.cursor": "",
                                   "submission.log": "JOB 627", "jes.report": "",
                                   "jes.summary": "JOB 627  NC2LIB\n"}.items():
                    (lib/key).write_text(value)
                fake("NC2LIB", {}, "", "", lib, repaired=True)
                R["replay_saved"]("627", root, "repaired", {})
                with self.assertRaisesRegex(ValueError, "saved redacted JCL"):
                    R["replay_saved"]("627", root, "old", {})
                with self.assertRaisesRegex(ValueError, "revision"):
                    R["replay_saved"]("618", root, "repaired", {})

    def test_continuation(self):
        calls = []

        def replay(number, root, deck, plan):
            calls.append((number, root.name))
            return {key: [] for key in R["JOBS"][R["RETAINED"][number][0]]}

        args = ["--after-616", "front", "trans"]
        with patch.dict(R["A"], {"candidate": lambda _: "Z\n"}), \
                patch.dict(R["continuation"].__globals__, {"replay_saved": replay}):
            jobs, saved, flags = R["continuation"](args + ["--run"])
            self.assertEqual(calls, [("614", "front"), ("616", "trans")])
            self.assertEqual(jobs, ["NC2GEN", "NC2LIB"])
            self.assertEqual(set(saved), {"BCPL", "SYN", "LEX", "TRNA", "TRNB", "CGA"})
            self.assertEqual(flags, ["--run"])
            self.assertEqual(R["continuation"](args)[2], [])
            for bad in (args[:2], args[:2]+["--run"], args+["--run", "--run"]):
                with self.assertRaises(ValueError):
                    R["continuation"](bad)

    def test_617_continuation(self):
        args = ["--after-617", "front", "trans", "gen"]
        with patch.dict(R["A"], {"candidate": lambda _: "Z\n"}), patch.dict(
                R["continuation"].__globals__, {"replay_saved": lambda n, p, d, plan: {n: p.name}}):
            jobs, saved, flags = R["continuation"](args + ["--run"])
            self.assertEqual(jobs, ["NC2LIB"])
            self.assertEqual(saved, {"614": "front", "616": "trans", "617": "gen"})
            self.assertEqual(flags, ["--run"])
            for bad in (args[:-1], args[:-1]+["--run"], args+["--run", "--run"]):
                with self.assertRaises(ValueError):
                    R["continuation"](bad)

    def test_616_rejects_wrong_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"revision.txt").write_text(R["RETAINED"]["614"][1])
            with self.assertRaisesRegex(ValueError, "wrong JOB 616 revision"):
                R["replay_saved"]("616", root, "", {})

    def test_library_sites(self):
        for unit, pos in (("COMPBLIB", 0x4CE), ("COMPBLIB", 0xCD2),
                          ("BLIB", 0x4B0), ("BLIB", 0xC8C)):
            other = "BLIB" if unit == "COMPBLIB" else "COMPBLIB"

            def fragment(direct):
                inst = bytes.fromhex("41702710" if direct else "41720710")
                data = dict(enumerate(bytes.fromhex("5840f00c" if direct else "584f000c"), 4))
                data.update(enumerate(inst, pos))
                raw = card("TXT", inst, 1, pos)
                if pos == 0x4CE:
                    raw = card("TXT", bytes(54)+inst[:2], 1, pos-54) + card("TXT", inst[2:], 1, pos+2)
                return raw, Section("BLIB", pos+4, data, ())

            x, a = fragment(False)
            y, b = fragment(True)
            self.assertEqual(review(unit, x, y, True)[1:], ({f"LA +{pos:04X}": 2}, []))
            self.assertEqual(len(compare(a, b, True, unit=unit)), 8)
            self.assertTrue(review(other, x, y, True)[2])
            self.assertTrue(review(unit, y, x, True)[2])
            self.assertTrue(review(unit, x, y, False)[2])
            with self.assertRaises(ValueError):
                compare(a, b, True, unit=other)
            if pos == 0x4CE:
                self.assertTrue(review(unit, x[:80], y[:80], True)[2])
                self.assertTrue(review(unit, x, y[:97]+b"!"+y[98:], True)[2])
            for offset in range(pos, pos+4):
                a.relocations = b.relocations = (Relocation(offset, "BLIB", 1, 1),)
                with self.assertRaises(ValueError):
                    compare(a, b, True, unit=unit)

    def test_618_offline_only(self):
        args = ["--replay-618", "front", "trans", "gen", "lib"]
        with patch.dict(R["A"], {"candidate": lambda _: "Z\n"}), patch.dict(
                R["continuation"].__globals__, {"replay_saved": lambda n, p, d, plan: {n: p.name}}):
            jobs, saved, flags = R["continuation"](args)
            self.assertEqual((jobs, flags), ([], []))
            self.assertEqual(saved, {"614": "front", "616": "trans", "617": "gen", "618": "lib"})
            for bad in (args[:-1], args+["--run"], args[:-1]+["--run"]):
                with self.assertRaises(ValueError):
                    R["continuation"](bad)
