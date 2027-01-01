"""월별 집계. 파일과 콘솔에 의존하지 않는다."""
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

from ..models import Transaction
from ..validation import month, positive


@dataclass(frozen=True)
class MonthlyReport:
    period: str
    income: int
    spent: int
    budget: int | None
    top: int
    ranking: tuple[tuple[str, int], ...]

    @property
    def balance(self) -> int:
        return self.income - self.spent

    @property
    def usage(self) -> float | None:
        return self.spent / self.budget if self.budget is not None else None

    @property
    def excess(self) -> int:
        return max(0, self.spent - self.budget) if self.budget is not None else 0


def summarize(items: Iterable[Transaction], period: str, top: int, budget: int | None) -> MonthlyReport:
    month(period)
    positive(top)
    if budget is not None:
        positive(budget)
    income = 0
    expenses: Counter[str] = Counter()
    for t in items:
        if not t.date.startswith(period):
            continue
        if t.type == "income":
            income += t.amount
        else:
            expenses[t.category] += t.amount
    return MonthlyReport(period, income, sum(expenses.values()), budget, top,
                         tuple(expenses.most_common(top)))
