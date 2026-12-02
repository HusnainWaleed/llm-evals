"""Compare two saved prediction runs against the same cases."""

import argparse
import json
from pathlib import Path

from src.evaluate import evaluate, load_jsonl


def compare(cases, baseline, candidate):
    baseline_report = evaluate(cases, baseline)
    candidate_report = evaluate(cases, candidate)
    results = []
    regressions = []
    improvements = []
    for before, after in zip(baseline_report['cases'], candidate_report['cases'], strict=True):
        case_id = before['id']
        if before['passed'] and not after['passed']:
            change = 'regression'
            regressions.append(case_id)
        elif after['passed'] and not before['passed']:
            change = 'improvement'
            improvements.append(case_id)
        else:
            change = 'unchanged'
        results.append({
            'id': case_id,
            'change': change,
            'baseline': {'passed': before['passed'], 'checks': before['checks']},
            'candidate': {'passed': after['passed'], 'checks': after['checks']},
        })

    baseline_rate = baseline_report['pass_rate']
    candidate_rate = candidate_report['pass_rate']
    return {
        'total': len(results),
        'baseline_pass_rate': baseline_rate,
        'candidate_pass_rate': candidate_rate,
        'pass_rate_delta': (candidate_report['passed'] - baseline_report['passed']) / len(results),
        'regressions': regressions,
        'improvements': improvements,
        'cases': results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', type=Path)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    try:
        report = compare(load_jsonl(args.cases), load_jsonl(args.baseline), load_jsonl(args.candidate))
    except (ValueError, KeyError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    return int(bool(report['regressions']))


if __name__ == '__main__':
    raise SystemExit(main())
