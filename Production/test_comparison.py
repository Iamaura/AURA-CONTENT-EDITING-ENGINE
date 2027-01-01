"""Synthetic exercises, including invented record data. No artist or reviewer claims."""
from copy import deepcopy
from pathlib import Path
import json
import shutil
import subprocess
import unittest
from unittest.mock import patch

import comparison as c
import test_director_gate


def calibration(name):
    answers = {k: dict(category=x, score=y, stop=z) for k, (x, y, z) in c.ANCHORS.items()}
    return dict(reviewer_id=name, run_id='cal-' + name, answers=answers)


def review(key, name):
    card = dict(scores={k: 4 for k in c.gate.CRITERIA}, full_motion_audio=True, frame=8,
                hard_stops_passed={k: True for k in c.gate.HARD_STOPS}, observation='fixture', defects=[])
    first = deepcopy(card)
    first['scores']['typography'] = 3
    first['defects'].append(dict(frame=5, seen='fixture', fix='fixture', critical=False))
    return dict(reviewer_id=name, run_id='run-' + name, calibration=calibration(name), date=c.now(),
                reason='fixture', trade_off='fixture', preference=key['pair']['candidate']['label'],
                ticket_sha256=c.digest(key['ticket']), **{key['pair']['candidate']['label']: card,
                key['pair']['champion']['label']: first})


class Decisions(unittest.TestCase):
    def setUp(self):
        self.key = {'ticket': {'format': {'frames': 24}}, 'created': c.now(),
                    'pair': {k: {'label': v, 'render': {'builder_id': 'maker', 'builder_run_id': 'build'}}
                             for k, v in zip(c.ROLES, c.LABELS)}}
        self.rows = [review(self.key, s) for s in ('one', 'two')]

    def decide(self):
        return c.assess(self.key, 'typography', self.rows)

    def test_scores_do_not_override_hard_stops_or_a_regression(self):
        self.assertEqual(self.decide()['state'], 'eligible')
        card = self.rows[0]['B']
        card['hard_stops_passed']['identity_integrity'] = False
        self.assertEqual(self.decide()['state'], 'rejected')
        card['hard_stops_passed']['identity_integrity'] = True
        card['defects'] = deepcopy(self.rows[0]['A']['defects'])
        card['scores']['composition'] = 2
        self.assertEqual(self.decide()['state'], 'rejected')
        card['scores'] = {k: 3 for k in c.gate.CRITERIA}
        self.assertEqual(self.decide()['state'], 'rejected')
        card['scores'] = {k: 4 for k in c.gate.CRITERIA}
        card['defects'][0]['critical'] = True
        self.assertEqual(self.decide()['state'], 'rejected')

    def test_disagreement_is_adjudicated_without_changing_prior_reviews(self):
        self.rows[0]['preference'] = 'A'
        result = self.decide()
        self.assertEqual(result['state'], 'adjudicate')
        self.rows.append(dict(review(self.key, 'three'), resolves=result['resolves']))
        self.assertEqual(self.decide()['state'], 'eligible')
        self.rows[1]['reason'] = 'changed'
        with self.assertRaises(ValueError):
            self.decide()

    def test_no_improvement(self):
        self.assertEqual(c.assess(self.key, 'composition', self.rows)['state'], 'retain')

    def test_distinct_ids_runs_and_full_evidence(self):
        for fail in (dict(reviewer_id='M-A-K-E-R'), dict(run_id='build'), dict(run_id='RUN.TWO'),
                     dict(ticket_sha256='old'), dict(date='2000-01-01T00:00:00Z')):
            with self.subTest(fail=fail), self.assertRaises(ValueError):
                c.assess(self.key, 'typography', [{**self.rows[0], **fail}, self.rows[1]])
        for fail in (dict(full_motion_audio=False), dict(frame=24), dict(frame=-1), dict(scores={})):
            with self.subTest(fail=fail), self.assertRaises(ValueError):
                c.assess(self.key, 'typography', [{**self.rows[0], 'B': {**self.rows[0]['B'], **fail}}, self.rows[1]])
        self.rows[1]['calibration']['answers'].clear()
        self.assertFalse(c.calibrate(self.rows[1]['calibration'])['passed'])
        with self.assertRaises(ValueError):
            self.decide()


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'needs FFmpeg')
class Screening(unittest.TestCase):
    def setUp(self):
        fixture = test_director_gate.GateTests()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        self.fx = fixture
        self.root = fixture.root.resolve()
        drive = patch.object(c.workspace, 'media_root', lambda: self.root / 'Private')
        drive.start()
        self.addCleanup(drive.stop)
        self.sample = self.root / 'Private/Projects/off-trends'
        src = self.sample / 'control.mov'
        auth = self.sample / 'permission.txt'
        auth.write_text('synthetic fixture only')
        self.make(src)
        request = self.sample / 'request.json'
        c.save(request, dict(benchmark_id='orbit', version=1, source=str(src), source_version='v1',
                             run_id='test-01', maker='builder', authorization=str(auth), hypothesis='fixture',
                             baseline='fixture', novelty='fixture'))
        self.binding = str(c.benchmarks.bind(request))
        self.controls = c.benchmarks.verify_binding(Path(self.binding))
        self.plan = dict(hypothesis='fixture', target='typography', run_id='test-01',
                         champion=dict(path='Private/Projects/off-trends/a.mov', builder_id='producer',
                                       builder_run_id='run-first', version='v1'),
                         candidate=dict(path='Private/Projects/off-trends/b.mov', builder_id='builder',
                                        builder_run_id='run-build', version='v2'))
        p = c.render_path(self.plan['champion'])
        self.make(p)
        self.plan['champion']['sha256'] = c.workspace.sha256(p)
        self.spec = self.sample / 'plan.json'
        c.save(self.spec, self.plan)
        c.run(['compare', 'plan', self.binding, str(self.spec)])
        self.folder = c.run_dir('test-01')
        self.record = c.load(self.folder / 'plan.json')
        self.candidate = c.render_path(self.plan['candidate'])

    @staticmethod
    def make(p, vf='null'):
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=160x120:r=24:d=1',
                        '-f', 'lavfi', '-i', 'anullsrc=d=1:r=48000', '-vf', vf, '-metadata', 'title=maker',
                        '-c:v', 'mpeg4', '-c:a', 'pcm_s16le', p], check=True)

    def test_wrong_frames_and_existing_candidate_are_blocked(self):
        self.make(self.candidate, 'trim=end_frame=22')
        with self.assertRaises(ValueError):
            c.blind(self.controls, self.folder, self.record)
        with self.assertRaises(ValueError):
            c.plan(self.controls, self.plan)

    def test_alias_and_unfrozen_holdout_fail_before_screening(self):
        duplicate = deepcopy(self.plan)
        duplicate['candidate']['path'] = duplicate['champion']['path']
        with self.assertRaisesRegex(ValueError, 'Distinct version'):
            c.plan(self.controls, duplicate)
        with self.assertRaisesRegex(ValueError, 'Frozen'):
            c.plan(dict(self.controls, split='holdout', snapshot_sha256='fixture'), self.plan)

    def test_changed_plan_and_reversed_key_blocked(self):
        self.make(self.candidate, 'hflip')
        cmd = ['compare', 'blind', self.binding, 'test-01']
        changed = deepcopy(self.record)
        changed['proposal']['target'] = 'composition'
        path = self.folder / 'plan.json'
        path.write_text(json.dumps(changed))
        with self.assertRaisesRegex(ValueError, 'plan receipt'):
            c.run(cmd)
        path.write_text(json.dumps(self.record))
        c.run(cmd)
        keypath = self.folder / 'key.json'
        key = c.load(keypath)
        a, b = key['pair'].values()
        a['label'], b['label'] = b['label'], a['label']
        keypath.write_text(json.dumps(key))
        with self.assertRaisesRegex(ValueError, 'mapping'):
            c.inspect_pair(self.folder, self.record)

    def test_identical_pictures_rejected(self):
        self.make(self.candidate)
        with self.assertRaisesRegex(ValueError, 'Identical'):
            c.run(['compare', 'blind', self.binding, 'test-01'])

    def test_blind_packet_recheck_and_promotion(self):
        self.make(self.candidate, 'hflip')
        c.run(['compare', 'blind', self.binding, 'test-01'])
        key = c.inspect_pair(self.folder, self.record)
        p = self.folder / 'screening/A.mov'
        self.assertEqual(set(i['label'] for i in key['pair'].values()), {'A', 'B'})
        self.assertNotIn('maker', json.dumps(c.av.probe(p)))
        self.assertNotIn('candidate', json.dumps(key['ticket']))
        rows = [review(key, s) for s in ('one', 'two')]
        rows[0]['preference'] = 'tie'
        files = [str(self.sample / (s + '.json')) for s in ('one', 'two', 'judge')]
        for path, row in zip(files, rows):
            c.save(Path(path), row)
        cmd = ['compare', 'assess', self.binding, 'test-01', *files[:2]]
        first = c.run(cmd)
        self.assertEqual(first['state'], 'adjudicate')
        with self.assertRaises(ValueError):
            c.run(cmd)
        c.save(Path(files[2]), dict(review(key, 'judge'), resolves=first['resolves']))
        judged = cmd + ['--judge', files[2]]
        self.assertEqual(c.run(judged)['state'], 'eligible')
        with self.assertRaises(ValueError):
            c.run(judged)
        report = c.load(self.folder / 'assessment.json')
        sha = c.workspace.sha256(self.candidate)
        packet = self.fx.packet()
        shot = packet['shots'][0]
        shot['motion_proof'] = dict(path=self.plan['candidate']['path'], sha256=sha)
        shot['independent_review'] = self.fx.review(sha)
        path = self.sample / 'packet.json'
        c.save(path, packet)
        count = self.controls['format']['frames']
        coverage = dict(artifact_sha256=sha, frames=count, intervals=[
            dict(first=0, last=count-1, state='evolution', force='fixture', word='test', world='test')])
        timeline = self.sample / 'coverage.json'
        c.save(timeline, coverage)
        decision = dict(ledger=str(timeline), ledger_sha256=c.digest(coverage),
                        artist='IAMAURA', scope='benchmark', decision='approved', said='fixture only', artist_decision_id='fixture',
                        sha256=sha, date=c.now(), assessment_sha256=c.digest(report), motion_packet=str(path),
                        packet_sha256=c.digest(packet), gates={f'G{i}': True for i in range(7)})
        args = self.controls, self.folder, self.record, key, report
        for fail in (dict(artist='wrong'), dict(ledger_sha256='old'), dict(scope='release'), dict(date=''), dict(sha256='old'), dict(gates={}), dict(assessment_sha256='old')):
            with self.assertRaises(ValueError):
                c.promote(*args, {**decision, **fail})
        vote = self.sample / 'synthetic.json'
        c.save(vote, decision)
        cmd = ['promote', self.binding, 'test-01', str(vote)]
        self.assertEqual(c.run(cmd)['generation'], 1)
        with self.assertRaises(ValueError):
            c.run(cmd)
        p.write_bytes(b'changed')
        with self.assertRaises(ValueError):
            c.inspect_pair(self.folder, self.record)


if __name__ == '__main__':
    unittest.main()
