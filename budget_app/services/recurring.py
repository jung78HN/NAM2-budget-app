"""반복 규칙의 수명 주기와 월별 중복 방지."""
import calendar
from uuid import uuid4

from ..models import Rule, Transaction
from ..storage import Store
from ..validation import month
from .transactions import Transactions, key


class Recurring:
    def __init__(self, store: Store, transactions: Transactions):
        self.db = store
        self.transactions = transactions

    def rules(self) -> list[Rule]:
        return list(self.db.rules())

    def remove(self, uid: str) -> None:
        rules = self.rules()
        remaining = [r for r in rules if r["id"] != uid]
        if len(remaining) == len(rules):
            raise ValueError("없는 규칙입니다. repeat list를 확인하세요.")
        self.db.save_rules(remaining)

    def register(self, number: int, fields: dict[str, str]) -> str:
        if not 1 <= number <= 31:
            raise ValueError("반복일은 1~31입니다.")
        t = Transaction.create(dict(fields, date="2000-01-01"), self.transactions.categories.names)
        rule = Rule(id="R-" + uuid4().hex, day=number, type=t.type, category=t.category,
                    amount=str(t.amount), memo=t.memo, tags=",".join(t.tags))
        self.db.save_rules([*self.rules(), rule])
        return rule["id"]

    def generate(self, period: str) -> int:
        last = calendar.monthrange(*map(int, month(period).split("-")))[1]
        pending = {r["id"] + "/" + period: r for r in self.rules()}
        for token in self.transactions.generated(set(pending)):
            del pending[token]
        names = self.transactions.categories.names
        batch = []
        for token, rule in pending.items():
            when = f"{period}-{min(last, rule['day']):02d}"
            fields = {
                "date": when, "type": rule["type"], "category": rule["category"],
                "amount": rule["amount"], "memo": rule["memo"], "tags": rule["tags"],
            }
            batch.append(Transaction.create(fields, names, token))
        if batch:
            self.transactions.insert_sorted(sorted(batch, key=key, reverse=True), len(batch))
        return len(batch)
