from pathlib import Path
import re
import runpy
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
S = runpy.run_path(str(HERE / "run-ncc3-static"))


class Static(unittest.TestCase):
    def test_link_inputs(self):
        n = dict(RUNTIME=("BCPLMEM", "BCPLBYTE", "BCPLRGS", "BCPLREG"),
                 dsn=lambda *_: "TEST.OBJ")
        for named in (False, True):
            deck = S["link"](n, {}, "LINKA", "LINKA", "CBR5APP", "OBJA",
                             named=named, bridge=not named)
            self.assertEqual(re.findall(r" INCLUDE OBJ\((\w+)\)", deck), list(n["RUNTIME"]))
            for obj in S["PRIVATE"]:
                self.assertEqual(deck.count(f"&&{obj},"), 1)
            self.assertEqual("&&BRIDGE," in deck, not named)
            self.assertEqual(" NAME " in deck, not named)
            self.assertEqual(deck.index("&&OBJA") > deck.index(" ENTRY "), named)

    def test_receipts(self):
        for name in S["JOBS"]:
            receipt = f"JOB 888 {name}\n"
            for step in S["STEPS"][name]:
                rc = 4 if step in ("LINKDECL", "LINKMISS") else 0
                receipt += f"{step} TEST RC={rc:04d}\n"
            def check(report, summary, msg="IEW0461"):
                S["validate"](888, name, report, summary, lambda r, sym: msg)
            check("A0\nB1", receipt)
            with self.assertRaises(ValueError):
                check("B1\nA0", receipt)
            with self.assertRaises(ValueError):
                check("A0\nB1", receipt.replace("0000", "0008", 1))
            if name == "NC3STAT":
                with self.assertRaises(ValueError):
                    check("A0\nB1", receipt, "IEW0132")
                with self.assertRaises(ValueError):
                    check("A0\nB1", receipt.replace("0004", "0000"))

    def test_shared_inspector_step_lists(self):
        static = runpy.run_path(str(HERE / "run-cbr5-static"))
        inspect = static["inspect"]

        def reached_capture(*args):
            raise StopIteration("object capture")

        with patch.dict(inspect.__globals__, capture=reached_capture):
            for steps, options in ((static["STEPS"], {}),
                                   (S["STEPS"]["NC3STAT"], {"expected_steps": S["STEPS"]["NC3STAT"]})):
                receipt = "JOB RESULT: SUCCESS\n" + "".join(
                    f"{step} TEST RC=000{4 if step in ('LINKDECL', 'LINKMISS') else 0}\n"
                    for step in steps)
                with self.assertRaisesRegex(StopIteration, "object capture"):
                    inspect(653, "", receipt, None, **options)
                with self.assertRaisesRegex(ValueError, "unexpected positive step RCs"):
                    inspect(653, "", receipt.replace("RC=0000", "RC=0008", 1), None, **options)
