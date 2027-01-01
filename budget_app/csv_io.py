"""CSV 열 규격, 읽기 검증과 내보내기."""
import csv
from pathlib import Path
from typing import Iterator

from .bulk import import_sorted
from .models import TRANSACTION_FIELDS as COLUMNS, Transaction
from .services.transactions import Transactions
from .storage import atomic


class CsvExchange:
    def __init__(self, transactions: Transactions, root: Path):
        self.transactions = transactions
        self.root = root

    def load(self, path: Path) -> int:
        return import_sorted(self.csv_items(path), self.transactions, self.root)

    def export(self, path: Path, period: str, start: str, end: str) -> int:
        if not (period or (start and end)) or bool(start) != bool(end):
            raise ValueError("--month 또는 --from과 --to를 함께 지정하세요.")
        if path.suffix.lower() != ".csv" or path.exists() or path.is_symlink():
            raise ValueError("새 .csv 파일명을 지정하세요. 기존 파일은 보호됩니다.")
        count = 0
        with atomic(path) as stream:
            writer = csv.writer(stream)
            writer.writerow(COLUMNS)
            for t in self.transactions.search(start, end, period=period):
                writer.writerow([t.date, t.type, t.category, t.amount, t.memo, ",".join(t.tags)])
                count += 1
        return count

    def csv_items(self, path: Path) -> Iterator[Transaction]:
        categories = self.transactions.categories.names
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if reader.fieldnames not in [list(COLUMNS[:n]) for n in (4, 5, 6)] + [list(COLUMNS[:4]) + ["tags"]]:
                raise ValueError("CSV 헤더를 확인하세요. " + ",".join(COLUMNS))
            for row in reader:
                try:
                    if None in row or any(v is None for v in row.values()):
                        raise ValueError("열 수가 헤더와 다릅니다.")
                    yield Transaction.create(row, categories)
                except ValueError as exc:
                    raise ValueError(f"CSV {reader.line_num}행: {exc}")
