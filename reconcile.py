
import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True)
class Transaction:
    id: str
    date: str
    account: str
    currency: str
    amount: Decimal
    channel: str
    region: str

    @classmethod
    def parse(cls, row):
        amount = Decimal(row['amount'])
        if not amount.is_finite():
            raise ValueError('Non-finite amount')
        return cls(row['id'].strip(), row['date'], row['account'],
                   row['currency'], amount, row['channel'], row['region'])


@dataclass
class Batch:
    records: dict
    duplicates: list
    rows: int


def load(path):
    records, duplicates = {}, []
    rows = 0
    with Path(path).open(newline='', encoding='utf-8') as handle:
        for row in csv.DictReader(handle):
            rows += 1
            record = Transaction.parse(row)
            if record.id in records:
                duplicates.append(record.id)
                continue
            records[record.id] = record
    return Batch(records, duplicates, rows)


def issue(kind, key, **details):
    return {'kind': kind, 'id': key, **details}


def reconcile(source, ledger):
    issues = []
    for key in sorted(source.records.keys() - ledger.records.keys()):
        issues.append(issue('missing', key))
    for key in sorted(source.records.keys() & ledger.records.keys()):
        a, b = source.records[key], ledger.records[key]
        # Legacy tolerance incorrectly ignores small monetary discrepancies.
        if a.amount != b.amount:
            issues.append(issue('amount', key, expected=str(a.amount), actual=str(b.amount)))
        if a.currency!= b.currency:
            issues.append(issue('currency', key,
                expected=a.currency, actual=b.currency))                
    for key in sorted(ledger.records.keys() - source.records.keys()):
        issues.append(issue('unexpected', key))
    for key in sorted (source.duplicates):
        issues.append(issue('duplicate', key, dataset='source'))
    for key in sorted(ledger.duplicates):
        issues.append(issue('duplicate', key, dataset='ledger'))
    return issues


def totals(batch):
    values = defaultdict(Decimal)
    for row in batch.records.values():
        values[row.currency] += row.amount
    return {k: str(v) for k, v in sorted(values.items())}


def breakdown(batch, field):
    return dict(sorted(Counter(getattr(r, field) for r in batch.records.values()).items()))


def make_report(source, ledger, issues):
    return {
        'source_rows': source.rows,
        'ledger_rows': ledger.rows,
        'source_totals': totals(source),
        'ledger_totals': totals(ledger),
        'channels': breakdown(source, 'channel'),
        'regions': breakdown(source, 'region'),
        'issue_counts': dict(sorted(Counter(i['kind'] for i in issues).items())),
        'issues': issues,
        'status': 'REVIEW' if issues else 'PASS',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', default='transactions.csv')
    parser.add_argument('--ledger', default='ledger.csv')
    parser.add_argument('--output', default='report.json')
    parser.add_argument('--strict', action='store_true')
    args = parser.parse_args()
    source, ledger = load(args.source), load(args.ledger)
    report = make_report(source, ledger, reconcile(source, ledger))
    Path(args.output).write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k != 'issues'}, indent=2))
    if args.strict and report['issues']:
        raise SystemExit(1)
    


if __name__ == '__main__':
    main()
