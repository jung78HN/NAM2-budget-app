"""월별 예산의 조회와 저장."""
from ..storage import Store
from ..validation import month, positive


class Budgets:
    def __init__(self, store: Store):
        self.db = store

    def get(self, period: str) -> int | None:
        return self.db.budgets().get(month(period))

    def set(self, period: str, amount: int) -> None:
        values = self.db.budgets()
        values[month(period)] = positive(amount)
        self.db.save_budgets(values)
