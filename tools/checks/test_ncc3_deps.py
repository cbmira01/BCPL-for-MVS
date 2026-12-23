from pathlib import Path
import runpy
import unittest

D = runpy.run_path(str(Path(__file__).with_name("run-ncc3-deps")))
REPORT = """CBR5EDGE CSECT
 EXTRN CBR5RPT1
 EXTRN CBR5RPT2
 EXTRN CBR5RPT3
 EXTRN CBR5RPT1
 IFO196 CBR5RPT1 HAS BEEN PREVIOUSLY DEFINED
"""
RECEIPT = """JOB 123 NC3DEPS
DEPS ICINT20G RC=0000
DEPTEXT ICINT20G RC=0000
UNIQ ICINT20G RC=0000
ASUNIQ IFOX00 RC=0000
HEXASM IFOX00 RC=0000
HEXLINK IEWL RC=0000
HEXM DUMP RC=0000
ASDEPS IFOX00 RC=0008
JOB RESULT: SUCCESS
"""


class Dependencies(unittest.TestCase):
    def test_expected(self):
        D["validate"](123, REPORT, RECEIPT)

    def test_wrong_names_and_diagnostic(self):
        for old, new in (("CBR5EDGE", "CBR5EDGESUFFIX"), ("RPT2", "RPT3"),
                         ("RPT1", "RPT1SUFFIX"), ("IFO196", "IFO197"),
                         (" EXTRN CBR5RPT1\n", "")):
            with self.assertRaises(ValueError):
                D["validate"](123, REPORT.replace(old, new), RECEIPT)

    def test_bad_receipt(self):
        for old, new in (("123", "124"), ("0008", "0000"), ("SUCCESS", "FAILURE"),
                         ("ASUNIQ IFOX00 RC=0000", "ASUNIQ IFOX00 RC=0008"),
                         ("HEXM DUMP RC=0000", "")):
            with self.assertRaises(ValueError):
                D["validate"](123, REPORT, RECEIPT.replace(old, new))
