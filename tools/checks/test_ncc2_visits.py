"""Independent OFF, P and CP fixtures for the JOB 624 execution gate."""
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from unittest.mock import patch

from ncc2_compare import Section

R = runpy.run_path(str(Path(__file__).with_name("run-ncc2-visits")))
GROUPS = [
    ("START", "038", [1]),
    ("NOTRIP", "0E0 0F4 114 124 138", [1,0,1,1,1]),
    ("PARITY", "154 174 198 1AC 1C0 1D4 1E8 1FC", [1,4,2,2,4,5,1,1]),
    ("NESTED", "218 238 260 280 294 2B4 2C8 2DC", [1,2,6,8,2,3,1,1]),
    ("EARLY", "2F8 314 334 340 360 374 388 394", [1,3,1,2,3,1,1,0]),
]


def sample(mode):
    off = mode == "OFF"
    size = 752 if off else 1008
    data = bytearray(size)
    data[10:12] = size.to_bytes(2,"big")
    words, lines = [], []
    for i,(name, offsets, visits) in enumerate(GROUPS):
        positions = [int(x,16) for x in offsets.split()]
        entry = 52+80*i if off else positions[0]-4
        data[entry-8:entry] = bytes([7])+name.ljust(7).encode("cp037")
        line = f"{10000+entry//4}/{name:<7}"
        if not off:
            line += ":      1"
            words.extend(visits)
            for pos, n in zip(positions[1:], visits[1:], strict=True):
                line += f"    {10000+pos//4}:{n:7}"
        lines.append(line)
    body = "\n".join(lines)
    report = (f"NC2 VALUES 7 1422 1226 132\nMAP AND COUNTS FROM 10000(009C40) TO {10000+size//4}\n"
              f"  10000  SECTION NC2VISIT   COMPILED ON 22 DEC 26   LENGTH {size//4} WORDS\n"
              f"{body}\nNC2 VISITS DONE\n"+"".join(f"NC2RAW {n:08X}\n" for n in words))
    return report, Section("NC2VISIT",size,dict(enumerate(data)),())


class Visits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = R["N"]["CORE"]["load_config"]()
        cls.objects = {a: bytes([ord(a)])*(1360 if m=="OFF" else 1680)
                       for a,(m,k) in R["ARMS"].items()}
        cls.deck, cls.plan = R["build"](cls.config,"Z\n",cls.objects)["NC2RUN"]

    def test_private_matrix(self):
        self.assertEqual(len(self.plan["steps"]),74)
        self.assertEqual(self.deck.count("PGM=*.LCOPY.SYSLMOD"),12)
        self.assertEqual(self.deck.count("PGM=*.HEXLINK.SYSLMOD"),12)
        self.assertEqual(self.deck.count("PGM=*.LAPP"),12)
        self.assertEqual(self.deck.count("//RAWOUT   DD"),8)
        self.assertNotIn('SECTION "NC2VISIT"',self.deck)
        self.assertNotIn("RSTCOMP",self.deck)
        self.assertEqual(re.findall(r"^         DC    H'(\d+)'$",self.deck,re.M),
                         [str(int(p,16)+4) for _,offsets,_ in GROUPS for p in offsets.split()])

    def test_copy_bytes(self):
        src = R["copier"](self.objects)
        parts = re.split(r"(?m)^OBJ([A-L]) +DS +0C$",src)
        self.assertEqual(len(parts),25)
        for k, body in zip(parts[1::2],parts[2::2]):
            values = re.findall(r"DC +X'([0-9A-F]{40})'",body)
            self.assertEqual(bytes.fromhex("".join(values)),self.objects[k])
        with self.assertRaises(ValueError):
            R["copier"](dict(self.objects,A=self.objects["A"][:-1]))

    def test_frozen_map(self):
        rows = []
        for name, offsets, _ in GROUPS:
            for i,pos in enumerate(offsets.split()):
                rows.append(dict(proc=name,bal=int(pos,16),counter=int(pos,16)+4,
                                 kind="entry" if i==0 else "site"))
        R["verify_sites"]("OFF",[])
        for m in ("P","CP"):
            R["verify_sites"](m,rows)
            with self.assertRaises(ValueError):
                R["verify_sites"](m,rows[:-1])
        rows[0]["counter"] += 4
        with self.assertRaises(ValueError):
            R["verify_sites"]("CP",rows)

    def test_map_and_raw(self):
        for m in ("OFF","P","CP"):
            report, sec = sample(m)
            got = R["observations"](report,m,sec)
            self.assertEqual(len(got["entries"]),5)
            self.assertEqual(len(got["sites"]),0 if m=="OFF" else 25)
            self.assertEqual(sum(got["raw"]),0 if m=="OFF" else 61)
            for bad in (report.replace("1422","1421"),report.replace("009C40","009C44"),
                        report.replace("EARLY","BAD"),report+"NC2RAW 00000000\n"):
                with self.assertRaises(ValueError):
                    R["observations"](bad,m,sec)

    def test_section_heading(self):
        for mode in ("OFF", "P", "CP"):
            report, sec = sample(mode)
            heading = next(line for line in report.splitlines(True) if "SECTION" in line)
            for replacement in ("", heading*2, heading.replace("NC2VISIT", "OTHER"),
                                heading.replace("10000", "10001"),
                                re.sub(r"LENGTH [0-9]+", "LENGTH 1", heading)):
                with self.assertRaisesRegex(ValueError, "heading"):
                    R["observations"](report.replace(heading,replacement), mode, sec)

    def test_independent_rejections(self):
        report, sec = sample("CP")
        for bad in (report.replace("NC2RAW 00000000","NC2RAW 00000001",1),
                    report.removesuffix("NC2RAW 00000000\n"),
                    report.replace("10229:      0",""),
                    report.replace("10061:      0","10061:      1"),
                    report.replace("START  :      1","START  :      0")):
            self.assertNotEqual(bad,report)
            with self.assertRaises(ValueError):
                R["observations"](bad,"CP",sec)

    def test_retained_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"revision.txt").write_text("wrong")
            with self.assertRaisesRegex(ValueError,"revision"):
                R["retained"](self.config,"Z\n",root)
            (root/"revision.txt").write_text(R["REV"])
            with self.assertRaisesRegex(ValueError,"revision"):
                R["retained"](self.config,"Z\n",root)
            self.assertFalse((root/"NC2SITES"/"job.txt").exists())

    def test_aggregate_report(self):
        from test_ncc2_fb80 import card
        receipt = "JOB RESULT: SUCCESS\nStatements flagged: 0\nHighest severity: 0\n"
        receipt += "".join(f"{s} TEST RC=0000\n" for s in self.plan["steps"])
        parts = {"DUMPS": ""}
        pins = {m:{} for m in R["MODES"]}
        for arm,(mode,k) in R["ARMS"].items():
            output, sec = sample(mode)
            image = bytes(sec.data[i] for i in range(sec.length))
            sd = "NC2VISIT".encode("cp037")+bytes.fromhex("0000000040")+sec.length.to_bytes(3,"big")
            binary = card("ESD",sd,1)+b"".join(card("TXT",image[i:i+56],1,i)
                                               for i in range(0,len(image),56))+card("END")
            pins[mode]["OBJ"+k] = R["A"]["R"]["digest"](binary)
            for i in range(0,len(binary),40):
                parts["DUMPS"] += f"CBR5 {arm} {1+i//40%2} {binary[i:i+40].hex().upper()}\n"
            addr = "000000" if mode=="OFF" else "002000"
            parts["APP"+arm] = ("CONTROL SECTION   ENTRY\n"
                f" NC2VISIT 000000 {sec.length:06X}\n BLIB 000400 000100\n BCPLMAIN 000500 000200\n"
                f" NC2READ 002000 000400\n ENTRY ADDRESS {addr}\n"+output)
        report = "EXECUTION CYCLES = 10, CODE = 0\n" + "".join(
            f"@@STEP {k}@@\n{v}" for k,v in parts.items())
        with tempfile.TemporaryDirectory() as tmp, patch("builtins.print"), \
                patch.dict(R["FROZEN"], {"sha256":pins}):
            folder = Path(tmp)
            R["judge"]("NC2RUN",self.plan,report,receipt,folder)
            self.assertEqual(len(list(folder.glob("*.json"))),12)
            objects = {arm: (folder/(mode+"-"+k+".obj")).read_bytes()
                       for arm, (mode, k) in R["ARMS"].items()}
            outcomes = {}
            objects["I"] = b"wrong"
            with self.assertRaisesRegex(ValueError, "CP IT: fresh NC2SITES object differs"):
                R["judge"]("NC2RUN", self.plan, report, receipt, folder,
                           objects=objects, outcomes=outcomes)
            self.assertEqual(outcomes, {"NC2VISIT-OFF": "PASS", "NC2VISIT-P": "PASS",
                                        "NC2VISIT-CP": "FAIL"})
            pins["P"]["OBJIT"] = "wrong"
            with self.assertRaisesRegex(ValueError,"P IT: JOB 624 object differs"):
                R["judge"]("NC2RUN",self.plan,report,receipt,folder)

    def test_original_generation_only(self):
        import json
        g = R["G"]
        current = R["N"]["read"](R["N"]["LIB"], 80)
        self.assertIn(current, self.deck)
        self.assertIn("IFOXLOAD=#X584F000C", current)
        self.assertIn("(P!1=MODULEWD1 | P!1=IFOXLOAD)", current)
        # Recreate the pre-repair cards independently of the replay reader.
        original = re.sub(r"(?m)^ +IFOXLOAD=.*\n", "", current).replace(
            "P!0=MODULEWD0 &\n                         (P!1=MODULEWD1 | P!1=IFOXLOAD) &",
            "P!0=MODULEWD0 & P!1=MODULEWD1 &")
        inline = R["E"]["A"]["inline"]
        digest = R["A"]["R"]["digest"]
        with tempfile.TemporaryDirectory() as tmp:
            for job, copies in (("NC2SITES",1), ("NC2LIB",9)):
                folder = Path(tmp)/job
                folder.mkdir()
                before = inline("SYSIN",original)*copies + "//\n"
                after = inline("SYSIN",current)*copies + "//\n"
                plan = dict(sha256=digest(after.encode()), steps=["ASAPT"])
                saved = dict(plan, sha256=digest(before.encode()))
                (folder/"plan.json").write_text(json.dumps(saved))
                review = folder/"review.jcl"
                review.write_text(before)
                g["verify_generation_plan"](folder,after,plan)
                self.assertEqual(review.read_text(),before)
                with self.assertRaises(ValueError):
                    g["verify_generation_plan"](folder,after,dict(plan,steps=[]))
                for changed in (before+"//EXTRA\n", before.replace("MODULEWD0","OTHER",1)):
                    review.write_text(changed)
                    with self.assertRaises(ValueError):
                        g["verify_generation_plan"](folder,after,plan)
