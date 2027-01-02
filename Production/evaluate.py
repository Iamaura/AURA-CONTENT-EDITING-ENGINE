#!/usr/bin/env python3
"""Evaluation commands. Run with --help or see verification/EVALUATION.md. Outputs may be private."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import evolution as ev
import workspace


def main(argv):
    if argv and argv[0] == 'study':
        import creative_evaluation
        return creative_evaluation.main(argv[1:])
    if argv and argv[0] == 'qualify':
        import qualify
        return qualify.main(argv[1:])
    if argv and argv[0] == 'benchmark':
        import benchmarks
        return benchmarks.main(argv[1:])
    if argv and argv[0] in ('compare','calibrate','promote'):
        import comparison
        return comparison.main(argv)
    if argv[:2] == ['regression','run']:
        return subprocess.call([sys.executable, str(ev.HERE/'run_tests.py'), *argv[2:]])
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(required=True, dest='cmd', title='Also benchmark, compare, qualify, calibrate, promote, study')
    for name in ['gap-scan', 'evolve']:
        s.add_parser(name).add_argument('evidence', nargs='+', type=Path)
    ss = s.add_parser('regression').add_subparsers(dest='mode', required=True)
    ss.add_parser('run')
    ss.add_parser('diff').add_argument('reports', nargs=2)
    ss.add_parser('ledger').add_argument('plan')
    s.add_parser('curriculum').add_argument('lens', choices=ev.LENSES)
    f = s.add_parser('frontier').add_subparsers(dest='mode', required=True)
    f.add_parser('record').add_argument('experiment')
    m = f.add_parser('recall')
    m.add_argument('query')
    m.add_argument('--project')
    a = p.parse_args(argv)
    if a.cmd in ('gap-scan','evolve'):
        inputs = [(workspace.sha256(path), ev.read(path)) for path in a.evidence]
        obj = ev.gaps(inputs) if a.cmd == 'gap-scan' else ev.evolve(inputs)
    elif a.cmd == 'regression':
        obj = ev.ledger(ev.read(a.plan)) if a.mode == 'ledger' else ev.regression(*map(ev.read, a.reports))
    elif a.cmd == 'frontier':
        obj = ev.retrieve(a.query,a.project) if a.mode == 'recall' else ev.frontier(a.experiment)
    else:
        obj = ev.curriculum(a.lens)
    print(json.dumps(obj, indent=2, ensure_ascii=False))
    return int(isinstance(obj, dict) and obj.get('status') in ('fail','blocked'))


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, TypeError, KeyError, IndexError, AttributeError, RuntimeError, ValueError,
            ZeroDivisionError, subprocess.SubprocessError) as error:
        print('Evaluation stopped:', error, file=sys.stderr)
        sys.exit(2)
