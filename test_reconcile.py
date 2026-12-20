import unittest
from decimal import Decimal
from reconcile import Batch, Transaction, reconcile


def batch(amount='10.00', currency='CAD', key='A', duplicates=None):
    row = Transaction(key, '2026-11-01', 'AC001', currency,
                      Decimal(amount), 'ACH', 'EAST')
    return Batch({key: row}, duplicates or [], 1 + len(duplicates or []))


class ReconciliationTests(unittest.TestCase):
    def test_match(self):
        self.assertEqual(reconcile(batch(), batch()), [])

    def test_small_amount_difference(self):
        self.assertEqual([i['kind'] for i in reconcile(batch(), batch('10.01'))], ['amount'])

    def test_missing(self):
        self.assertEqual([i['kind'] for i in reconcile(batch(), Batch({}, [], 0))], ['missing'])

    def test_currency(self):
        self.assertEqual([i['kind'] for i in reconcile(batch(), batch(currency='USD'))], ['currency'])

    def test_unexpected(self):
        self.assertEqual([i['kind'] for i in reconcile(Batch({}, [], 0), batch())], ['unexpected'])

    def test_duplicate(self):
        self.assertEqual([i['kind'] for i in reconcile(batch(), batch(duplicates=['A']))], ['duplicate'])
