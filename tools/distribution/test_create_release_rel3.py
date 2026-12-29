"""REL.3 0.2.0-layout tests for the release driver. Offline: no JES, Docker, tape or GitHub writes."""
from copy import deepcopy
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from unittest.mock import patch

import yaml
import release as r
import mvs_release as mvs

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
loader = SourceFileLoader('create_release_rel3_under_test', str(HERE/'create-release'))
cr = module_from_spec(spec_from_loader(loader.name, loader)); loader.exec_module(cr)
DRAFT = ROOT/'packaging/distribution/manifest/drafts/BCPL-0.2.0-rc1.draft.yaml'
PRE_FREEZE = Path(__file__).resolve().parent/'testdata/releases-before-rel3-freeze.yaml'


def registry(extra_integration=None):
    cands = [dict(candidate_id=f'BCPL-0.1.0-rc{n}', version=f'0.1.0-rc{n}', volser=f'BC{n:04d}', source_commit='a'*40,
                  manifest_sha256='b'*64, state='reserved') for n in range(1, 5)]
    tests = {'BCPL-0.1.0-tooltest1': {'volser': 'BC0005', 'state': 'used-private-test-pass'}}
    tests.update(extra_integration or {})
    return dict(schema_version=1, candidates=cands, lifecycle={}, integration_tests=tests)


def inputs(last=30):
    return {'mode': 'prepared', 'source_commit': 'a'*40,
            'sources': {str(n): f'HERC02.BCPL.R3PREP.BT{n:04d}' for n in range(4, last+1)},
            'allocations': {str(n): [5, 2, 5] for n in range(3, last+1)},
            'evidence': 'workarea/x', 'evidence_seal_sha256': 'c'*64}


def manifest(version='0.2.0-rc1'):
    return cr.build_manifest(registry(), inputs(), version, cr.template_manifest(DRAFT))


class Layout(unittest.TestCase):
    def test_layout_selection(self):
        self.assertEqual(cr.layout_of(yaml.safe_load(DRAFT.read_text())), 'rel3')
        base = yaml.safe_load((ROOT/'packaging/distribution/manifest/releases/BCPL-0.1.0-rc4.yaml').read_text())
        self.assertEqual(cr.layout_of(base), 'rc4')
        bad = deepcopy(base); bad['release']['native_compiler'] = 'maybe'
        with self.assertRaises(r.Refusal): cr.layout_of(bad)

    def test_template_scope(self):
        t = cr.template_manifest(DRAFT)
        self.assertEqual((len(t['datasets']), t['release']['version']), (30, '0.2.0-rc1'))
        with self.assertRaises(r.Refusal): cr.template_manifest(ROOT/'config/dspal.yaml')
        with self.assertRaises(r.Refusal): cr.template_manifest(cr.BASE)  # RC4 is not the 0.2.0 layout

    def test_inputs_cover_the_layout(self):
        cr.check_inputs(inputs(), check_evidence=False)
        for edit in ('missing', 'extra', 'reuse', 'alloc'):
            bad = inputs()
            if edit == 'missing': del bad['sources']['17']
            if edit == 'extra': bad['allocations']['31'] = [1, 1, 1]
            if edit == 'reuse': bad['mode'] = 'reuse-rc4'
            if edit == 'alloc': bad['allocations']['9'] = [0, 1, 1]
            with self.subTest(edit=edit), self.assertRaises(r.Refusal):
                cr.check_inputs(bad, check_evidence=False)


class Materials(unittest.TestCase):
    def setUp(self): self.m = manifest(); self.p = cr.materials(self.m)

    def test_identity_and_counts(self):
        self.assertEqual((self.m['release']['candidate_id'], self.m['volume']['volser']), ('BCPL-0.2.0-rc1', 'BC0006'))
        e = self.p['expect']
        self.assertEqual((e['files'], e['prepared_members'], e['pdses'], e['members']), (30, 203, 60, 451))
        self.assertEqual(e['profile_counts'], [(11, 94), (20, 139), (29, 218)])
        self.assertEqual(e['tailor'], {'MR10': 4, 'NATIVE': 10, 'COMBINED': 14})
        self.assertEqual(len(self.p['targets']), 63); self.assertEqual(len(set(self.p['targets'])), 63)
        self.assertEqual(self.p['writer'].count('LABEL=('), 30); self.assertEqual(self.p['writer'].count('SER=BC0006'), 30)

    def test_text_is_fb80_and_names_the_native_payload(self):
        for text in [self.p['boot'], *self.p['docs'].values(), *self.p['members'].values()]:
            self.assertTrue(all(line.isascii() and len(line) <= 80 for line in text.splitlines()))
        self.assertNotIn('COMPILER ABSENT', self.p['boot']); self.assertIn('NATIVE CAMBRIDGE COMPILER AND STANDARD LIBRARY INCLUDED', self.p['boot'])
        self.assertIn('Standard Library', self.p['docs']['RELEASE']); self.assertNotIn('Native compiler absent', self.p['docs']['RELEASE'])

    def test_install_jcl_tailors_in_place(self):
        for label, prof, steps in (('MR10', 'mr10-only', 4), ('NATIVE', 'native-only', 10), ('COMBINED', 'combined', 14)):
            body = self.p['profiles'][label][3]
            self.assertEqual(body.count('EXEC PGM=IKJEFT01'), steps)
            self.assertEqual(body.count('/@HLQ@/HERC02/ ALL'), steps); self.assertEqual(body.count('/@SITE@/'), steps)
            self.assertEqual(body.count(' TOP\n'), 2*steps)
            self.assertLess(body.index('//GO EXEC'), body.index('//T0001 EXEC PGM=IKJEFT01'))
            site = self.p['profiles'][label][0].split('.')[-1]
            self.assertIn(f'/@SITE@/{site}/ ALL', body)
            self.assertTrue(all(len(x) <= 71 for x in body.splitlines() if x.startswith('//') and not x.startswith('//*')))

    def test_rc4_install_unchanged(self):
        base = r.read_manifest(cr.BASE)
        sizes = {int(k): tuple(v) for k, v in cr.allocation_budget().items()}
        self.assertNotIn('IKJEFT01', r.render_install_jcl(base, sizes, 'combined', hlq='HERC02', site='R0006CB',
                                                          tape_unit='480', dasd_unit='SYSDA', dasd_vol='PUB001'))

    def test_scope_refusals(self):
        edits = {
            'bootstrap host': lambda m: m['datasets'][3].update(owner='ICINT20G'),
            'native absent': lambda m: m['release'].update(native_compiler='absent'),
            'no library': lambda m: m['release'].pop('standard_library'),
            'phase': lambda m: m.update(phase='design'),
            'unknown key': lambda m: m.update(extra='value'),
            'profile': lambda m: m['profiles'].pop('combined'),
            'collision': lambda m: m['producer_inputs']['sources'].update({'5': 'HERC02.BCPL.R0006ST.BT0003'}),
        }
        for name, edit in edits.items():
            m = deepcopy(self.m); edit(m)
            with self.subTest(name), self.assertRaises((r.Refusal, KeyError)): cr.materials(m)

    def test_tailored_read_deck(self):
        deck = cr.tailored_read_deck('HERC02.BCPL.R0006CB', r.tailor_members(self.p['manifest'], 'combined'))
        self.assertEqual(deck.count('EXEC PGM=IEBGENER'), 14); self.assertIn('HERC02.BCPL.R0006CB.CAMBRIDG.JCL(NCCAPP)', deck)
        self.assertEqual(deck.count('COND=EVEN'), 13)

    def test_installed_mr10_suites_read_back_tailored_and_still_bind(self):
        """BC0006 halted here live: an installed MR10KIT.JCL member is the tape copy tailored, not the Git text."""
        suites = {member: (ROOT/'mr10-kit-compiler/jcl'/name).read_text('ascii') for _, member, name, _, _ in cr.SUITES}
        for label in ('MR10', 'COMBINED'):
            prefix, _, rows, _ = self.p['profiles'][label]
            allowed = {row[1] for row in rows}
            for _, member, _, count, _ in cr.SUITES:
                with self.subTest(label=label, member=member):
                    installed = cr.expected_installed(suites[member], member, prefix, True)
                    self.assertNotIn('HERC02.BCPL.MR10KIT.', installed)
                    self.assertIn(prefix + '.MR10KIT.LOAD', installed)
                    body, steps = mvs.suite_deck(mvs.read_cards(installed, installed), prefix, count, allowed)
                    self.assertEqual(len(steps), count)
                    with self.assertRaises(r.Refusal):               # the untailored Git text is no longer what is installed
                        mvs.read_cards(installed, suites[member])
        # An RC4 member is installed unchanged.
        self.assertEqual(cr.expected_installed('X\n', 'M', 'HERC02.BCPL.R0003MR', False), 'X\n')

    def test_profile_result_counts_tailoring_steps(self):
        def rows(steps): return ''.join(f'IEF142I JOB1 {s} - STEP WAS EXECUTED - COND CODE 0000\n' for s in steps)
        summary = 'JOB RESULT: SUCCESS\nHIGHEST RC: 0000\n'
        report = rows(['GO.R0003', 'GO.R0004', 'T0001', 'T0002']).replace('JOB1', 'JOB')
        report = report.replace('IEF142I JOB ', 'IEF142I TESTJOB ')
        self.assertEqual(mvs.profile_result('TESTJOB', report, summary, (3, 4), tailor=2), 4)
        with self.assertRaises(r.Refusal): mvs.profile_result('TESTJOB', report, summary, (3, 4), tailor=1)
        with self.assertRaises(r.Refusal): mvs.profile_result('TESTJOB', report, summary, (3, 4))


class Integration(unittest.TestCase):
    def setUp(self):
        # The registry text as it stood before the REL.3 freeze (a pinned copy: the live registry now holds the
        # 0.2.0-tooltest1 reservation, and will hold later ones), so the append is checked against the real layout.
        self.text = PRE_FREEZE.read_text('utf-8')
        self.reg = yaml.safe_load(self.text)

    def test_identity_selection(self):
        for v, ok in (('0.2.0-tooltest1', True), ('0.2.0-rc1', True), ('0.2.0-tooltest0', False), ('0.2.0-test1', False)):
            with self.subTest(v=v):
                if ok: self.assertEqual(cr.next_identity(self.reg, v)[1], 'BC0006')
                else:
                    with self.assertRaises(r.Refusal): cr.next_identity(self.reg, v)

    def test_reservation_goes_to_integration_tests(self):
        m = cr.build_manifest(self.reg, inputs(), '0.2.0-tooltest1', cr.template_manifest(DRAFT)); data = yaml.safe_dump(m, sort_keys=False).encode()
        entry = cr.new_entry(m, data)
        out = cr.append_reservation(self.text, entry)
        reg = yaml.safe_load(out)
        self.assertEqual(len(reg['candidates']), len(self.reg['candidates']))
        self.assertEqual(reg['integration_tests']['BCPL-0.2.0-tooltest1']['volser'], 'BC0006')
        self.assertEqual(reg['integration_tests']['BCPL-0.2.0-tooltest1']['state'], 'reserved')
        self.assertEqual(cr.check_reservation(reg, m, data), 'BC0006')
        # The candidate that follows takes the next volume, so a burnt test never costs its identity.
        self.assertEqual(cr.next_identity(reg, '0.2.0-rc1'), ('BCPL-0.2.0-rc1', 'BC0007'))
        with self.assertRaises(r.Refusal): cr.check_reservation(reg, m, data + b' ')


class IntegrationRecord(unittest.TestCase):
    """The first live run is an integration test: its result is recorded under integration_tests, not lifecycle."""
    def setUp(self):
        template = cr.template_manifest(DRAFT)  # read before DIST is redirected into the fixture
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); root = Path(tmp.name)
        dist = root/'packaging/distribution'; manifests = dist/'manifest/releases'; manifests.mkdir(parents=True); (dist/'registry').mkdir()
        shutil.copyfile(ROOT/'LICENSE.md', root/'LICENSE.md')
        reg = dist/'registry/releases.yaml'; shutil.copyfile(PRE_FREEZE, reg)
        work = root/'workarea'; out = work/'create-release'; out.mkdir(parents=True); tapes = root/'mvs-state/tape'; tapes.mkdir(parents=True)
        patcher = patch.multiple(cr, ROOT=root, DIST=dist, MANIFESTS=manifests, REGISTRY=reg, WORK=work, OUT=out, TAPES=tapes)
        patcher.start(); self.addCleanup(patcher.stop)
        self.m = cr.build_manifest(cr.read_registry(), inputs(), '0.2.0-tooltest1', template)
        self.data = yaml.safe_dump(self.m, sort_keys=False).encode()
        (manifests/'BCPL-0.2.0-tooltest1.yaml').write_bytes(self.data)
        reg.write_text(cr.append_reservation(reg.read_text('utf-8'), cr.new_entry(self.m, self.data)))
        self.root = root

    def test_record_lands_in_integration_tests(self):
        folder = cr.OUT/'result-fixture'; folder.mkdir(); image = cr.TAPES/'bcpl-0.2.0-tooltest1-BC0006.aws'; image.write_bytes(b'fixture')
        exp = cr.materials(self.m)['expect']
        profiles = {k: dict(pdses=p, members=n, tailored=dict(members=exp['tailor'][k]),
                            functional=({s: {'cases': v} for s, v in zip(('language', 'bcpl', 'regression'), (11, 17, 12))} if k != 'NATIVE' else {}))
                    for k, (p, n) in zip(('MR10', 'NATIVE', 'COMBINED'), exp['profile_counts'])}
        result = dict(candidate='BCPL-0.2.0-tooltest1', volser='BC0006', source_commit='a'*40, producer_commit='c'*40, aws_sha256=cr.digest(image),
                      profiles=profiles, status='PRIVATE_CANDIDATE_VERIFIED_QUALIFIED', publication_authorized=False, native_compiler='included')
        archive, sha = cr.package(folder, cr.MANIFESTS/'BCPL-0.2.0-tooltest1.yaml', self.data, image, result, {n: b'x' for n in cr.NOTICE_FILES})
        result.update(archive=archive.name, archive_sha256=sha)
        (folder/'result.json').write_text(json.dumps(result)); rel = 'workarea/create-release/result-fixture'
        (folder/'proposed-lifecycle.json').write_text(json.dumps(dict(
            candidate_id=result['candidate'], technical_state='verified-qualified-pending-owner-review', volser='BC0006',
            aws_sha256=result['aws_sha256'], archive_sha256=sha, private_evidence=rel, publication_authorized=False)))
        mvs.seal(folder)
        (cr.OUT/'BC0006-no-retry.json').write_text(json.dumps(dict(candidate=result['candidate'], evidence=rel, head='c'*40)))
        with patch.object(cr, 'clean_main', return_value='c'*40), patch.object(cr, 'confirm', return_value=True), \
             contextlib.redirect_stdout(io.StringIO()):
            cr.record(folder)
        reg = cr.read_registry()
        row = reg['integration_tests']['BCPL-0.2.0-tooltest1']
        self.assertEqual((row['state'], row['volser'], row['aws_sha256']), ('private-test-verified-pending-owner-review', 'BC0006', result['aws_sha256']))
        self.assertEqual(row['publication_authorized'], False); self.assertNotIn('BCPL-0.2.0-tooltest1', reg.get('lifecycle', {}))
        with zipfile_open(archive) as z: self.assertIn(b'EDIT steps', z.read('README.md'))
        self.assertEqual(cr.next_identity(reg, '0.2.0-rc1')[1], 'BC0007')


from zipfile import ZipFile as zipfile_open


if __name__ == '__main__':
    unittest.main()
