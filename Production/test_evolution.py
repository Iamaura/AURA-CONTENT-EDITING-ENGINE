"""Evaluation regression, negative controls and scoped learning on invented data."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import evolution as ev

FIX = ev.HERE/'verification'


class Controls(unittest.TestCase):
    def test_ty02_cover_both_pillars(self):
        good = ev.read(FIX/'ledger-fixture.json')
        self.assertEqual(ev.ledger(good)['counts'], dict(settlement=12, evolution=12))
        for change in [dict(first=7), dict(first=9), dict(last=18), dict(state='rest'),
                       dict(word=' '), dict(world=None), dict(force=''),dict(last=True)]:
            broken = deepcopy(good)
            broken['intervals'][1].update(change)
            with self.assertRaises(ValueError):
                ev.ledger(broken)
        good['intervals'][-1].update(state='rest',reason='hold',exit='light',approval_ref='fixture')
        self.assertFalse(ev.ledger(good)['reviewed'])

    def test_ci03_missing_tests_and_false_pass(self):
        old = dict(commit='fixture', kind='public', tests=[dict(test='test_av01_late', result='pass')],
                   counts={'pass':1}, exit_status=0)
        for result in ('pass','fail','skipped'):
            new = dict(old, tests=[dict(test='added',result=result)], counts={result:1},
                       exit_status=int(result=='fail'))
            self.assertEqual(ev.regression(old,new)['lost'], ['test_av01_late'])
        with self.assertRaises(ValueError):
            ev.regression(old,dict(old,tests=[]))
        with self.assertRaises(ValueError):
            ev.regression(old,dict(old,kind='full'))
        self.assertEqual(ev.regression(old,old)['creative_status'], 'unassessed')

    def test_findings(self):
        r = ev.read(FIX/'evaluation-fixture.json')
        result = ev.evolve([('a',r),('a',r),('b',r)])
        self.assertEqual(result['first']['lens'],'integration')
        self.assertEqual(result['backlog'][0]['frequency'],2)
        self.assertFalse(result['automatic_promotion'])
        for k in ['impact','reliability','feasibility']:
            bad = deepcopy(r)
            bad['findings'][0][k] = True
            with self.assertRaises(ValueError):
                ev.gaps([('a',bad)])

    def test_actual_rubric_keys_and_research(self):
        self.assertEqual(set(ev.LENSES),set(ev.CRITERIA)|{'technical'})
        for k in ev.LENSES:
            course = ev.curriculum(k)
            self.assertTrue((ev.HERE/course['resource']).exists())
            self.assertTrue((ev.HERE.parent/'.claude/agents'/(course['agent']+'.md')).is_file())
            self.assertTrue((ev.HERE.parent/'.claude/skills'/course['skill']/'SKILL.md').is_file())
            self.assertTrue(course['research']['reject'])
        card = dict(scores={k:4 for k in ev.CRITERIA}, hard_stops_passed={k:True for k in ev.HARD_STOPS})
        self.assertEqual(ev.gaps([('a',card)]),[])
        card['scores']['typography']=1
        card['hard_stops_passed']['technical_integrity']=False
        self.assertEqual([g['lens'] for g in ev.gaps([('a',card)])], ['technical','typography'])

    def test_comparison_gaps(self):
        r = dict(reviews=[{},{}], assessment=dict(state='retain',results=[dict(delta={'composition':-1})]*2))
        self.assertEqual(ev.gaps([('a',r)])[1]['lens'],'composition')

    def test_cli_help_and_invalid_calls(self):
        for name in 'qualify regression gap-scan evolve frontier curriculum benchmark compare calibrate promote'.split():
            cmd = [sys.executable,str(ev.HERE/'evaluate.py'),name]
            self.assertEqual(subprocess.run(cmd+['--help'],capture_output=True).returncode,0,name)
            self.assertNotEqual(subprocess.run(cmd+['--unknown-flag'],capture_output=True).returncode,0,name)


class Memory(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.enterContext(patch.object(ev.workspace,'media_root',return_value=self.root))
        self.project = self.root/'Projects/example'
        self.run = self.project/'00_Admin/DirectorRoom/run1'
        self.run.mkdir(parents=True)
        self.proof = self.project/'proof.txt'
        self.proof.write_text('synthetic record')
        self.row = ev.read(ev.HERE/'director-personality/learning-record.template.json')
        self.row.update(record_id='one',project_id='example',run_id='run1')
        self.row['lesson']['claim']='camera low'
        self.row['evidence'].update(revision_path='proof.txt',artifact_hashes=[dict(
            path='proof.txt',sha256=ev.workspace.sha256(self.proof))])

    def test_me01_scope_and_conflicts(self):
        two = deepcopy(self.row)
        two.update(record_id='two')
        two['lesson']['claim']='camera high'
        two['feedback']['artist_decision']='reject'
        rows = [self.row,two]
        self.assertEqual(ev.memory(rows,'camera','other'),[])
        self.assertEqual(len(ev.memory(rows,'camera',None)),2)
        self.assertEqual(ev.memory([],'camera',None),[])
        two['lesson']['supersedes_record_id']='one'
        self.assertEqual([r['record'] for r in ev.memory(rows,'camera',None)],['two'])
        self.assertFalse(ev.memory(rows,'camera',None)[0]['grants_permission'])

    def test_me01_self_claim_is_not_a_signature(self):
        self.row['lesson']['state']='confirmed signature'
        other=deepcopy(self.row)
        other.update(record_id='two')
        other['lesson'].update(state='observation',supersedes_record_id='one')
        found = ev.memory([self.row,other],'camera',None)
        self.assertEqual(len(found),2)
        self.assertNotEqual(found[0]['state'],'confirmed signature')

    def test_me02_validate_artifacts(self):
        self.assertEqual(ev.memory([self.row],'camera',None)[0]['evidence'],'current')
        self.proof.write_text('changed')
        self.assertEqual(ev.memory([self.row],'camera',None)[0]['evidence'],'stale or missing')
        self.row['evidence']['artifact_hashes'][0]['path']='../outside'
        with self.assertRaises(ValueError):
            ev.memory([self.row],'camera',None)

    def test_me03_failed_experiment_and_new_iteration(self):
        lesson = ev.memory([self.row],'camera',None)[0]
        data = dict(phase='propose',project_id='example',run_id='run1',id='experiment',question='lower?',
                    advance='foreground occlusion',minimum_proof='one move',risk='mask',stop='slip',
                    rollback='previous',budget='one minute',prior_lesson=lesson['record'],lens='composition')
        p = self.run/'trial.json'
        p.write_text(json.dumps(data))
        first = ev.frontier(p)
        with self.assertRaises(FileExistsError):
            ev.frontier(p)
        data.update(phase='failed',proposal_sha256=first['sha256'],observed='slip',lesson='hold back',
                    next_question='Can a reflection lead?',evidence='Private/Projects/example/proof.txt',
                    sha256=ev.workspace.sha256(self.proof))
        p.write_text(json.dumps(data))
        result = ev.frontier(p)
        self.assertFalse(result['approved'])
        data.update(id='second',phase='propose',prior_lesson=result['record'],question=data['next_question'])
        p.write_text(json.dumps(data))
        self.assertNotEqual(ev.frontier(p)['sha256'],first['sha256'])
