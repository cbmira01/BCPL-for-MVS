"""Offline Step 3 runner regression tests; no live reconstruction is reachable."""
from __future__ import annotations

import contextlib
import importlib.machinery
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from types import SimpleNamespace
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
RECON = TOOLS / 'reconstruction'
sys.path.insert(0, str(RECON))
import contract
import verify

loader = importlib.machinery.SourceFileLoader('reconstruction_runner_existing_suite', str(RECON / 'run'))
run = types.ModuleType(loader.name)
run.__file__ = str(RECON / 'run')
loader.exec_module(run)


class RunnerTests(unittest.TestCase):
    def test_canonical_operations_cover_builds_and_guide(self):
        self.assertEqual(contract.OPERATIONS[0].check, 'cleanup')
        self.assertEqual(contract.OPERATIONS[-1].check, 'extensions-members')
        self.assertEqual(set(verify.EXPECTED_STEPS), {
            'IC19BLD', 'CAMBBLD', 'BLDBMAIN', 'BLIBBLD',
            'BLDCORCO', 'BLDCORLB', 'BCPLDEMO', 'BCPLTIME', 'BCPLQSAM'})
        guides = [int(x.guide) for x in contract.OPERATIONS]
        self.assertEqual(guides, sorted(guides))
        self.assertNotIn(4, guides)  # Guide 4 is intentionally outside reconstruction

    def test_every_repository_path_in_the_contract_exists(self):
        # A dry-run plan never opens these; a live run found a relocated fixture at step 20.
        root = Path(__file__).resolve().parents[2]
        missing = []
        for op in contract.OPERATIONS:
            for arg in op.command[1:]:
                if arg.startswith(('workarea/', '-')) or '/' not in arg:
                    continue
                if not (root / arg).exists():
                    missing.append(arg)
        self.assertEqual(missing, [])
        self.assertTrue(all((root / op.command[0]).exists() for op in contract.OPERATIONS
                            if '/' in op.command[0]))

    def test_no_regressions_or_release_side_effects(self):
        names = ' '.join(' '.join(op.command) for op in contract.OPERATIONS)
        self.assertNotIn('run-project-regressions', names)
        self.assertNotIn('run-suite', names)
        self.assertNotIn('git tag', names)
        self.assertNotIn('release', names)
        self.assertNotIn('resume', names)

    def test_all_destructive_operations_are_declared(self):
        writes = [op for op in contract.OPERATIONS if op.writes]
        self.assertGreater(len(writes), 10)
        self.assertEqual([x.check for x in writes[:3]], ['cleanup', 'purge', 'init'])

    def test_first_population_exact_rc2_exception(self):
        self.assertEqual([x.check for x in contract.OPERATIONS].count('first-populate'), 1)
        self.assertEqual([x.check for x in contract.OPERATIONS].count('generated-populate'), 1)

    def test_jes_guard_requires_two_distinct_clear_observations(self):
        observations = [SimpleNamespace(state='CLEAR'), SimpleNamespace(state='CLEAR')]
        run.require_jes_clear(lambda: (True, observations))

    def test_jes_guard_boolean_false_is_not_clear(self):
        for result in (None, False, True, 0, 2, (False, []),
                       (True, []), (True, [SimpleNamespace(state='CLEAR')]),
                       (True, [SimpleNamespace(state='CLEAR'), SimpleNamespace(state='ACTIVE')])):
            with self.subTest(result=result):
                with self.assertRaises(run.ReconstructionError):
                    run.require_jes_clear(lambda r=result: r)

    def test_jes_guard_exception_is_blocked(self):
        def fail():
            raise RuntimeError('console unavailable')
        with self.assertRaisesRegex(run.ReconstructionError, 'JES idle safeguard failed'):
            run.require_jes_clear(fail)

    def test_failed_subprocess_is_not_success(self):
        for rc in (True, None, '0', -1, 1, 4, 12):
            with self.subTest(rc=rc):
                with self.assertRaises(run.ReconstructionError):
                    run._rc0(rc, 'test operation')

    def test_payload_identity_rejects_missing_number(self):
        self.assertIsNone(run._payload_number_from_output('Launcher: JOB 8\n'))
        self.assertIsNone(run._payload_number_from_output('Payload: JOB 8\nPayload: JOB 9\n'))
        self.assertEqual(run._payload_number_from_output('Payload: JOB 9\n'), 9)

    def test_icint19_smoke_accepts_observed_run_result(self):
        result = (' INTCODE SYSTEM ENTERED\n'
                  ' TEST: Scalar assignments and vector load/store\n'
                  ' RP: SCALAR 17 42\n'
                  ' RP: VECTOR 5 10 15 20\n'
                  ' EXECUTION CYCLES = 3290, CODE = 0\n')
        runner = object.__new__(run.Runner)
        op = SimpleNamespace(check='code-zero', name='Smoke-test installed ICINT19')
        self.assertEqual(runner.validate(11, op, 0, result, config={}), (None, None))
        for invalid in (result.replace('CODE = 0', 'CODE = 4'),
                        result.replace('RP: VECTOR 5 10 15 20', 'RP: VECTOR 5 10 15 21'),
                        result + 'EXECUTION CYCLES = 1, CODE = 0\n'):
            with self.subTest(invalid=invalid):
                with self.assertRaises(run.ReconstructionError):
                    runner.validate(11, op, 0, invalid, config={})

    def test_asm_smoke_accepts_the_real_compile_mvs_receipt(self):
        # compile-mvs prints only the job number and the saved-CODE line on success.
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            asm = root / 'workarea/m3-clean-smoke.s370.asm'
            asm.parent.mkdir(parents=True)
            asm.write_text('CSECT\nEXTRN BCPLMAIN\nEND\n')
            runner = object.__new__(run.Runner)
            runner.root = root
            op = SimpleNamespace(check='asm-smoke', name='Smoke-test assembler output')
            good = 'JOB 4963\nsaved Cambridge CODE: workarea/m3-clean-smoke.s370.asm\n'
            self.assertEqual(runner.validate(20, op, 0, good, config={}), (None, None))
            for bad in ('', 'JOB 4963\n', 'saved Cambridge CODE: workarea/m3-clean-smoke.s370.asm\n',
                        good + good):
                with self.subTest(bad=bad):
                    with self.assertRaises(run.ReconstructionError):
                        runner.validate(20, op, 0, bad, config={})

    def test_child_output_with_invalid_utf8_does_not_crash_the_controller(self):
        rc, output = run.execute_project_command(
            Path(__file__).resolve().parents[2],
            [sys.executable, '-c',
             'import sys; sys.stdout.buffer.write(b"Launcher: JOB 7\\nbad \\xe0\\xff byte\\nPayload: JOB 8\\n")'])
        self.assertEqual(rc, 0)
        self.assertEqual(run._payload_number_from_output(output), 8)
        self.assertIn('bad ', output)

    def test_exact_payload_step_mapping(self):
        self.assertEqual(verify.EXPECTED_STEPS['IC19BLD'], ('ASM', 'LKED', 'SAVEOBJ'))
        self.assertEqual(len(verify.EXPECTED_STEPS['CAMBBLD']), 23)
        self.assertEqual(len(verify.EXPECTED_STEPS['BLDBMAIN']), 14)
        self.assertEqual(len(verify.EXPECTED_STEPS['BLIBBLD']), 7)

    def test_required_object_inventory(self):
        verify.required_inventory('BOOT_OBJ', verify.RUNTIME_MEMBERS)
        with self.assertRaises(verify.VerificationError):
            verify.required_inventory('BOOT_OBJ', verify.RUNTIME_MEMBERS - {'BCPLIO'})

    def test_exact_extension_inventory(self):
        verify.required_inventory('EXT_OBJ', verify.EXTENSION_MEMBERS)
        with self.assertRaises(verify.VerificationError):
            verify.required_inventory('EXT_OBJ', frozenset({'BCPLDEMO'}))

    def test_list_cli_is_read_only(self):
        # Printed commands may contain --run; none may be executed.
        with (patch.object(sys, 'argv', ['run', '--list']),
              patch.object(run, 'execute_project_command') as execute,
              patch.object(run, 'authorized_run') as authorize,
              patch.object(run, 'check_live_guard') as guard,
              patch('live_entry.run_live') as live,
              patch.object(run.subprocess, 'run') as subprocess_run,
              contextlib.redirect_stdout(io.StringIO()) as output):
            self.assertEqual(run.main(), 0)
        for mocked in (execute, authorize, guard, live, subprocess_run):
            mocked.assert_not_called()
        expected = [f'Guide {op.guide}: {op.name}: {" ".join(op.command)}'
                    for op in contract.OPERATIONS]
        expected.append('No regressions, native Cambridge compiler, tags, releases, or resume.')
        self.assertEqual(output.getvalue().splitlines(), expected)
        self.assertIn('verify-installed-production.py --run', output.getvalue())

    def test_live_run_cli_rejects_noninteractive_without_mutation(self):
        cp = subprocess.run([sys.executable, str(RECON / 'run'), '--run'],
                            stdin=subprocess.DEVNULL, timeout=30,
                            capture_output=True, text=True, check=False)
        self.assertEqual(cp.returncode, 2)
        self.assertIn('BLOCKED: reconstruction requires interactive', cp.stdout)

    def test_clean_workarea_standalone_requires_terminal(self):
        # Never point a cleanup regression at the operator's real workarea.
        # Exercise the actual noninteractive guard in a valid disposable Git tree.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / 'tools/reconstruction').mkdir(parents=True)
            shutil.copyfile(TOOLS / 'clean-workarea', root / 'tools/clean-workarea')
            shutil.copyfile(RECON / 'contract.py', root / 'tools/reconstruction/contract.py')
            (root / 'workarea').mkdir()
            (root / 'workarea/.gitignore').write_text('*\n')
            sentinel = root / 'workarea/keep'
            sentinel.write_bytes(b'preserve')
            for cmd in (['git', 'init', '-q', '-b', 'main'],
                        ['git', 'add', '-f', 'workarea/.gitignore']):
                subprocess.run(cmd, cwd=root, stdin=subprocess.DEVNULL,
                               capture_output=True, timeout=30, check=True)
            cp = subprocess.run([sys.executable, str(root / 'tools/clean-workarea')],
                                cwd=root, stdin=subprocess.DEVNULL, timeout=30,
                                capture_output=True, text=True, check=False)
            self.assertEqual(cp.returncode, 2, cp.stdout + cp.stderr)
            self.assertIn('interactive terminal required', cp.stderr)
            self.assertEqual(sentinel.read_bytes(), b'preserve')


if __name__ == '__main__':
    unittest.main()
