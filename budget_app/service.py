"""애플리케이션 구성. 모든 기능이 같은 저장소를 사용한다."""
from pathlib import Path

from .backup import backup
from .csv_io import CsvExchange
from .services.budgets import Budgets
from .services.categories import Categories
from .services.recurring import Recurring
from .services.reports import MonthlyReport, summarize
from .services.transactions import Transactions
from .storage import Store


class Ledger:
    def __init__(self, store: Store):
        self._store = store
        self.categories = Categories(store)
        self.budgets = Budgets(store)
        self.transactions = Transactions(store, self.categories)
        self.recurring = Recurring(store, self.transactions)
        self.csv = CsvExchange(self.transactions, store.root)

    def summary(self, period: str, top: int) -> MonthlyReport:
        return summarize(self.transactions.search(), period, top, self.budgets.get(period))

    def backup(self) -> Path:
        return backup(self._store)
