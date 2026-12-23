from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parent
D = runpy.run_path(str(HERE / "run-ncc3-debugint"))


class Debugint(unittest.TestCase):
    def test_records(self):
        for full in (False, True):
            raw = D["records"](full)
            self.assertEqual(raw["BCPALT"], ["AB"])
            primary = raw["SYSPRINT"]
            values = [0, 1, 42, 2**31-1, -1, -42, -(2**31)]
            self.assertEqual(primary[0], "L" + "".join(f"({v})" for v in values) + "R")
            self.assertEqual(primary[1], "P-42Q")
            self.assertEqual(primary[-1], "Z")
            self.assertEqual(primary[2:-1], [ch*132 for ch in ("789" if full else "7")])

    def test_byte_verifier(self):
        for full in (False, True):
            outputs, check = D["IO"]["text_check"](D["records"](full))
            self.assertEqual(outputs.count("LRECL=132"), 2)
            self.assertEqual(check.count("CLC   BUF(132)"), 7 if full else 5)
            self.assertEqual(check.count("EODAD="), 2)
            self.assertIn("C'P-42Q'", check)
            self.assertTrue(all(len(line) <= 71 for line in check.splitlines()))

    def test_bad_compare(self):
        with self.assertRaises((ValueError, RuntimeError)):
            D["judge"]("NC3DEBUG", {"steps": ["VCHK"]}, "",
                       "JOB RESULT: SUCCESS\nVCHK TEST RC=0004\n", None)

    def test_private_status(self):
        probe = runpy.run_path(str(HERE / "run-ncc3-status"))
        prefix = "L"
        positions = []
        for v in (0, 1, 42, 2147483647, -1, -42, -2147483648):
            prefix += f"({v})"
            positions.append(len(prefix)-1)
        self.assertEqual(list(probe["POSITIONS"]), positions + [4, 132, 132, 132])
        core = (HERE.parents[1] / "core-runtime/asm/bcplio.asm").read_text("ascii")
        patched, _, check = probe["instrument"](core, D["records"](True))
        self.assertEqual(patched.count("ST    15,0(4)\n         MVC   4(4,4),IOSTATUS"), 1)
        self.assertEqual(check.count("X'0000000C0000000C00000084'"), 2)
        self.assertEqual(check.count("X'000000000000000000000084'"), 1)
        self.assertNotIn("132C'T'", check)
        self.assertTrue(all(len(line) <= 71 for line in check.splitlines()))
