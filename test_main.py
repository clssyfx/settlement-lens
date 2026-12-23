import sqlite3
import unittest
from main import reconcile, sample


class SettlementTests(unittest.TestCase):
    orders = [('A', 'Card', 1000, 20)]

    def test_fee(self):
        self.assertEqual(reconcile(self.orders, [('A', 980)])[0]['status'], 'Matched')

    def test_variance(self):
        for amount, label in [(979, 'Short'), (981, 'Excess')]:
            row = reconcile(self.orders, [('A', amount)])[0]
            self.assertEqual((row['status'], row['delta']), (label, amount-980))

    def test_unpaired(self):
        rows = reconcile(self.orders, [('B', 980)])
        self.assertEqual({r['status']: r['delta'] for r in rows}, {'Missing': -980, 'Unlinked': 980})

    def test_split(self):
        row = reconcile(self.orders, [('A', 480), ('A', 500)])[0]
        self.assertEqual((row['status'], row['delta']), ('Multiple credits', 0))

    def test_duplicate_order(self):
        with self.assertRaises(sqlite3.IntegrityError):
            reconcile(self.orders * 2, [])

    def test_batch(self):
        orders, bank = sample()
        rows = reconcile(orders, bank)
        self.assertEqual(sum(r['delta'] for r in rows),
                         sum(v for _, v in bank) - sum(g-f for _, _, g, f in orders))
        self.assertEqual(len(rows), len({r['id'] for r in rows}))
