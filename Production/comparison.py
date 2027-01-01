"""Private benchmark A/B review. See verification/COMPARISON.md for evidence and limits."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
import json
from pathlib import Path
import secrets

import av
import benchmarks
import director_gate as gate
import workspace

LABELS = ('A', 'B')
ROLES = ('champion', 'candidate')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def load(path):
    data = json.loads(Path(path).read_text(encoding='utf8'))
    require(isinstance(data, dict), 'Expected a JSON object')
    return data


def save(path, obj):
    require(path.resolve() == path, 'Refusing a redirected output')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as f:
        json.dump(obj, f, indent=2, allow_nan=False)
    return obj


def digest(obj):
    return benchmarks.digest(obj)


def now():
    return datetime.now(timezone.utc).isoformat()


def text(obj, *keys):
    for k in keys:
        require(isinstance(obj.get(k), str) and obj[k].strip(), 'Missing ' + k)


def scores(s):
    require(isinstance(s, dict) and set(s) == set(gate.CRITERIA)
            and all(type(x) is int and 0 <= x <= 4 for x in s.values()), 'Expected ten integer scores 0–4')
    return sum(s.values()) >= 34 and min(s.values()) >= 3


# Shared cases are diagnostic anchors, never artistic data.
ANCHORS = {
    'The matte cuts through the lips on the word.': ('performance', 1, True),
    'Type is legible but pasted over the move without receiving its light.': ('typography', 2, False),
    'A motivated change tracks a gesture and lands cleanly, with familiar staging.': ('motion_transition', 3, False)
}


def blank_calibration():
    return dict(reviewer_id=None, run_id=None,
                answers={cue: dict(category=None, score=None, stop=None) for cue in ANCHORS})


def blank_review(ticket):
    card = dict(scores=dict.fromkeys(gate.CRITERIA), hard_stops_passed=dict.fromkeys(gate.HARD_STOPS),
                full_motion_audio=None, frame=None, observation=None, defects=[])
    return dict(reviewer_id=None, run_id=None, ticket_sha256=digest(ticket), calibration=blank_calibration(),
                preference=None, reason=None, trade_off=None, date=None, A=card, B=card)


def calibrate(row):
    text(row, 'reviewer_id', 'run_id')
    verdicts = row['answers']
    misses = []
    for cue, (category, value, stop) in ANCHORS.items():
        v = verdicts.get(cue, {})
        if (v.get('category') != category or type(v.get('score')) is not int
                or v['score'] != value or v.get('stop') is not stop):
            misses.append(cue)
    return {'passed': not misses, 'revisit': misses, 'calibration_sha256': digest(row)}


def render_path(entry):
    path = workspace.safe_local(entry['path'])
    require(entry['path'].startswith('Private/Projects/'), 'Keep motion files in a private project')
    return path


def motion(path, binding):
    fmt = binding['format']
    v, a, f = av.probe(path)
    require(v and a and f['nb_streams'] == 2 and (v['width'], v['height']) == (fmt['width'], fmt['height'])
            and Fraction(v['avg_frame_rate']) == Fraction(fmt['fps']), 'Unmatched streams, size or rate')
    require(av.clock(path) == av.clock(binding['source']), 'Source frame clock differs')
    faults = av.picture(path, fmt['frames'])
    require(not faults, f'Picture check failed: {faults}')
    sound = av.sound_report(path, binding['source'], 0, need_exact=True)
    require(sound['mode'] == 'exact' and not sound['faults'], 'Sound check failed')
    decoded = av.call(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', path, '-map', '0:v:0',
                       '-fps_mode', 'passthrough', '-f', 'hash', '-hash', 'sha256', '-'], text=True)
    require(decoded.returncode == 0 and decoded.stdout.startswith('SHA256='), 'Cannot fingerprint picture')
    return {'sha256': sound['master_sha256'], 'sound': sound, 'frames': fmt['frames'],
            'decoded': decoded.stdout.strip()}


def history(b):
    return benchmarks.home() / 'champions' / workspace.valid_id(b['benchmark_id']) / b['source_sha256']


def latest(b):
    p = history(b)
    records = sorted(p.glob('[0-9]*.json'))
    item = None
    for n, record in enumerate(records, 1):
        prev = item and digest(item)
        item = load(record)
        require(record.name == f'{n:06}.json' and item['previous'] == prev, 'Broken champion history')
        verify(item['champion'])
        require(item['decision']['sha256'] == item['champion']['sha256'], 'Stale champion receipt')
    return len(records), item


def verify(entry):
    require(workspace.sha256(render_path(entry)) == entry['sha256'], 'Changed render')


def plan(b, proposal):
    text(proposal, 'hypothesis', 'target', 'run_id')
    require(proposal['target'] in gate.CRITERIA, 'Choose one rubric criterion')
    for role in ROLES:
        text(proposal[role], 'path', 'builder_id', 'builder_run_id', 'version')
        require(all(gate.who(proposal[role][k]) for k in ('builder_id', 'builder_run_id')), 'Invalid builder IDs')
    require(proposal['hypothesis'] == b['hypothesis'] and proposal['run_id'] == b['run_id']
            and proposal['candidate']['builder_id'] == b['maker'], 'Plan diverges from benchmark binding')
    if b['split'] == 'holdout':
        require(proposal.get('implementation_sha256') == b['snapshot_sha256'], 'Frozen implementation required')
    first = proposal['champion']
    candidate = render_path(proposal['candidate'])
    require(render_path(first) != candidate and first['version'] != proposal['candidate']['version'],
            'Distinct version paths required')
    require(not candidate.exists() and not candidate.is_symlink(), 'Register before rendering a new file')
    generation, prev = latest(b)
    if prev:
        require(first == prev['champion'], 'Use the current verified champion')
    verify(first)
    motion(render_path(first), b)
    folder = run_dir(proposal['run_id'])
    folder.mkdir(parents=True, exist_ok=False)
    data = {'created': now(), 'binding': b['binding_sha256'], 'generation': generation, 'proposal': proposal}
    if b['split'] == 'holdout':
        save(benchmarks.home() / 'used' / (b['source_sha256'] + '.json'), data)
    save(folder / 'plan.json', data)
    save(receipt(folder, 'plan'), {'plan_sha256': digest(data)})
    return {'run_id': folder.name, 'plan_sha256': digest(data),
            'versus': 'verified champion' if generation else 'unapproved baseline'}


def run_dir(run):
    path = benchmarks.home() / 'comparisons' / workspace.valid_id(run)
    require(path.resolve() == path, 'Refusing redirected comparisons folder')
    return path


def receipt(root, stage):
    return benchmarks.home() / 'receipts' / workspace.valid_id(root.name) / (stage + '.json')


def check_plan(root, record):
    require(load(receipt(root, 'plan')) == {'plan_sha256': digest(record)}
            and load(root / 'plan.json') == record, 'Changed plan receipt or proposal')


def blind(b, root, record):
    check_plan(root, record)
    order = list(ROLES)
    secrets.SystemRandom().shuffle(order)
    dest = root / 'screening'
    dest.mkdir()
    key, labels = {}, {}
    for label, role in zip(LABELS, order):
        entry = record['proposal'][role]
        p = render_path(entry)
        measured = motion(p, b)
        if role == 'champion':
            verify(entry)
        out = dest / (label + '.mov')
        cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-n', '-i', p, '-map', '0:v:0', '-map', '0:a:0',
               '-map_metadata', '-1', '-map_metadata:s', '-1', '-map_chapters', '-1', '-c', 'copy', out]
        require(av.call(cmd).returncode == 0, 'Cannot create anonymous lossless remux')
        checked = motion(out, b)
        require(checked['decoded'] == measured['decoded'], 'Review copy no longer matches the measured picture')
        labels[label] = checked['sha256']
        key[role] = {'label': label, 'screen_sha256': labels[label], 'measurements': measured,
                     'render': {**entry, 'sha256': measured['sha256']}}
    require(len({k['measurements']['decoded'] for k in key.values()}) == 2, 'Identical decoded pictures')
    require(len(set(labels.values())) == 2, 'Duplicate screening hashes')
    # Keep salt and assignments with the custodian. The ticket commits to both before review.
    private = {'pair': key, 'plan': digest(record), 'created': now(), 'salt': secrets.token_hex(32)}
    ticket = {'labels': labels, 'format': b['format'], 'session': secrets.token_hex(16),
              'commitment': digest(private)}
    save(dest / 'ticket.json', ticket)
    save(dest / 'blank-review.json', blank_review(ticket))
    save(root / 'key.json', {**private, 'ticket': ticket})
    save(receipt(root, 'screening'), {'ticket_sha256': digest(ticket)})
    return {'ticket_sha256': digest(ticket), 'folder': 'screening'}


def inspect_pair(root, record):
    check_plan(root, record)
    key = load(root / 'key.json')
    require(key['plan'] == digest(record), 'Changed plan')
    ticket = load(root / 'screening/ticket.json')
    require(ticket == key['ticket'] and load(receipt(root, 'screening')) == {'ticket_sha256': digest(ticket)},
            'Changed ticket')
    require(ticket['commitment'] == digest({k: v for k, v in key.items() if k != 'ticket'})
            and set(key['pair']) == set(ROLES) and set(ticket['labels']) == set(LABELS)
            and len(set(ticket['labels'].values())) == 2
            and {item['label'] for item in key['pair'].values()} == set(LABELS), 'Invalid role mapping')
    for role in ROLES:
        item = key['pair'][role]
        entry = record['proposal'][role]
        require({**entry, 'sha256': item['measurements']['sha256']} == item['render']
                and (role != 'champion' or entry == item['render']), 'Render changed after planning')
        verify(item['render'])
        label = item['label']
        require(label in LABELS and ticket['labels'][label] == item['screen_sha256']
                == workspace.sha256(root / 'screening' / (label + '.mov')),
                'Changed screening')
    return key


def assess(key, goal, reviews):
    ticket = key['ticket']
    pair = key['pair']
    ids = {gate.who(i['render'][k]) for i in pair.values() for k in ('builder_id', 'builder_run_id')}
    results = []
    require(len(reviews) in (2, 3), 'Need two reviewers and optionally one adjudicator')
    for n, r in enumerate(reviews):
        text(r, 'reviewer_id', 'run_id', 'trade_off', 'reason')
        for field in ('reviewer_id', 'run_id'):
            token = gate.who(r[field])
            require(token and token not in ids, 'Distinct independent reviewer and run required')
            ids.add(token)
        cal = r['calibration']
        require(cal['reviewer_id'] == r['reviewer_id'] and calibrate(cal)['passed'], 'Recalibrate reviewer')
        require(gate.who(cal['run_id']) and gate.who(cal['run_id']) not in ids, 'Separate calibration run required')
        ids.add(gate.who(cal['run_id']))
        date = gate.when(r.get('date'))
        require(date and gate.when(key.get('created')) and date >= gate.when(key['created']), 'Review must follow screening')
        if n == 2:
            require(r['resolves'] == digest(reviews[:2]) and date >= max(gate.when(x['date']) for x in reviews[:2]),
                    'Adjudication must address these exact reviews')
        require(r['ticket_sha256'] == digest(ticket) and r['preference'] in ('A', 'B', 'tie'), 'Wrong ticket or vote')
        cards = {}
        for role, item in pair.items():
            card = r[item['label']]
            text(card, 'observation')
            valid = scores(card['scores'])
            require(card['full_motion_audio'] is True and type(card['frame']) is int
                    and 0 <= card['frame'] < ticket['format']['frames'], 'Watch both with sound and cite real frames')
            defects = card['defects']
            require(isinstance(defects, list) and (defects or min(card['scores'].values()) == 4), 'List defects')
            for defect in defects:
                text(defect, 'seen', 'fix')
                require(type(defect['frame']) is int and 0 <= defect['frame'] < ticket['format']['frames']
                        and type(defect['critical']) is bool, 'Defect needs frame and criticality')
            passed = card['hard_stops_passed']
            require(all(type(passed.get(k)) is bool for k in gate.HARD_STOPS), 'Address all hard stops')
            cards[role] = (card['scores'], valid and all(passed[k] for k in gate.HARD_STOPS)
                           and not any(d['critical'] for d in defects))
        delta = {k: cards['candidate'][0][k] - cards['champion'][0][k] for k in gate.CRITERIA}
        results.append({'pass': cards['candidate'][1], 'preferred': r['preference'] == pair['candidate']['label'],
                        'delta': delta, 'regressions': [k for k in delta if delta[k] < 0]})
    disagreement = reviews[0]['preference'] != reviews[1]['preference'] or any(
        abs(reviews[0][label]['scores'][k] - reviews[1][label]['scores'][k]) >= 2
        for k in gate.CRITERIA for label in LABELS)
    disagreement |= (results[0]['delta'][goal] > 0) != (results[1]['delta'][goal] > 0)
    disagreement |= results[0]['regressions'] != results[1]['regressions']
    require(len(reviews) == 2 or disagreement, 'No material disagreement')
    voters = results[2:] if disagreement else results
    state = 'eligible'
    if not all(row['pass'] for row in results):
        state = 'rejected'
    elif disagreement and not voters:
        state = 'adjudicate'
    elif not all(row['preferred'] and row['delta'][goal] > 0 for row in voters):
        state = 'retain'
    return {'state': state, 'disagreement': disagreement, 'results': results, 'resolves': digest(reviews[:2])}


def promote(b, root, record, key, report, decision):
    candidate = key['pair']['candidate']['render']
    require(report['key_sha256'] == digest(key) and decision['assessment_sha256'] == digest(report),
            'Changed screening or assessment')
    result = assess(key, record['proposal']['target'], report['reviews'])
    require(result == report['assessment'] and result['state'] == 'eligible', 'Candidate has not earned promotion')
    text(decision, 'said', 'artist_decision_id')
    date = gate.when(decision['date'])
    require(gate.when(report.get('date')) and all(gate.when(report['date']) >= gate.when(r['date'])
                                                     for r in report['reviews']), 'Invalid assessment date')
    require(decision.get('artist') == 'IAMAURA', 'Only an IAMAURA decision is eligible')
    require(decision['scope'] == 'benchmark' and decision['decision'] == 'approved'
            and decision['sha256'] == candidate['sha256'] and date and date >= gate.when(report['date']),
            'Need later artist approval for this exact benchmark')
    require(all(decision['gates'].get(f'G{i}') is True for i in range(7)), 'Missing G0–G6 evidence')
    from evolution import ledger
    coverage = load(benchmarks.local(decision['ledger']))
    require(digest(coverage) == decision['ledger_sha256']
            and coverage['artifact_sha256'] == candidate['sha256']
            and ledger(coverage)['frames'] == b['format']['frames'], 'Missing exact frame coverage')
    packet = load(benchmarks.local(decision['motion_packet']))
    dates = []
    require(digest(packet) == decision['packet_sha256'] and packet['stage'] == 'motion'
            and not gate.validate(packet, dates=dates) and dates and date >= max(dates),
            'Need a valid director motion packet preceding the decision')
    require(any(s['motion_proof']['path'] == candidate['path'] and s['motion_proof']['sha256'] == candidate['sha256'] and s['builder_id'] == candidate['builder_id']
                and s['builder_run_id'] == candidate['builder_run_id'] for s in packet['shots']), 'Unrelated shot')
    generation, old = latest(b)
    require(generation == record['generation'], 'Champion changed after planning')
    item = {'champion': candidate, 'previous': old and digest(old), 'run_id': root.name,
            'plan': record, 'assessment': report, 'decision': decision}
    save(history(b) / f'{generation + 1:06}.json', item)
    return {'state': 'benchmark only', 'generation': generation + 1, 'champion': candidate}


def run(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    sub.add_parser('calibrate').add_argument('input', type=Path, nargs='?', help='Omit for a blank answer sheet')
    steps = sub.add_parser('compare').add_subparsers(dest='step', required=True)
    for verb in ('plan', 'blind', 'assess', 'promote'):
        action = (sub if verb == 'promote' else steps).add_parser(verb)
        action.add_argument('binding', type=Path)
        if verb == 'plan':
            action.add_argument('plan', type=Path)
        else:
            action.add_argument('run_id')
        if verb == 'assess':
            action.add_argument('reviews', nargs=2, type=Path)
            action.add_argument('--judge', type=Path)
        if verb == 'promote':
            action.add_argument('decision', type=Path)
    args = parser.parse_args(argv)
    if args.cmd == 'calibrate':
        return calibrate(load(args.input)) if args.input else blank_calibration()
    b = benchmarks.verify_binding(args.binding)
    if args.cmd == 'compare' and args.step == 'plan':
        return plan(b, load(args.plan))
    root = run_dir(args.run_id)
    record = load(root / 'plan.json')
    require(b['run_id'] == args.run_id == record['proposal']['run_id']
            and record['binding'] == b['binding_sha256'], 'Different control binding')
    if b['split'] == 'holdout':
        require(load(benchmarks.home() / 'used' / (b['source_sha256'] + '.json')) == record, 'Holdout lock changed')
    if args.cmd == 'compare' and args.step == 'blind':
        return blind(b, root, record)
    key = inspect_pair(root, record)
    if args.cmd == 'promote':
        return promote(b, root, record, key, load(root / 'assessment.json'), load(args.decision))
    require(not (root / 'assessment.json').exists(), 'Assessment frozen. Use a new run.')
    reviews = [load(p) for p in args.reviews]
    if args.judge:
        initial = load(root / 'dispute.json')
        require(initial['reviews'] == reviews and initial['key_sha256'] == digest(key), 'Changed original dispute')
        reviews.append(load(args.judge))
    else:
        require(not (root / 'dispute.json').exists(), 'Adjudicate this dispute')
    result = assess(key, record['proposal']['target'], reviews)
    report = dict(reviews=reviews, assessment=result, key_sha256=digest(key), date=now())
    save(root / ('dispute.json' if result['state'] == 'adjudicate' else 'assessment.json'), report)
    return {**result, 'assessment_sha256': digest(report), 'candidate_sha256': key['pair']['candidate']['render']['sha256']}


def main(argv=None):
    try:
        data = run(argv)
    except (KeyError, AttributeError, IndexError, ZeroDivisionError, TypeError) as exc:
        raise ValueError(f'Incomplete or invalid comparison record ({exc})') from exc
    print(json.dumps(data, indent=2))
    return int(data.get('passed') is False or data.get('state') in ('rejected', 'retain', 'adjudicate'))
