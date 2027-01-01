"""Find evidence gaps. No function here assigns artistic marks or authorizes a release."""
from collections import Counter
from pathlib import Path
import json
import re

from director_gate import CRITERIA, HARD_STOPS
import workspace

HERE = Path(__file__).resolve().parent


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


LENSES = read(HERE / 'verification/lenses.json')
CASES = {c['id']: i['issue'] for i in read(HERE / 'verification/acceptance-matrix.json')['initiatives']
         for c in i['tests']}
CAUSES = {v['cause_to_investigate'] for v in LENSES.values()}
SIGNALS = {'defect', 'artist_correction', 'regression', 'benchmark_failure', 'tool_unavailable',
           'bottleneck', 'unused_research', 'compatibility', 'novelty', 'test_failure', 'blocked'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def words(*values):
    return all(isinstance(x, str) and x.strip() for x in values)


def ledger(data):
    """Inclusive edit intervals, matching the private shot plan. Never infer observed motion."""
    count = data['frames']
    require(type(count) is int and count > 0, 'positive frame count required')
    end = 0
    totals = Counter()
    for row in data['intervals']:
        a, b, state = row['first'], row['last'], row['state']
        require(type(a) is int and type(b) is int and a == end and a <= b < count,
                f'gap, overlap or invalid interval at frame {end}')
        require(state in ('evolution', 'settlement', 'rest'), 'unknown frame state')
        if state == 'rest':
            require(words(row.get('reason'), row.get('exit'), row.get('approval_ref')),
                    'unjustified rest')
        else:
            require(words(row.get('force'), row.get('word'), row.get('world')), 'missing joint action')
        totals[state] += b - a + 1
        end = b + 1
    require(end == count, 'missing tail')
    require(totals['evolution'] > 0, 'no integrated evolution')
    return dict(frames=end, counts=dict(totals), reviewed=False)


def testmap(report):
    require(report['kind'] in ('full', 'public', 'mutation') and report['tests'], 'missing test run')
    out = {}
    for item in report['tests']:
        key = item['test']
        if report['kind'] == 'mutation':
            # Several operators may share the same sentinel test.
            key = f"{item['file']}:{key}:{sum(k.startswith(item['file']+':'+key+':') for k in out)}"
        require(words(key) and key not in out and item['result'] in ('pass','fail','skipped'),
                'duplicate or invalid test')
        out[key] = item['result']
    require(Counter(out.values()) == Counter(report['counts']), 'inconsistent test counts')
    require(report['exit_status'] in (0, 1) and (report['exit_status'] or 'fail' not in out.values()),
            'inconsistent exit status')
    return out


def regression(old, new):
    require(old['kind'] == new['kind'], 'incomparable test scopes')
    before, after = testmap(old), testmap(new)
    lost = sorted(k for k in before if k not in after or before[k] == 'pass' and after[k] != 'pass')
    failed = sorted(k for k in after if after[k] == 'fail')
    skipped = sorted(k for k in after if after[k] == 'skipped')
    return dict(baseline=old['commit'], candidate=new['commit'], lost=lost, failures=failed,
                added=sorted(after.keys()-before.keys()), skipped=skipped,
                recovered=sorted(k for k in before if before[k] != 'pass' and after.get(k) == 'pass'),
                status='fail' if lost or failed or new['exit_status'] else 'blocked' if skipped else 'pass',
                scope=new['kind'], not_run=new.get('not_run', []), creative_status='unassessed')


def observations(data):
    """Accept test reports, director review evidence, and normalized production findings."""
    if 'capabilities' in data:
        for row in data['capabilities']:
            if row['status'] in ('blocked','fail'):
                yield dict(finding('technical','blocked', row['id']+' '+', '.join(row['gaps']),2,
                                   3 if row['status']=='fail' else 1),issue=11,cause='missing knowledge')
    elif 'tests' in data:
        states = testmap(data)
        if data['exit_status'] and 'fail' not in states.values():
            yield finding('technical', 'test_failure', 'runner error', 4, 4)
        for key, result in states.items():
            if result == 'pass':
                continue
            m = re.search(r'test_([a-z]{2})(\d{2})_', key)
            case = m[1].upper() + '-' + m[2] if m else ''
            yield dict(finding('technical', 'blocked' if result == 'skipped' else 'test_failure',
                               key, 2 if result == 'skipped' else 4, 4), issue=CASES.get(case, 15))
    elif 'assessment' in data and 'reviews' in data:
        assessment = data['assessment']
        results = assessment['results']
        require(len(results) == len(data['reviews']) >= 2, 'incomplete comparison')
        if assessment['state'] != 'eligible':
            yield finding('technical', 'benchmark_failure', assessment['state'], 3, 4)
        for i, result in enumerate(results):
            for label in ('A','B'):
                for defect in data['reviews'][i].get(label, {}).get('defects', []):
                    yield finding(defect.get('lens', 'technical'), 'defect',
                                  f"vote {i+1} {label} frame {defect['frame']} {defect['seen']}",
                                  3, 4 if defect['critical'] else 2)
            for k, delta in result['delta'].items():
                if delta < 0:
                    yield finding(k, 'regression', f'vote {i+1} changed {k} by {delta}', 3, 3)
    elif 'scores' in data:
        scores = data['scores']
        require(set(scores) == set(CRITERIA), 'incomplete rubric')
        for k, value in scores.items():
            require(type(value) is int and 0 <= value <= 4, 'invalid score')
            if value < 3:
                yield finding(k, 'defect', f'{k} scored {value}', 4-value, 3)
        if sum(scores.values()) < 34:
            yield finding('technical', 'benchmark_failure', 'rubric total below 34', 4, 4)
        for key in HARD_STOPS:
            if data.get('hard_stops_passed', {}).get(key) is not True:
                yield finding('technical', 'blocked', key, 4, 4)
        for d in data.get('defects', []):
            if isinstance(d, str):
                yield finding('technical', 'defect', d, 2, 2)
            elif isinstance(d, dict) and 'seen' in d:
                yield finding(d.get('lens', 'technical'), 'defect', f"frame {d['frame']} {d['seen']}",
                              3, 4 if d['critical'] else 2)
            else:
                yield d
    else:
        require(data['schema_version'] == 1 and isinstance(data['findings'], list), 'unknown findings')
        yield from data['findings']


def finding(lens, signal, evidence, impact, reliability):
    return dict(lens=lens, signal=signal, evidence=evidence, impact=impact,
                reliability=reliability, feasibility=2)


def gaps(inputs):
    grouped = {}
    for evidence_id, data in inputs:
        for item in observations(data):
            key = item['lens']
            require(key in LENSES and item['signal'] in SIGNALS and words(item['evidence']),
                    'invalid finding')
            lens = LENSES[key]
            cause = item.get('cause', lens['cause_to_investigate'])
            issue = item.get('issue', lens['issue'])
            require(cause in CAUSES and type(issue) is int and 2 <= issue <= 15, 'unknown cause or issue')
            ranks = [item[k] for k in ('impact','reliability','feasibility')]
            require(all(type(n) is int and 1 <= n <= 4 for n in ranks), 'ratings must be integers 1..4')
            group = (key, cause, issue, item['signal'])
            entry = grouped.setdefault(group, dict(lens=key, cause_hypothesis=cause, signal=item['signal'],
                issue=issue, impact=0, reliability=0, feasibility=4, evidence=[], **{k:lens[k] for k in
                ('agent','skill','resource','question','experiment','acceptance')}))
            ref = dict(record=evidence_id, detail=item['evidence'])
            if ref not in entry['evidence']:
                entry['evidence'].append(ref)
            entry['impact'] = max(entry['impact'], ranks[0])
            entry['reliability'] = max(entry['reliability'], ranks[1])
            entry['feasibility'] = min(entry['feasibility'], ranks[2])
    for row in grouped.values():
        row['frequency'] = len({e['record'] for e in row['evidence']})
        row['severity'] = 'critical' if row['reliability'] == 4 else 'high' if row['impact'] >= 3 else 'normal'
        row['priority'] = 3*row['impact'] + 3*row['reliability'] + min(row['frequency'], 4) + row['feasibility']
    return sorted(grouped.values(), key=lambda r: (r['severity'] != 'critical', -r['priority'], r['issue']))


def curriculum(key):
    lens = LENSES[key]
    options = [dict(id=e['id'], status=e['status'], risk=e.get('watch')) for e in
               read(HERE / 'effects/effects.json')['effects'] if key in e.get('lifts', [])]
    return dict(lens=key, **lens, available_to_study=options, research=read(
        HERE/'verification/research.json')[key], clearance='Study only. Check asset and host before testing.')


def evolve(inputs):
    rows = gaps(inputs)
    for row in rows:
        if row['lens'] == 'technical':
            cases = [case for case, issue in CASES.items() if issue == row['issue']]
            if cases:
                row['resource'] = 'verification/acceptance-matrix.json'
                row['experiment'] = 'Reproduce the named failure using ' + ', '.join(cases)
                row['acceptance'] = 'Rerun the relevant positive and negative controls. Keep missing host proof blocked.'
    first = None
    if rows:
        first = {**curriculum(rows[0]['lens']), **rows[0]}
    return dict(backlog=rows, first=first,
                action='Reproduce, isolate cause, then pre-register a comparison.' if rows else
                       'No reported defect in this input. Check missing tiers before claiming progress.',
                automatic_promotion=False)


def memory(records, query, scope, legacy=()):
    """Return matching scoped information without creating artist decisions or release credit."""
    by_id = {r['record_id']: r for r in records}
    require(len(by_id) == len(records), 'duplicate learning ID')
    seen = set()
    results = []
    for key, r in by_id.items():
        require(words(key, r['project_id'], r['run_id']) and r['private_workspace_only'] is True,
                'missing private learning identity')
        lesson = r['lesson']
        require(lesson['state'] in ('observation','experiment','candidate principle','confirmed signature','superseded'),
                'unsupported lesson state')
        parent = lesson.get('supersedes_record_id')
        chain = {key}
        while parent:
            require(parent in by_id and parent not in chain and by_id[parent]['project_id'] == r['project_id'],
                    'invalid supersession')
            chain.add(parent)
            if by_id[parent]['lesson']['state'] != 'confirmed signature':
                seen.add(parent)
            parent = by_id[parent]['lesson'].get('supersedes_record_id')
    for key, r in by_id.items():
        lesson = r['lesson']
        if key in seen or lesson['state'] == 'superseded' or (scope and scope != r['project_id']):
            continue
        if query.casefold() not in json.dumps([lesson,r['feedback'],r['frontier']],ensure_ascii=False).casefold():
            continue
        root = workspace.safe_local('Private/Projects/' + workspace.valid_id(r['project_id']))
        proof = r['evidence']
        items = proof['artifact_hashes']
        # Director records use project-relative filenames. Never accept a filename outside this project.
        current = set()
        for a in items:
            path = root/a['path']
            require(path.resolve() == path and path.is_relative_to(root), 'unsafe learning evidence')
            if path.is_file() and workspace.sha256(path) == a['sha256']:
                current.add(a['path'])
        fresh = bool(items and len(current) == len(items) and proof.get('revision_path') in current)
        review = bool(fresh and proof.get('actual_visual_review_path') in current and
                      words(proof.get('reviewer_identity')) and proof.get('independent_review_verified') is True)
        # A record cannot confer signature status on itself. Consult the external decision log.
        state = 'verify in creative decisions' if lesson['state'] == 'confirmed signature' else lesson['state']
        results.append(dict(record=key, project=r['project_id'], state=state,
                            evidence='current' if fresh else 'stale or missing', recorded_review=review,
                            feedback_scope=r['feedback'].get('artist_feedback_scope'),
                            artist_decision=r['feedback'].get('artist_decision'),
                            director_reading=lesson['claim'], limits=lesson['when_not_to_use'],
                            caution=r['feedback'].get('what_failed'), worked=r['feedback'].get('what_worked'),
                            next_question=r['frontier']['next_artistic_question'], grants_permission=False))
    for note in legacy:
        if scope and note.get('project_id') != scope:
            continue
        # Older learn.py notes describe one shot and often lack hashes.
        if query.casefold() in json.dumps([note['about'], note['our_reading'], note['shot']]).casefold():
            results.append(dict(record=note['shot'], state='historical '+note['verdict'],
                                feedback_scope=note.get('scope') or 'shot only',
                                director_reading=note['our_reading'], grants_permission=False))
    return results


def retrieve(query, project=None):
    import learn
    root = workspace.safe_local('Private/Projects')
    records = []
    for p in sorted(root.glob('*/00_Admin/DirectorRoom/*/Learning/*.json'), reverse=True):
        if p.name.startswith('.'):
            continue
        require(p.resolve() == p, 'redirected lesson')
        r = read(p)
        require(p.relative_to(root).parts[0] == r['project_id'], 'foreign learning record')
        records.append(r)
    return memory(records, query, project, learn.records())


def frontier(path):
    """Append a private proposal or an outcome with evidence. Never mutate director feedback."""
    from datetime import datetime, timezone
    p = Path(path).resolve(strict=True)
    r = read(p)
    project = workspace.valid_id(r['project_id'])
    run = workspace.valid_id(r['run_id'])
    root = workspace.safe_local(f'Private/Projects/{project}/00_Admin/DirectorRoom/{run}')
    require(p.is_relative_to(root), 'frontier must be in the registered run')
    name = workspace.valid_id(r['id'])
    out = workspace.safe_local(f'Private/Projects/{project}/00_Admin/DirectorRoom/{run}/Frontiers')
    require(r['phase'] in ('propose','failed','observed'), 'invalid phase')
    if r['phase'] == 'propose':
        for k in ('question','advance','minimum_proof','risk','stop','rollback','budget','prior_lesson'):
            require(words(r.get(k)), 'missing '+k)
        require(r['lens'] in LENSES, 'unknown lens')
        suffix = 'proposal'
    else:
        prev = out/(name+'-proposal.json')
        require(prev.is_file() and prev.resolve() == prev and workspace.sha256(prev) == r['proposal_sha256'],
                'missing or changed experiment')
        artifact = workspace.safe_local(r['evidence'])
        require(artifact.is_relative_to(workspace.safe_local('Private/Projects/'+project))
                and workspace.sha256(artifact) == r['sha256'] and words(r['observed'], r['lesson'], r['next_question']),
                'missing observation, lesson or evidence')
        suffix = 'outcome'
    out.mkdir(exist_ok=True)
    dest = out/(name+'-'+suffix+'.json')
    with dest.open('x') as f:
        json.dump(dict(experiment=r, at=datetime.now(timezone.utc).isoformat(),
                       decision='no approval granted'), f, indent=2, allow_nan=False)
    return dict(record=dest.name, sha256=workspace.sha256(dest), approved=False)
