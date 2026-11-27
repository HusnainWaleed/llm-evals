"""Evaluate saved outputs with deterministic, case-specific rubrics."""
import argparse
import json
from pathlib import Path


def load_jsonl(path):
    rows = [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines() if line.strip()]
    if not rows:
        raise ValueError('Dataset cannot be empty')
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or not row['id'].strip():
            raise ValueError('Every row needs a nonempty string id')
        if row['id'] in seen:
            raise ValueError('Duplicate id: ' + row['id'])
        seen.add(row['id'])
    return rows


def evaluate(cases, predictions):
    if not cases or not predictions:
        raise ValueError('Cases and predictions cannot be empty')
    ids = [case['id'] for case in cases]
    prediction_ids = [row['id'] for row in predictions]
    if len(set(ids)) != len(ids) or len(set(prediction_ids)) != len(prediction_ids):
        raise ValueError('Duplicate ids are not allowed')
    if set(ids) != set(prediction_ids):
        raise ValueError('Predictions must match the case ids exactly')
    lookup = {row['id']: row for row in predictions}
    results = []
    for case in cases:
        row = lookup[case['id']]
        if not isinstance(row.get('answer'), str):
            raise ValueError('Prediction answer must be a string')
        citations = row.get('citations', [])
        if not isinstance(citations, list) or any(not isinstance(c, str) for c in citations):
            raise ValueError('Citations must be a list of strings')
        expected_terms = case.get('required_terms')
        if not isinstance(expected_terms, list) or not expected_terms or any(not isinstance(t, str) or not t.strip() for t in expected_terms):
            raise ValueError('Every case needs nonempty required_terms')
        answer = row['answer'].casefold()
        checks = {'required_terms': all(term.casefold() in answer for term in expected_terms)}
        if 'expected_source' in case:
            checks['citation'] = case['expected_source'] in citations
        if 'expected_abstention' in case:
            if type(case['expected_abstention']) is not bool or type(row.get('abstained')) is not bool:
                raise ValueError('Abstention labels must be booleans')
            checks['abstention'] = row['abstained'] == case['expected_abstention']
        results.append({'id': case['id'], 'passed': all(checks.values()), 'checks': checks})
    passed = sum(row['passed'] for row in results)
    return {'total': len(results), 'passed': passed, 'pass_rate': passed / len(results), 'cases': results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', type=Path)
    parser.add_argument('predictions', type=Path)
    args = parser.parse_args()
    try:
        report = evaluate(load_jsonl(args.cases), load_jsonl(args.predictions))
    except (ValueError, KeyError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] == report['total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
