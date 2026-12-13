import importlib.util
from pathlib import Path
import sys
import unittest

PATH = Path(__file__).resolve().parents[1] / 'reconstruction/verify.py'
spec = importlib.util.spec_from_file_location('verify_fixture', PATH)
v = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = v
spec.loader.exec_module(v)


def fixture(name: str, *, omit=None, wrong_rc=None, wrong_program=None,
            interpreter_count=None, asm_severity=True, positive=True):
    lines = [f'JOB 888  {name}', '', 'STEP       PROGRAM      RESULT']
    for step in v.EXPECTED_STEPS[name]:
        if omit == step:
            continue
        program = v.EXPECTED_PROGRAMS[name].get(step, 'DYNAMIC')
        if step == wrong_program:
            program = 'BADPROG'
        lines.append(f'{step:<10} {program:<12} RC={4 if step == wrong_rc else 0:04d}')
    lines.extend(['', 'JOB RESULT: SUCCESS', 'HIGHEST RC: 0000'])
    if asm_severity:
        lines.extend(['', 'Assembler:', '  Highest severity:   0'])
    count = v.CODE_COUNTS.get(name, 0) if interpreter_count is None else interpreter_count
    completion = (' EXECUTION CYCLES = 9515157, CODE = 0\n' if name == 'BLIBBLD'
                  else 'INTERPRETER CODE=0\n')
    report = (completion * count) + ('HIGHEST SEVERITY WAS 0\n' * v.ASSEMBLER_COUNTS.get(name, 0)) + '\nIEBCOMPR READBACK COMPLETE\n'
    return '\n'.join(lines) + '\n', report


class PayloadTests(unittest.TestCase):
    def test_all_seven_payloads_accept_complete_synthetic_jobs(self):
        for name in v.EXPECTED_STEPS:
            with self.subTest(job=name):
                summary, report = fixture(name)
                checked = v.verify_payload(name, 888, 777, summary, report)
                self.assertEqual(checked.job, name)
                self.assertEqual(len(checked.step_codes), len(v.EXPECTED_STEPS[name]))

    def test_icint19_cycle_count_completions_are_exact_records(self):
        actual = ('  EXECUTION CYCLES = 137316, CODE = 0\n'
                  '  EXECUTION CYCLES = 70818, CODE = 0\n'
                  '  EXECUTION CYCLES = 3290, CODE = 0\n')
        self.assertEqual(len(v.CODE_RECORD.findall(actual)), 3)
        for invalid in ('//* CODE=0', 'SOURCE: CODE=0',
                        'EXECUTION CYCLES = 3290, CODE = 4',
                        'EXECUTION CYCLES = 3290, CODE = 0 TRAILING'):
            with self.subTest(invalid=invalid):
                self.assertEqual(v.CODE_RECORD.findall(invalid), [])

    def test_cambridge_payload_accepts_cycle_count_code_records(self):
        summary, _ = fixture('CAMBBLD')
        report = ('EXECUTION CYCLES = 3290, CODE = 0\n' * 20)
        result = v.verify_payload('CAMBBLD', 888, 777, summary, report)
        self.assertEqual(result.interpreter_codes, 20)
        with self.assertRaisesRegex(v.VerificationError, '20'):
            v.verify_payload('CAMBBLD', 888, 777, summary, report.replace(
                'EXECUTION CYCLES = 3290, CODE = 0\n', '', 1))

    def test_blib_compiler_completion_is_fail_closed(self):
        summary, report = fixture('BLIBBLD')
        self.assertEqual(v.verify_payload('BLIBBLD', 888, 777, summary, report).interpreter_codes, 1)
        for bad in (report.replace('CODE = 0', 'CODE = 8'),
                    report.replace('CODE = 0', 'CODE = 00'),
                    report.replace('CODE = 0', 'CODE = 0 EXTRA'),
                    report + ' EXECUTION CYCLES = 1, CODE = 8\n',
                    report + ' EXECUTION CYCLES = 1, CODE = 0\n',
                    report.replace(' EXECUTION CYCLES = 9515157, CODE = 0\n', '')):
            with self.subTest(bad=bad), self.assertRaises(v.VerificationError):
                v.verify_payload('BLIBBLD', 888, 777, summary, bad)

    def test_missing_step_is_rejected_even_with_success_and_highest_zero(self):
        for name in v.EXPECTED_STEPS:
            with self.subTest(job=name):
                summary, report = fixture(name, omit=v.EXPECTED_STEPS[name][-1])
                with self.assertRaisesRegex(v.VerificationError, 'steps'):
                    v.verify_payload(name, 888, 777, summary, report)

    def test_wrong_step_program_rejected(self):
        summary, report = fixture('BCPLQSAM', wrong_program='VERIFY')
        with self.assertRaisesRegex(v.VerificationError, 'IEBCOMPR'):
            v.verify_payload('BCPLQSAM', 888, 777, summary, report)

    def test_nonzero_step_rejected(self):
        summary, report = fixture('BLDBMAIN', wrong_rc='PUTMEM')
        with self.assertRaisesRegex(v.VerificationError, 'nonzero'):
            v.verify_payload('BLDBMAIN', 888, 777, summary, report)

    def test_missing_final_code_zero_rejected(self):
        summary, report = fixture('CAMBBLD', interpreter_count=19)
        with self.assertRaisesRegex(v.VerificationError, '20'):
            v.verify_payload('CAMBBLD', 888, 777, summary, report)

    def test_expected_steps_match_every_exec_step_in_job_decks(self):
        import re, pathlib
        root = pathlib.Path(__file__).resolve().parents[2]
        deck = root.joinpath('bootstrap-toolchain/jcl/cambbld.jcl').read_text('ascii')
        execs = re.findall(r'(?m)^//(\w+)\s+EXEC\s+PGM=(\w+)', deck)
        self.assertEqual(tuple(n for n, _ in execs), v.EXPECTED_STEPS['CAMBBLD'])
        self.assertEqual(dict(execs), v.EXPECTED_PROGRAMS['CAMBBLD'])

    def test_code_count_matches_cambbld_compile_steps(self):
        import re, pathlib
        deck = pathlib.Path(__file__).resolve().parents[2].joinpath('bootstrap-toolchain/jcl/cambbld.jcl').read_text('ascii')
        steps = re.findall(r'(?m)^//C\d{2}(?:CMP|CG)\s+EXEC PGM=ICINT19', deck)
        self.assertEqual(len(steps), v.CODE_COUNTS['CAMBBLD'])

    def test_jcl_comment_not_counted_as_interpreter_code(self):
        summary, report = fixture('CAMBBLD', interpreter_count=19)
        report += '//* BAD STEP CODE=0\n'
        with self.assertRaisesRegex(v.VerificationError, '20'):
            v.verify_payload('CAMBBLD', 888, 777, summary, report)

    def test_missing_ifox_severity_is_rejected(self):
        summary, report = fixture('BLDBMAIN', asm_severity=False)
        with self.assertRaisesRegex(v.VerificationError, 'severity'):
            v.verify_payload('BLDBMAIN', 888, 777, summary, report)

    def test_payload_job_identity_must_match(self):
        summary, report = fixture('IC19BLD')
        with self.assertRaisesRegex(v.VerificationError, 'identity'):
            v.verify_payload('IC19BLD', 889, 777, summary, report)

    def test_compare_failure_overrides_rc0(self):
        summary, report = fixture('BCPLTIME')
        with self.assertRaisesRegex(v.VerificationError, 'IEBCOMPR'):
            v.verify_payload('BCPLTIME', 888, 777, summary, report + 'DATA SETS ARE NOT EQUAL\n')

    def test_coroutine_installers_require_binary_readback(self):
        for name in ('BLDCORCO', 'BLDCORLB'):
            with self.subTest(name=name):
                summary, report = fixture(name)
                verified = v.verify_payload(name, 888, 777, summary, report)
                self.assertEqual(len(verified.step_codes), 4)
                bad_summary = summary.replace('IEBCOMPR', 'BADPROG')
                with self.assertRaisesRegex(v.VerificationError, 'IEBCOMPR'):
                    v.verify_payload(name, 888, 777, bad_summary, report)
                with self.assertRaisesRegex(v.VerificationError, 'IEBCOMPR'):
                    v.verify_payload(name, 888, 777, summary,
                                     report + 'DATA SETS ARE NOT EQUAL\n')
                with self.assertRaisesRegex(v.VerificationError, 'severity'):
                    v.verify_payload(name, 888, 777, summary,
                                     report.replace('HIGHEST SEVERITY WAS 0', ''))

    def test_parse_submission_exact_identity(self):
        text = 'Submitted HERC02.BCPL.BOOT.JCL(BLIBBLD)\nLauncher: JOB 777\nPayload:  JOB 888\n'
        self.assertEqual(v.parse_submission(text, member='BLIBBLD'), (777, 888))
        with self.assertRaises(v.VerificationError):
            v.parse_submission(text.replace('BLIBBLD', 'CAMBBLD'), member='BLIBBLD')

    def test_extra_member_rejected(self):
        with self.assertRaisesRegex(v.VerificationError, 'inventory'):
            v.required_inventory('BOOT_OBJ', v.RUNTIME_MEMBERS | {'STALE'})

    def test_complete_cambcomp_inventory(self):
        v.required_inventory('BOOT_INTCODE_COMPLETE',
            frozenset((*v.CAMB_UNITS, 'TRNILRG')))

    def test_duplicate_inventory_rejected(self):
        with self.assertRaisesRegex(v.VerificationError, 'duplicate'):
            v.inventory_members('HERC02.BCPL.BOOT.OBJ:\n    BLIB\n    BLIB\n', 'HERC02.BCPL.BOOT.OBJ')


if __name__ == '__main__':
    unittest.main()


class BlibFixerContract(unittest.TestCase):
    """blibbld.jcl FIXASM must count exactly one minimum-integer card in either form."""

    def setUp(self):
        import pathlib
        root = pathlib.Path(__file__).resolve().parents[2]
        self.deck = root.joinpath('bootstrap-toolchain/jcl/blibbld.jcl').read_text('ascii')

    def test_correct_card_form_is_counted_not_rewritten(self):
        d = self.deck
        self.assertIn("GOOD1    DC    CL80' DC X''80000000'''", d)
        self.assertIn("GOOD9    DC    CL80'         DC X''80000000'''", d)
        self.assertEqual(d.count('BE    KEEPMIN'), 2)
        keep = d[d.index('KEEPMIN  L     2,MINCNT'):d.index('WRREC    PUT')]
        self.assertIn('ST    2,MINCNT', keep)
        self.assertNotIn('MVC', keep)       # the correct card is written unchanged

    def test_garbled_card_is_still_repaired_and_total_must_be_one(self):
        d = self.deck
        self.assertIn('MVC   CARD(80),NEWMIN', d)
        tail = d[d.index('EOF      CLOSE (INDCB)'):d.index('BADEND   L')]
        self.assertIn("C     2,=F'1'", tail)
        self.assertEqual(tail.count("C     2,=F'1'"), 2)   # one CSECT, one minimum-integer card
