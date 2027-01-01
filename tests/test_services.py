"""콘솔 없이 개별 기능의 계산과 저장 규칙을 검증한다."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from budget_app.bulk import import_sorted
from budget_app.models import Transaction
from budget_app.service import Ledger
from budget_app.services.reports import summarize
from budget_app.storage import Store


def entry(uid: str, amount: int, category: str, date: str = "2027-01-01") -> Transaction:
    kind = "income" if category == "salary" else "expense"
    return Transaction(date, kind, category, amount, "", [], uid)


class ReportTests(unittest.TestCase):
    def test_top_does_not_limit_total(self):
        rows = iter([entry("a", 70000, "salary"), entry("b", 3000, "food"),
                     entry("c", 5000, "rent"), entry("d", 3000, "food"),
                     entry("e", 8000, "food", "2027-02-01")])
        result = summarize(rows, "2027-01", 1, 10000)
        self.assertEqual(result.ranking, (("food", 6000),))
        self.assertEqual(result.balance, 59000)
        self.assertEqual(result.excess, 1000)
        self.assertAlmostEqual(result.usage, 1.1)

    def test_empty_without_budget(self):
        report = summarize([], "2027-01", 3, None)
        self.assertIsNone(report.usage)
        self.assertEqual((report.balance, report.excess, report.ranking), (0, 0, ()))


class ServiceTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.store = Store(self.root)
        self.book = Ledger(self.store)
        self.fields = dict(type="expense", amount="5000", category="food", date="2027-01-01")

    def test_identity_is_immutable(self):
        tx = self.book.transactions
        uid = tx.add(self.fields)
        for field in ("id", "rule"):
            with self.assertRaises(ValueError):
                tx.update(uid, {field: "changed"})
        self.assertEqual(next(tx.latest(1)).id, uid)

    def test_rule_removal_keeps_history(self):
        rules = self.book.recurring
        uid = rules.register(31, self.fields)
        self.assertEqual(rules.generate("2027-02"), 1)
        rules.remove(uid)
        self.assertEqual(rules.generate("2027-03"), 0)
        self.assertEqual(next(self.book.transactions.latest(1)).date, "2027-02-28")
        with self.assertRaises(ValueError):
            self.book.categories.change("remove", "food")

    def test_failed_write_does_not_change_active_budget(self):
        self.book.budgets.set("2027-01", 100000)
        with patch.object(self.store, "save_budgets", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.book.budgets.set("2027-01", 1)
        self.assertEqual(self.book.budgets.get("2027-01"), 100000)

    def test_same_date_order_across_batches(self):
        tx = self.book.transactions
        rows = (entry(str(i), i + 1, "food") for i in range(9))
        self.assertEqual(import_sorted(rows, tx, self.root, batch_size=2), 9)
        self.assertEqual([t.amount for t in tx.latest(9)], list(range(9, 0, -1)))

    def test_services_without_console(self):
        with patch("builtins.input", side_effect=AssertionError), patch("builtins.print", side_effect=AssertionError):
            self.book.transactions.add(self.fields)
            self.book.budgets.set("2027-01", 4000)
            result = self.book.summary("2027-01", 3)
        self.assertEqual(result.excess, 1000)
