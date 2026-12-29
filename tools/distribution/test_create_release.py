"""Offline release-driver tests. No GitHub writes, JES, Docker or tape I/O."""
from copy import deepcopy
from contextlib import ExitStack, redirect_stdout, redirect_stderr
import io
import runpy
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import yaml
import release as r
import tape_jcl
import mvs_release as mvs

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
loader = SourceFileLoader('create_release_under_test', str(HERE/'create-release'))
cr = module_from_spec(spec_from_loader(loader.name,loader)); loader.exec_module(cr)


def registry():
    entries=[dict(candidate_id=f'BCPL-0.1.0-rc{n}',version=f'0.1.0-rc{n}',volser=f'BC{n:04d}',
                  source_commit='a'*40,manifest_sha256='b'*64,state='reserved') for n in range(1,5)]
    return dict(schema_version=1,candidates=entries,lifecycle={'BCPL-0.1.0-rc4':{'technical_state':'accepted-qualified'}},
                integration_tests={'BCPL-0.1.0-tooltest1':{'volser':'BC0005','state':'used-private-test-pass'}})


def registry_text():
    reg=registry(); tests=reg.pop('integration_tests'); lifecycle=reg.pop('lifecycle')
    # YAML's indentless list format is not the canonical file's format.
    lines=['schema_version: 1','candidates:']
    for entry in reg['candidates']:
        lines.append('  - '+ '\n    '.join(f'{k}: {v}' for k,v in entry.items()))
    return ('\n'.join(lines)+'\n\n# Lifecycle annotations preserve the original reservation contract above.\n'+
            yaml.safe_dump({'lifecycle':lifecycle},sort_keys=False)+
            '\n# Private, non-publication tool verification volumes. Preserve permanently;\n'+
            yaml.safe_dump({'integration_tests':tests},sort_keys=False))


class ReleaseDriverTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); dist=self.root/'packaging/distribution'; manifests=dist/'manifest/releases'
        manifests.mkdir(parents=True); (dist/'registry').mkdir(); (dist/'create-tape').mkdir()
        base=manifests/'BCPL-0.1.0-rc4.yaml'; shutil.copyfile(ROOT/'packaging/distribution/manifest/releases'/base.name,base)
        budget=dist/'create-tape/ta2-stage-space-proposal-20261119.json'
        shutil.copyfile(ROOT/'packaging/distribution/create-tape'/budget.name,budget)
        shutil.copyfile(ROOT/'LICENSE.md',self.root/'LICENSE.md')
        reg=dist/'registry/releases.yaml'; reg.write_text(registry_text())
        work=self.root/'workarea'; work.mkdir(); out=work/'create-release'; out.mkdir(); tapes=self.root/'mvs-state/tape'; tapes.mkdir(parents=True)
        self.paths=patch.multiple(cr,ROOT=self.root,DIST=dist,MANIFESTS=manifests,BASE=base,REGISTRY=reg,WORK=work,OUT=out,TAPES=tapes)
        self.paths.start(); self.addCleanup(self.paths.stop)
        self.evidence=work/'prepared'; self.evidence.mkdir()
        self.input={'mode':'prepared','source_commit':'a'*40,'sources':{str(n):f'HERC02.BCPL.PREP.BT{n:04d}' for n in range(4,22)},
                    'allocations':cr.allocation_budget(),'evidence':'workarea/prepared'}
        (self.evidence/'prepared-inputs.json').write_text(json.dumps({k:v for k,v in self.input.items() if k!='evidence'}))
        (self.evidence/'report.txt').write_text('synthetic source preparation receipt\n'); mvs.seal(self.evidence)
        self.input['evidence_seal_sha256']=cr.digest(self.evidence/'SHA256SUMS')
        self.manifest=cr.build_manifest(registry(),self.input,"0.1.0-rc5")

    def test_next_identity(self):
        self.assertEqual(cr.next_identity(registry(),'0.1.0-rc5'),('BCPL-0.1.0-rc5','BC0006'))
        with self.assertRaisesRegex(r.Refusal,'no version given'): cr.next_identity(registry())
        self.assertEqual(cr.next_identity(registry(),'0.2.0-rc1'),('BCPL-0.2.0-rc1','BC0006'))
        reg=registry(); reg['integration_tests']['failed']={'volser':'BC0088'}
        self.assertEqual(cr.next_identity(reg,'0.1.0-rc5')[1],'BC0089')
        reg['integration_tests']['failed']['volser']='BC9999'
        with self.assertRaises(r.Refusal): cr.next_identity(reg,'0.1.0-rc5')

    def test_protected_images(self):
        reg=registry(); reg['lifecycle']['BCPL-0.1.0-rc4'].update(volser='BC0004',aws_sha256=cr.ORIGINALS['bcpl-0.1.0-rc4-BC0004.aws'])
        self.assertEqual(cr.protected_images(reg),cr.ORIGINALS)
        reg['lifecycle']['BCPL-0.1.0-rc4']['aws_sha256']='f'*64
        with self.assertRaises(r.Refusal): cr.protected_images(reg)

    def test_registry_conflicts(self):
        reg=registry(); reg['integration_tests']['BCPL-0.1.0-tooltest1']['volser']='BC0004'
        with self.assertRaises(r.Refusal): cr.next_identity(reg,'0.1.0-rc5')
        with self.assertRaises(r.Refusal): cr.next_identity(registry(),'0.1.0-rc4')
        with self.assertRaises(r.Refusal): cr.next_identity(registry(),'0.1.0')

    def test_reservation_immutable(self):
        data=yaml.safe_dump(self.manifest,sort_keys=False).encode(); entry=cr.new_entry(self.manifest,data)
        old=registry_text(); new=cr.append_reservation(old,entry)
        expected=registry(); expected['candidates'].append(entry)
        self.assertEqual(yaml.safe_load(new),expected)
        self.assertEqual(cr.check_reservation(expected,self.manifest,data),'BC0006')
        with self.assertRaises(r.Refusal): cr.check_reservation(expected,self.manifest,data+b'\n')
        expected['lifecycle'][entry['candidate_id']]={'technical_state':'failed'}
        with self.assertRaises(r.Refusal): cr.check_reservation(expected,self.manifest,data)

    def test_input_seal_and_binding(self):
        with patch.object(cr,'git',return_value='same'):
            cr.check_inputs(self.input)
            wrong=deepcopy(self.input); wrong['sources']['4']='HERC02.BCPL.OTHER.BT0004'
            with self.assertRaises(r.Refusal): cr.check_inputs(wrong)
            (self.evidence/'report.txt').write_text('changed')
            with self.assertRaises(r.Refusal): cr.check_inputs(self.input)

    def test_input_scope(self):
        for key,value in [('mode','unknown'),('source_commit','main'),('sources',{}),('allocations',{}),('secret','do not embed')]:
            bad=deepcopy(self.input); bad[key]=value
            with self.subTest(key=key),self.assertRaises((r.Refusal,KeyError)): cr.check_inputs(bad,check_evidence=False)

    def test_materials(self):
        p=cr.materials(self.manifest)
        self.assertEqual(len(p['targets']),45); self.assertEqual(len(set(p['targets'])),45)
        self.assertEqual(p['stage'],'HERC02.BCPL.R0006ST.')
        self.assertEqual(p['writer'].count(' SELECT MEMBER='),150)
        self.assertEqual(p['writer'].count('LABEL=('),21)
        self.assertEqual(p['writer'].count('SER=BC0006'),21)
        self.assertEqual(set(p['docs']),set(cr.DOC_MEMBERS))
        self.assertIn('LABEL=(2,SL)',p['boot']); self.assertIn('SER=BC0006',p['members']['RESTORE'])
        self.assertIn('Permission is hereby granted',p['docs']['LICENSE'])
        for text in [p['boot'],*p['docs'].values(),*p['members'].values()]:
            self.assertTrue(all(line.isascii() and len(line)<=80 for line in text.splitlines()))
            self.assertNotIn('BC0004',text)
        for name,_,rows,body in p['profiles'].values():
            self.assertTrue(name.startswith('HERC02.BCPL.R0006'))
            self.assertIn('SER=BC0006',body)
        docs=cr.docs_deck(p); stage=mvs.stage_deck(p['boot'],p['members'],stage=p['stage'],dasd=cr.DASD)
        for deck,alloc,steps in [(docs,1,7),(stage,2,9)]:
            outer='\n'.join(mvs.jcl_control_cards(deck.splitlines()))
            self.assertEqual(outer.count('DISP=(NEW,CATLG,DELETE)'),alloc)
            self.assertEqual(outer.count('EXEC PGM=IEBGENER'),steps)
        self.assertEqual(docs.count('DSN=HERC02.BCPL.R0006ST.BT0003('),7)

    def test_manifest_scope(self):
        for edit in ('native','source','selection','extra','collision'):
            m=deepcopy(self.manifest)
            if edit=='native': m['release']['native_compiler']='included'
            if edit=='source': m['release']['source_commit']='b'*40
            if edit=='selection': m['datasets'][3]['members'].pop()
            if edit=='extra': m['unexpected']='value'
            if edit=='collision': m['producer_inputs']['sources']['4']='HERC02.BCPL.R0006ST.BT0003'
            with self.subTest(edit=edit),self.assertRaises(r.Refusal): cr.materials(m)

    def test_prepare_and_reserve(self):
        inputs=self.root/'inputs.json'; inputs.write_text(json.dumps(self.input))
        args=SimpleNamespace(reuse_rc4=False,inputs=inputs,version='0.1.0-rc5')
        with patch.object(cr,'clean_main',return_value='a'*40),patch.object(cr,'git',return_value='same'),redirect_stdout(io.StringIO()):
            cr.prepare(args); draft=cr.OUT/'BCPL-0.1.0-rc5-BC0006-reservation'
            self.assertEqual(yaml.safe_load(cr.REGISTRY.read_text()),registry())
            self.assertTrue((draft/'SHA256SUMS').is_file())
            with patch.object(cr,'confirm',return_value=False): cr.reserve(draft)
            self.assertFalse((cr.MANIFESTS/'BCPL-0.1.0-rc5.yaml').exists())
            with patch.object(cr,'confirm',return_value=True): cr.reserve(draft)
            target=cr.MANIFESTS/'BCPL-0.1.0-rc5.yaml'
            self.assertEqual(cr.check_reservation(cr.read_registry(),r.read_manifest(target),target.read_bytes()),'BC0006')
            with self.assertRaises(r.Refusal): cr.reserve(draft)

    def test_prepare_and_reserve_0_2_0_layout(self):
        """The freeze path REL.3 uses: --prepare --template for an integration identity, then --reserve."""
        drafts=cr.DIST/'manifest/drafts'; drafts.mkdir(parents=True)
        template=drafts/'BCPL-0.2.0-rc1.draft.yaml'; shutil.copyfile(ROOT/'packaging/distribution/manifest/drafts'/template.name,template)
        inputs={'mode':'prepared','source_commit':'a'*40,'sources':{str(n):f'HERC02.BCPL.R3PREP.BT{n:04d}' for n in range(4,31)},
                'allocations':{str(n):[5,2,5] for n in range(3,31)},'evidence':'workarea/prepared'}
        ev=self.evidence.parent/'prepared30'; ev.mkdir()
        (ev/'prepared-inputs.json').write_text(json.dumps({k:v for k,v in inputs.items() if k!='evidence'}))
        (ev/'report.txt').write_text('synthetic 0.2.0 preparation receipt\n'); mvs.seal(ev)
        inputs['evidence']='workarea/prepared30'; inputs['evidence_seal_sha256']=cr.digest(ev/'SHA256SUMS')
        path=self.root/'inputs30.json'; path.write_text(json.dumps(inputs))
        args=SimpleNamespace(reuse_rc4=False,inputs=path,version='0.2.0-tooltest1',template=template)
        with patch.object(cr,'clean_main',return_value='a'*40),patch.object(cr,'git',return_value='same'),redirect_stdout(io.StringIO()):
            cr.prepare(args); draft=cr.OUT/'BCPL-0.2.0-tooltest1-BC0006-reservation'
            self.assertEqual(yaml.safe_load(cr.REGISTRY.read_text()),registry())          # nothing written until --reserve
            with patch.object(cr,'confirm',return_value=True): cr.reserve(draft)
            target=cr.MANIFESTS/'BCPL-0.2.0-tooltest1.yaml'
            reg=cr.read_registry()
            self.assertEqual(cr.check_reservation(reg,r.read_manifest(target),target.read_bytes()),'BC0006')
            self.assertEqual(reg['integration_tests']['BCPL-0.2.0-tooltest1']['state'],'reserved')
            self.assertEqual(len(reg['candidates']),4)
            self.assertEqual(cr.next_identity(reg,'0.2.0-rc1'),('BCPL-0.2.0-rc1','BC0007'))
            with self.assertRaises(r.Refusal): cr.reserve(draft)
        # The frozen integration manifest passes the canonical validator in release mode.
        cp=subprocess.run([sys.executable,'-B',str(ROOT/'tools/distribution/validate-manifest.py'),'--manifest',str(target)],capture_output=True,text=True)
        self.assertEqual(cp.returncode,0,cp.stderr)

    def test_prepare_and_reserve_0_2_0_candidate_on_the_next_volume(self):
        """The candidate freeze: --prepare --template for 0.2.0-rc1 proposes BC0007 and reserves a candidates row."""
        drafts=cr.DIST/'manifest/drafts'; drafts.mkdir(parents=True)
        template=drafts/'BCPL-0.2.0-rc1.draft.yaml'; shutil.copyfile(ROOT/'packaging/distribution/manifest/drafts'/template.name,template)
        inputs={'mode':'prepared','source_commit':'a'*40,'sources':{str(n):f'HERC02.BCPL.R3PREP.BT{n:04d}' for n in range(4,31)},
                'allocations':{str(n):[5,2,5] for n in range(3,31)},'evidence':'workarea/prepared'}
        ev=self.evidence.parent/'prepared30b'; ev.mkdir()
        (ev/'prepared-inputs.json').write_text(json.dumps({k:v for k,v in inputs.items() if k!='evidence'}))
        (ev/'report.txt').write_text('synthetic 0.2.0 preparation receipt\n'); mvs.seal(ev)
        inputs['evidence']='workarea/prepared30b'; inputs['evidence_seal_sha256']=cr.digest(ev/'SHA256SUMS')
        path=self.root/'inputs30b.json'; path.write_text(json.dumps(inputs))
        args=SimpleNamespace(reuse_rc4=False,inputs=path,version='0.2.0-rc1',template=template)
        # the fixture registry predates the integration row; reserve it first so the candidate lands on the volume after it
        integ=SimpleNamespace(reuse_rc4=False,inputs=path,version='0.2.0-tooltest1',template=template)
        with patch.object(cr,'clean_main',return_value='a'*40),patch.object(cr,'git',return_value='same'),redirect_stdout(io.StringIO()):
            cr.prepare(integ)
            with patch.object(cr,'confirm',return_value=True): cr.reserve(cr.OUT/'BCPL-0.2.0-tooltest1-BC0006-reservation')
        before=cr.read_registry()
        with patch.object(cr,'clean_main',return_value='a'*40),patch.object(cr,'git',return_value='same'),redirect_stdout(io.StringIO()):
            cr.prepare(args); draft=cr.OUT/'BCPL-0.2.0-rc1-BC0007-reservation'
            self.assertEqual(yaml.safe_load(cr.REGISTRY.read_text()),before)              # nothing written until --reserve
            with patch.object(cr,'confirm',return_value=True): cr.reserve(draft)
            target=cr.MANIFESTS/'BCPL-0.2.0-rc1.yaml'
            reg=cr.read_registry()
            self.assertEqual(cr.check_reservation(reg,r.read_manifest(target),target.read_bytes()),'BC0007')
            self.assertEqual(len(reg['candidates']),len(before['candidates'])+1)
            row=reg['candidates'][-1]
            self.assertEqual((row['candidate_id'],row['volser'],row['source_commit']),('BCPL-0.2.0-rc1','BC0007','a'*40))
            self.assertEqual(reg.get('integration_tests'),before.get('integration_tests'))   # the integration rows are untouched
            with self.assertRaises(r.Refusal): cr.reserve(draft)
        cp=subprocess.run([sys.executable,'-B',str(ROOT/'tools/distribution/validate-manifest.py'),'--manifest',str(target)],capture_output=True,text=True)
        self.assertEqual(cp.returncode,0,cp.stderr)

    def test_inquiry_termination(self):
        for name in ('DSPALST','DSPALLS'):
            deck=f'//{name} JOB X\n//             USER=X\n//             MSGLEVEL=(1,1)\n//SYSIN DD *\n LISTDS X LABEL\n/*\n'
            self.assertEqual(mvs.deck_without_job(deck,name),'//SYSIN DD *\n LISTDS X LABEL\n/*\n//\n')
            self.assertEqual(mvs.deck_without_job(deck+'//\n',name),mvs.deck_without_job(deck,name))
            with self.assertRaises(r.Refusal): mvs.deck_without_job(deck.replace('/*\n',''),name)

    def test_package_and_record(self):
        data=yaml.safe_dump(self.manifest,sort_keys=False).encode(); path=cr.MANIFESTS/'BCPL-0.1.0-rc5.yaml'; path.write_bytes(data)
        cr.REGISTRY.write_text(cr.append_reservation(cr.REGISTRY.read_text(),cr.new_entry(self.manifest,data)))
        folder=cr.OUT/'result-fixture'; folder.mkdir(); image=cr.TAPES/'bcpl-0.1.0-rc5-BC0006.aws'; image.write_bytes(b'fixture-not-real-aws')
        profiles={k:dict(pdses=p,members=n,functional=({s:{'cases':v} for s,v in zip(('language','bcpl','regression'),(11,17,12))} if k!='NATIVE' else {}))
                  for k,p,n in [('MR10',11,94),('NATIVE',11,71),('COMBINED',20,150)]}
        result=dict(candidate='BCPL-0.1.0-rc5',volser='BC0006',source_commit='a'*40,producer_commit='c'*40,
                    aws_sha256=cr.digest(image),profiles=profiles,status='PRIVATE_CANDIDATE_VERIFIED_QUALIFIED',publication_authorized=False)
        notices={n:b'notice fixture' for n in cr.NOTICE_FILES}
        archive,sha=cr.package(folder,path,data,image,result,notices)
        with ZipFile(archive) as z:
            self.assertEqual(z.read(image.name),image.read_bytes()); self.assertEqual(z.read(path.name),data)
            self.assertIn(b'BC0006',z.read('README.md'))
            for line in z.read('SHA256SUMS').decode().splitlines():
                checksum,name=line.split('  '); self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),checksum)
        result.update(archive=archive.name,archive_sha256=sha)
        (folder/'result.json').write_text(json.dumps(result)); rel='workarea/create-release/result-fixture'
        proposed=dict(candidate_id=result['candidate'],technical_state='verified-qualified-pending-owner-review',volser=result['volser'],
                      aws_sha256=result['aws_sha256'],archive_sha256=sha,private_evidence=rel,publication_authorized=False)
        (folder/'proposed-lifecycle.json').write_text(json.dumps(proposed)); mvs.seal(folder)
        (cr.OUT/'BC0006-no-retry.json').write_text(json.dumps(dict(candidate=result['candidate'],evidence=rel,head='c'*40)))
        with patch.object(cr,'clean_main',return_value='c'*40),patch.object(cr,'confirm',return_value=True),redirect_stdout(io.StringIO()):
            cr.record(folder)
            self.assertEqual(cr.read_registry()['lifecycle'][result['candidate']]['publication_authorized'],False)
            with self.assertRaises(r.Refusal): cr.record(folder)


    def simulate_run(self, *, approve=True, fail_write=False, manifest=None, idle_mvs='O-NRD', fail_key=None, resume=None, keep=None):
        """Exercise driver wiring with synthetic transport; not MVS acceptance."""
        manifest=manifest or self.manifest
        plan=cr.materials(manifest); cid=manifest['release']['candidate_id']; vol=manifest['volume']['volser']
        path=cr.MANIFESTS/(cid+'.yaml'); data=yaml.safe_dump(manifest).encode()
        image=cr.TAPES/f'bcpl-{manifest["release"]["version"]}-{vol}.aws'
        jcl=cr.ROOT/'mr10-kit-compiler/jcl'; jcl.mkdir(parents=True,exist_ok=True)
        suite='//S1 EXEC PGM=ICINT19\n//STEPLIB DD DSN=HERC02.BCPL.MR10KIT.LOAD,DISP=SHR\n//\n'
        for _,_,name,_,_ in cr.SUITES: (jcl/name).write_text(suite)
        cfg={'mvs':{'hlq':'HERC02','batch_user':'HERC02'},'runtime':{'docker_container':'mvs38j','reader_host':'127.0.0.1',
             'reader_port':3505,'hercules_host':'127.0.0.1','hercules_port':8038,'printer':'mvs-state/prt/prt00e.txt'}}
        for name in cr.NOTICE_FILES:
            p=cr.ROOT/name; p.parent.mkdir(parents=True,exist_ok=True)
            if not p.exists(): p.write_text('synthetic notice\n')
        core=SimpleNamespace(load_config=lambda:cfg,require_reader_ready=lambda cfg:None,stat_deck=lambda cfg,names:
            '//DSPALST JOB X\n//             USER=X\n//             MSGLEVEL=(1,1)\n//SYSIN DD *\n/*\n',
            dataset_missing=lambda report,name:name not in state['present'],extract_listds_block=lambda report,name:[],batch_password=lambda cfg:'password')
        self.vtoc_calls=[]; self.vtoc_names=[]
        def fake_vtoc(report,volume,names,**kw):
            # The formatted VTOC lists what earlier runs left; a name that is there is refused, as the real check does.
            self.vtoc_calls.append(kw); self.vtoc_names.append(list(names))
            hit=[n for n in names if n in state['present']]
            if hit: raise r.Refusal(hit[0]+': possible uncataloged VTOC presence')
            return {'iehlist_reported_free_total_tracks':8000}
        vtoc=SimpleNamespace(inspect_vtoc=fake_vtoc)
        state=keep if keep is not None else {'mounted':False,'jobs':[],'commands':[],'present':set()}; before={p for p in cr.OUT.iterdir() if p.is_dir()}
        def fake_job(core,cfg,folder,key,name,body,expected,max_rc=0,**kwargs):
            state['jobs'].append(key); report='synthetic report'
            if key=='stage': state['present'].update(plan['stage']+f'BT{n:04d}' for n in (1,2,3))
            for label,(_,_,rows,_) in plan['profiles'].items():
                if key==label.lower()+'-restore': state['present'].update(row[1] for row in rows)
            if (key=='write' and fail_write) or key==fail_key: raise RuntimeError('synthetic failure at '+key)
            if key=='boot': report=plan['boot']
            for label,(_,_,_,canonical) in plan['profiles'].items():
                if key==label.lower()+'-view': report=canonical+' COPY OUTDD=OUTPDS,INDD=INTAPE\n'
                if key.startswith(label.lower()+'-doc-'): report=plan['docs'][key.split('-doc-')[1]]
            if key.startswith('stage-doc-'): report=plan['docs'][key[len('stage-doc-'):]]
            if key.endswith('-read'):
                # An installed member reads back as the tape copy tailored with the install's HLQ and SITE (0.2.0 layout).
                prefix=plan['profiles'][key.split('-')[0].upper()][0]; hlq,_,site=prefix.partition('.BCPL.')
                report=tape_jcl.tailor(tape_jcl.to_tape_copy(suite,'MRSUITE'),hlq,site) if plan['native'] else suite
            return len(state['jobs']),report,'JOB RESULT: SUCCESS'
        def fake_command(folder,key,args):
            state['commands'].append(key)
            if key.endswith('-hercules'):
                return 'HHC02279I 0480 3420 '+('/tk5/tape/'+image.name if state['mounted'] else '* EMPTY')+'\n'
            if key.endswith('-mvs'): return '480 3400 '+('O' if state['mounted'] else idle_mvs)+'\n'
            if key.endswith('-mount'): state['mounted']=True
            if key=='unmount': state['mounted']=False
            if key=='initialize': image.write_bytes(b'fixture-aws')
            return 'synthetic command result'
        with ExitStack() as stack:
            def mock(obj,name,**kwargs): return stack.enter_context(patch.object(obj,name,**kwargs))
            self.pids=getattr(self,'pids',None) or iter(range(41000,42000)); mock(cr.os,'getpid',side_effect=lambda:next(self.pids))   # one evidence folder per run, even within a second
            mock(cr,'clean_main',return_value='c'*40); mock(cr,'valid_plan',return_value=(path,data,manifest,vol,plan))
            mock(cr,'originals'); mock(cr,'check_docker'); mock(cr,'confirm',return_value=approve)
            mock(cr,'load',side_effect=[core,object(),vtoc])
            mock(r,'read_mr10_panel',create=True,return_value=[{}]*12)
            mock(r,'evaluate_hetmap',create=True,return_value={'logical_datasets':21,'physical_files':64})
            mock(r,'inspect_mr10',create=True,return_value={'exp_contract_met':True,'golden_rp_and_code_match':True})
            mock(mvs,'verify_inventory',side_effect=lambda core,cfg,ls,folder,label,rows,volume:(1,2,sum(len(row[2]) for row in rows)))
            mock(mvs,'submit_job',side_effect=fake_job); mock(mvs,'run_command',side_effect=fake_command)
            mock(mvs,'exact_listds',return_value=({'volume':'TSO002','dsorg':'PS','recfm':'FB','lrecl':'80','blksize':'800'},[]))
            mock(mvs,'suite_deck',return_value=(suite,[('S1','ICINT19')]))
            mock(mvs,'profile_result',return_value=1); mock(mvs,'verify_demos',return_value={'synthetic':True})
            with redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()): rc=cr.run(cid,resume=resume)
        folders=[p for p in cr.OUT.iterdir() if p.is_dir()]; new=[p for p in folders if p not in before]; self.assertEqual(len(new),1)
        self.assertTrue((new[0]/'SHA256SUMS').is_file())
        return rc,state,new[0]

    def test_simulated_full_run(self):
        rc,state,folder=self.simulate_run()
        self.assertEqual(rc,0); self.assertFalse(state['mounted'])
        self.assertTrue((cr.OUT/'BC0006-no-retry.json').is_file())
        result=json.loads((folder/'result.json').read_text())
        self.assertEqual(result['status'],'PRIVATE_CANDIDATE_VERIFIED_QUALIFIED')
        self.assertEqual(sum(s['cases'] for p in result['profiles'].values() for s in p['functional'].values()),80)
        self.assertTrue((folder/result['archive']).is_file())
        self.assertFalse(result['publication_authorized'])

    def test_simulated_full_run_0_2_0_layout(self):
        template=yaml.safe_load((ROOT/'packaging/distribution/manifest/drafts/BCPL-0.2.0-rc1.draft.yaml').read_text())
        inputs={'mode':'prepared','source_commit':'a'*40,'sources':{str(n):f'HERC02.BCPL.R3PREP.BT{n:04d}' for n in range(4,31)},
                'allocations':{str(n):[5,2,5] for n in range(3,31)},'evidence':'workarea/prepared','evidence_seal_sha256':'d'*64}
        m=cr.build_manifest(registry(),inputs,'0.2.0-tooltest1',template)
        rc,state,folder=self.simulate_run(manifest=m)
        self.assertEqual(rc,0,(folder/'failure.json').read_text() if (folder/'failure.json').exists() else '')
        result=json.loads((folder/'result.json').read_text())
        self.assertEqual((result['candidate'],result['native_compiler'],result['volser']),('BCPL-0.2.0-tooltest1','included','BC0006'))
        self.assertEqual([result['profiles'][k]['tailored']['members'] for k in ('MR10','NATIVE','COMBINED')],[4,10,14])
        self.assertEqual((sum(x['pdses'] for x in result['profiles'].values()),sum(x['members'] for x in result['profiles'].values())),(60,451))
        self.assertEqual(sum(s['cases'] for p in result['profiles'].values() for s in p['functional'].values()),80)
        self.assertIn('mr10-tailored',state['jobs']); self.assertIn('combined-tailored',state['jobs'])
        self.assertEqual(sum(1 for j in state['jobs'] if j=='write'),1)

    def test_simulated_run_on_a_drive_untouched_since_ipl(self):
        """MVS keeps showing plain 'O' for the empty unit before and after the run (BC0006 halted on this live)."""
        rc,state,folder=self.simulate_run(idle_mvs='O')
        self.assertEqual(rc,0,(folder/'failure.json').read_text() if (folder/'failure.json').exists() else '')
        self.assertEqual(json.loads((folder/'result.json').read_text())['status'],'PRIVATE_CANDIDATE_VERIFIED_QUALIFIED')
        self.assertEqual(sum(1 for j in state['jobs'] if j=='write'),1)

    def test_free_space_check_tolerates_a_fragmented_volume(self):
        """IEHLIST's second figure can exceed one cylinder after many deletions (BC0006 preflight halted on it)."""
        rc,state,folder=self.simulate_run()
        self.assertEqual(rc,0); self.assertEqual(self.vtoc_calls,[{'fragmented_ok':True}])
        review=cr.load(ROOT/'packaging/distribution/create-tape/scripts/ta2-target-review')
        report=('CONTENTS OF VTOC ON VOL TSO002 <THIS IS DATA SET NAME LISTING>\n DATA SET NAME SER NO\n'
                ' SYS1.LINKLIB 1 TSO002 1 00001\n THERE ARE   40 EMPTY CYLINDERS PLUS   133 EMPTY TRACKS ON THIS VOLUME\n')
        with self.assertRaises(review.Refusal): review.inspect_vtoc(report,'TSO002',['HERC02.NOT.THERE'])
        self.assertEqual(review.inspect_vtoc(report,'TSO002',['HERC02.NOT.THERE'],fragmented_ok=True)['iehlist_reported_free_total_tracks'],733)

    def test_continuation_after_a_halt_reuses_the_tape_and_the_installed_profile(self):
        """BC0006 halted after installing MR10 (checker fault); a continuation restores the rest from the same tape."""
        template=yaml.safe_load((ROOT/'packaging/distribution/manifest/drafts/BCPL-0.2.0-rc1.draft.yaml').read_text())
        inputs={'mode':'prepared','source_commit':'a'*40,'sources':{str(n):f'HERC02.BCPL.R3PREP.BT{n:04d}' for n in range(4,31)},
                'allocations':{str(n):[5,2,5] for n in range(3,31)},'evidence':'workarea/prepared','evidence_seal_sha256':'d'*64}
        m=cr.build_manifest(registry(),inputs,'0.2.0-tooltest1',template)
        rc,state,halted=self.simulate_run(manifest=m,fail_key='mr10-language-read')
        self.assertEqual(rc,2); self.assertTrue(json.loads((halted/'failure.json').read_text())['no_retry'])
        marker=cr.OUT/'BC0006-no-retry.json'; image=cr.TAPES/'bcpl-0.2.0-tooltest1-BC0006.aws'
        self.assertTrue(marker.is_file() and image.is_file()); first=list(state['jobs'])
        self.assertIn('mr10-restore',first); self.assertNotIn('native-restore',first)
        sha=cr.digest(image); marker_text=marker.read_text()
        # Refused: a wrong hash, an unknown profile, another candidate's marker, no halt record.
        for bad in (dict(evidence=halted,sha='0'*64,installed={'MR10'}),dict(evidence=halted,sha=sha,installed={'WRONG'}),
                    dict(evidence=halted.parent,sha=sha,installed={'MR10'})):
            with self.subTest(bad=sorted(bad)), self.assertRaises(r.Refusal): self.simulate_run(manifest=m,resume=bad,keep=state)
        self.assertEqual(state['jobs'],first)
        rc,state,folder=self.simulate_run(manifest=m,resume=dict(evidence=halted,sha=sha,installed={'MR10'}),keep=state)
        self.assertEqual(rc,0,(folder/'failure.json').read_text() if (folder/'failure.json').exists() else '')
        new=state['jobs'][len(first):]
        for forbidden in ('stage','docs','write','mr10-restore','mr10-bt2','mr10-view'): self.assertNotIn(forbidden,new)
        for wanted in ('native-restore','combined-restore','mr10-language-read','combined-regression-read','mr10-tailored'): self.assertIn(wanted,new)
        self.assertNotIn('initialize',[c for c in state['commands'][len(state['commands'])-len(new):]] )
        result=json.loads((folder/'result.json').read_text())
        self.assertEqual(result['status'],'CONTINUATION_NOT_A_CANDIDATE_RUN'); self.assertFalse(result['publication_authorized'])
        self.assertEqual(result['restored_by_halted_run'],['MR10'])
        self.assertEqual((sum(x['pdses'] for x in result['profiles'].values()),sum(x['members'] for x in result['profiles'].values())),(60,451))
        self.assertEqual(marker.read_text(),marker_text); self.assertEqual(cr.digest(image),sha)
        # The continuation checked (catalog and VTOC) only what it creates; the stage and MR10 data sets it left alone are present.
        resumed=self.vtoc_names[-1]
        self.assertTrue(resumed and all('.R0006NT.' in n or '.R0006CB.' in n for n in resumed))
        self.assertFalse(any('.R0006ST.' in n or '.R0006MR.' in n for n in resumed))
        # The recipient proof reads exactly what the install left: its namespaces, data sets and members exist in the plan.
        proof=runpy.run_path(str(ROOT/'tools/checks/run-rel3-recipient-proof'))
        plan=cr.materials(m)
        for sfx,label,site,prefix,items in proof['plan_of']('BC0006'):
            profile=plan['profiles'][{'NT':'NATIVE','CB':'COMBINED'}[sfx]]
            self.assertEqual(prefix,profile[0]); rows={row[1]:row[2] for row in profile[2]}
            for dataset,member in items: self.assertIn(member,rows[prefix+'.'+dataset])
        self.assertFalse(list(folder.glob('*.zip')))

    def test_resume_arguments_are_parsed_and_gated(self):
        for argv in (['--resume','x','--tape-sha256','a'],['--run','BCPL-0.2.0-tooltest1','--resume','x'],
                     ['--run','BCPL-0.2.0-tooltest1','--tape-sha256','a'],['--run','BCPL-0.2.0-tooltest1','--installed','MR10']):
            with self.subTest(argv=argv), self.assertRaises(r.Refusal): cr.main(argv)

    def test_simulated_decline(self):
        rc,state,folder=self.simulate_run(approve=False)
        self.assertEqual(rc,0); self.assertNotIn('stage',state['jobs']); self.assertNotIn('initialize',state['commands'])
        self.assertFalse((cr.OUT/'BC0006-no-retry.json').exists())
        self.assertEqual(json.loads((folder/'result.json').read_text())['status'],'DECLINED_NO_WRITE')

    def test_simulated_write_failure(self):
        rc,state,folder=self.simulate_run(fail_write=True)
        self.assertEqual(rc,2); self.assertTrue((cr.OUT/'BC0006-no-retry.json').is_file())
        self.assertTrue(json.loads((folder/'failure.json').read_text())['no_retry'])
        self.assertFalse((folder/'result.json').exists())
        self.assertNotIn('boot',state['jobs'])

    def test_no_retry_guard(self):
        (cr.OUT/'BC0006-no-retry.json').write_text('{}')
        with patch.object(cr,'clean_main',return_value='a'*40),patch.object(cr,'valid_plan',return_value=(None,b'',self.manifest,'BC0006',{})),patch.object(cr,'load') as load:
            with self.assertRaises(r.Refusal): cr.run('BCPL-0.1.0-rc5')
            load.assert_not_called()


if __name__=='__main__': unittest.main()
