"""NCC.2 CODE checks. Synthetic FB80 inputs only."""
import unittest

from ncc2_compare import check_code


class Code(unittest.TestCase):
    def setUp(self):
        self.files = dict(OBJIT=b"T", OBJNT=b"T", OBJID=b"D", OBJND=b"D")
        for key, value in (("SRCIT", " DC X'80000000'"), ("SRCNT", " DC F'-2147483648'")):
            self.files[key] = (" " * (121 * 80) + value.ljust(18 * 80)).encode("cp037")

    def test_identity(self):
        self.assertIsNone(check_code("NC2WORDS", dict(self.files, SRCNT=self.files["SRCIT"])))

    def test_qualified(self):
        self.assertIn("record 122", check_code("NC2FLOAT", self.files))

    def test_rejections(self):
        a, b = self.files["SRCIT"], self.files["SRCNT"]
        with self.assertRaises(ValueError):
            check_code("NC2WORDS", self.files)
        cases = [dict(SRCIT=b, SRCNT=a), dict(SRCIT=b"", SRCNT=b""),
                 dict(SRCIT=a[:-1], SRCNT=b[:-1]), dict(SRCNT=b[:-80]),
                 dict(SRCIT=a[80:]+a[:80], SRCNT=b[80:]+b[:80]),
                 dict(SRCIT=a+a, SRCNT=b+b), dict(OBJNT=b"X"), dict(OBJND=b"X")]
        for i in (0, 121*80+16, 122*80-1, len(b)-1):
            cases.append(dict(SRCNT=b[:i]+b"!" + b[i+1:]))
        for i, changes in enumerate(cases):
            with self.subTest(case=i), self.assertRaises(ValueError):
                check_code("NC2FLOAT", dict(self.files, **changes))


class Storage(unittest.TestCase):
    def test_private_matrix(self):
        from pathlib import Path
        import runpy
        runner = runpy.run_path(str(Path(__file__).with_name("run-ncc2-store")))
        jobs = runner["tasks"](runner["N"]["CORE"]["load_config"](), "Z\n")
        self.assertEqual(list(jobs), ["NC2STORE"])
        deck, plan = jobs["NC2STORE"]
        self.assertEqual(len(plan["steps"]), 68)
        self.assertEqual(deck.count('SECTION "NC2STORE"'), 4)
        self.assertEqual(deck.count(" ENTRY NC2STORE\n"), 4)
        self.assertEqual(deck.count("//INTIN    DD DSN=&&INNEW,"), 14)
        self.assertNotIn("(RSTCOMP)", deck)
