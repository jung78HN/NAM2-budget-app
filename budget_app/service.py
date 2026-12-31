"""거래 처리, 검색, 월별 집계 및 CSV 변환."""

from collections import Counter
from collections.abc import Iterator
import csv
from contextlib import closing
from dataclasses import dataclass
from heapq import merge
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from .models import InputError, RecurringRule, Transaction
from .storage import LedgerStore, atomic_output

CSV_COLUMNS = ("date", "type", "category", "amount", "memo", "tags")
REQUIRED_COLUMNS = frozenset(CSV_COLUMNS[:4])


@dataclass(frozen=True)
class TransactionFilter:
    start: str | None = None
    end: str | None = None
    month: str | None = None
    category: str | None = None
    kind: str | None = None
    keyword: str | None = None
    tag: str | None = None

    def matches(self, transaction: Transaction) -> bool:
        return (
            (self.start is None or transaction.date >= self.start)
            and (self.end is None or transaction.date <= self.end)
            and (self.month is None or transaction.date.startswith(self.month))
            and (self.category is None or transaction.category == self.category)
            and (self.kind is None or transaction.type == self.kind)
            and (self.keyword is None or self.keyword.casefold() in transaction.memo.casefold())
            and (self.tag is None or self.tag.casefold() in (tag.casefold() for tag in transaction.tags))
        )


@dataclass
class MonthlySummary:
    count: int
    income: int
    expense: int
    spending: Counter[str]
    budget: int | None


class LedgerService:
    def __init__(self, store: LedgerStore) -> None:
        self.store = store

    def search(self, filters: TransactionFilter) -> Iterator[Transaction]:
        for transaction in self.store.iter_transactions():
            if filters.matches(transaction):
                yield transaction

    def add(self, fields: dict[str, str]) -> Transaction:
        transaction = Transaction.from_fields(fields, self.store.load_categories())
        self.save_merged(iter((transaction,)))
        return transaction

    def get(self, transaction_id: str) -> Transaction:
        for transaction in self.store.iter_transactions():
            if transaction.id == transaction_id:
                return transaction
        raise InputError(f"거래 ID {transaction_id!r}가 없습니다. list에서 전체 거래 ID를 확인하세요.")

    def save_merged(self, additions: Iterator[Transaction], removed_id: str | None = None) -> None:
        existing = (item for item in self.store.iter_transactions() if item.id != removed_id)
        self.store.save_transactions(merge(existing, additions,
                                           key=lambda item: item.sort_key, reverse=True))

    def update(self, transaction_id: str, changes: dict[str, str]) -> None:
        original = self.get(transaction_id)
        fields = original.csv_row()
        fields.update(changes)
        updated = Transaction.from_fields(fields, self.store.load_categories(), transaction_id)
        self.save_merged(iter((updated,)), transaction_id)

    def delete(self, transaction_id: str) -> None:
        self.get(transaction_id)
        self.save_merged(iter(()), transaction_id)

    def add_category(self, name: str) -> None:
        names = self.store.load_categories()
        if name in names:
            raise InputError(f"{name!r} 카테고리가 이미 있습니다. 다른 이름을 입력하세요.")
        self.store.save_categories(names | {name})

    def remove_category(self, name: str) -> None:
        names = self.store.load_categories()
        if name not in names:
            raise InputError(f"{name!r} 카테고리가 없습니다. category list로 확인하세요.")
        if next(self.search(TransactionFilter(category=name)), None) is not None:
            raise InputError(f"{name!r}을 사용하는 거래가 있습니다. 해당 거래의 카테고리를 먼저 수정하세요.")
        if any(rule.template.category == name for rule in self.store.load_recurring().values()):
            raise InputError(f"{name!r}을 사용하는 반복 규칙이 있습니다. recurring remove로 규칙을 먼저 정리하세요.")
        if len(names) == 1:
            raise InputError("마지막 카테고리입니다. 새 카테고리를 먼저 등록하세요.")
        self.store.save_categories(names - {name})

    def summary(self, month: str) -> MonthlySummary:
        result = MonthlySummary(0, 0, 0, Counter(), self.store.load_budgets().get(month))
        for transaction in self.search(TransactionFilter(month=month)):
            result.count += 1
            if transaction.type == "income":
                result.income += transaction.amount
            else:
                result.expense += transaction.amount
                result.spending[transaction.category] += transaction.amount
        return result

    def set_budget(self, month: str, amount: int) -> None:
        budgets = self.store.load_budgets()
        budgets[month] = amount
        self.store.save_budgets(budgets)

    def add_recurring(self, day: int, fields: dict[str, str]) -> RecurringRule:
        rules = self.store.load_recurring()
        rule = RecurringRule.create(day, fields, self.store.load_categories())
        rules[rule.id] = rule
        self.store.save_recurring(rules)
        return rule

    def remove_recurring(self, rule_id: str) -> None:
        rules = self.store.load_recurring()
        if rule_id not in rules:
            raise InputError(f"반복 규칙 ID {rule_id!r}가 없습니다. recurring list로 확인하세요.")
        del rules[rule_id]
        self.store.save_recurring(rules)

    def generate_recurring(self, month: str) -> tuple[int, int]:
        rules = self.store.load_recurring()
        pending = {item.id: item for item in (rule.transaction_for(month) for rule in rules.values())}
        if pending:
            for item in self.store.iter_transactions():
                pending.pop(item.id, None)
            if pending:
                additions = sorted(pending.values(), key=lambda item: item.sort_key, reverse=True)
                self.save_merged(iter(additions))
        return len(pending), len(rules) - len(pending)

    def import_csv(self, path: Path) -> int:
        categories = self.store.load_categories()
        # 임시 디스크 인덱스로 가져올 거래만 정렬한다. 모두 검증한 후 원본을 교체한다.
        with TemporaryDirectory(dir=self.store.directory) as temporary:
            with closing(sqlite3.connect(Path(temporary) / "sort.sqlite")) as index:
                index.execute("""CREATE TABLE incoming (
                    date TEXT, id TEXT, type TEXT, category TEXT,
                    amount TEXT, memo TEXT, tags TEXT, PRIMARY KEY (date, id)
                ) WITHOUT ROWID""")
                count = 0
                with path.open(encoding="utf-8-sig", newline="") as source:
                    reader = csv.DictReader(source, strict=True)
                    headers = reader.fieldnames or []
                    if not REQUIRED_COLUMNS.issubset(headers) or len(headers) != len(set(headers)):
                        raise InputError("CSV 헤더에 date,type,category,amount를 각각 한 번씩 넣으세요.")
                    try:
                        for fields in reader:
                            if None in fields or any(value is None for value in fields.values()):
                                raise InputError("헤더와 열 개수가 다릅니다.")
                            item = Transaction.from_fields(fields, categories)
                            index.execute("INSERT INTO incoming VALUES (?, ?, ?, ?, ?, ?, ?)",
                                          (item.date, item.id, item.type, item.category,
                                           str(item.amount), item.memo, ",".join(item.tags)))
                            count += 1
                    except (InputError, csv.Error) as exc:
                        raise InputError(f"CSV {reader.line_num}행: {exc}") from exc
                if count:
                    rows = index.execute("SELECT * FROM incoming ORDER BY date DESC, id DESC")
                    self.save_merged(Transaction(key, kind, date, int(amount), category, memo,
                                                 tuple(tags.split(",")) if tags else ())
                                     for date, key, kind, category, amount, memo, tags in rows)
        return count

    def export_csv(self, path: Path, filters: TransactionFilter) -> int:
        if path.resolve().is_relative_to(self.store.backups.resolve()):
            raise InputError("백업 폴더에 내보낼 수 없습니다. 다른 CSV 경로를 지정하세요.")
        protected = (*self.store.data_files, self.store.lock)
        for original in protected:
            if path.resolve() == original.resolve() or (path.exists() and path.samefile(original)):
                raise InputError("저장 파일을 내보내기 대상으로 사용할 수 없습니다. 다른 CSV 경로를 지정하세요.")
        count = 0
        with atomic_output(path) as target:
            writer = csv.DictWriter(target, fieldnames=CSV_COLUMNS)
            writer.writeheader()
            for transaction in self.search(filters):
                writer.writerow(transaction.csv_row())
                count += 1
        return count
