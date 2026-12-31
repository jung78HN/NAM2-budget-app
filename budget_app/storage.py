"""JSONL 읽기, 임시 파일 교체, 명령 간 파일 잠금."""

from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import asdict
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, TextIO
from datetime import datetime, timezone
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

from .models import InputError, RecurringRule, Transaction, check_date


class StorageError(Exception):
    """저장 데이터를 안전하게 처리할 수 없는 상태."""


@contextmanager
def atomic_path(path: Path) -> Iterator[Path]:
    with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temp_path = Path(temporary.name)
    try:
        yield temp_path
        with temp_path.open("r+b") as temporary:
            os.fsync(temporary.fileno())
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)


@contextmanager
def atomic_output(path: Path, encoding: str = "utf-8") -> Iterator[TextIO]:
    with atomic_path(path) as temp_path:
        with temp_path.open("w", encoding=encoding, newline="") as temporary:
            yield temporary


def read_rows(path: Path) -> Iterator[dict[str, Any]]:
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, 1):
            try:
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError
            except ValueError as exc:
                raise StorageError(f"{path.name} {line_number}행의 JSONL 형식이 잘못되었습니다.") from exc
            yield row


def write_rows(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    with atomic_output(path) as target:
        for row in rows:
            target.write(json.dumps(row, ensure_ascii=False) + "\n")


class LedgerStore:
    DEFAULT_CATEGORIES = ("food", "transport", "rent", "salary", "other")

    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.transactions = directory / "transactions.jsonl"
        self.categories = directory / "categories.jsonl"
        self.budgets = directory / "budgets.jsonl"
        self.recurring = directory / "recurring.jsonl"
        self.backups = directory / "backups"
        self.lock = directory / ".ledger.lock"

    @property
    def data_files(self) -> tuple[Path, ...]:
        return self.transactions, self.categories, self.budgets, self.recurring

    @contextmanager
    def locked(self) -> Iterator[None]:
        self.directory.mkdir(parents=True, exist_ok=True)
        with self.lock.open("a+b") as lock:
            try:
                if os.name == "nt":
                    import msvcrt

                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise StorageError("같은 저장 폴더가 사용 중입니다. 실행 중인 명령이 끝난 뒤 다시 시도하세요.") from exc
            yield

    def initialize(self) -> None:
        for path in (self.transactions, self.budgets, self.recurring):
            if not path.exists():
                write_rows(path, ())
        if not self.categories.exists() or self.categories.stat().st_size == 0:
            self.save_categories(set(self.DEFAULT_CATEGORIES))

    def backup(self) -> Path:
        self.backups.mkdir(exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        path = self.backups / f"ledger-{stamp}-{uuid4().hex[:8]}.zip"
        with atomic_path(path) as temporary:
            with ZipFile(temporary, "w", compression=ZIP_DEFLATED) as archive:
                for source in self.data_files:
                    archive.write(source, arcname=source.name)
        return path

    def iter_transactions(self) -> Iterator[Transaction]:
        previous = None
        for line_number, row in enumerate(read_rows(self.transactions), 1):
            try:
                tags = row.pop("tags")
                if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
                    raise ValueError
                transaction = Transaction(**row, tags=tuple(tags))
                if (not all(isinstance(value, str) for value in
                            (transaction.id, transaction.date, transaction.category, transaction.memo))
                        or transaction.type not in ("income", "expense")
                        or type(transaction.amount) is not int or transaction.amount <= 0
                        or (previous is not None and transaction.sort_key >= previous)):
                    raise ValueError
                check_date(transaction.date)
            except (TypeError, ValueError, KeyError) as exc:
                raise StorageError(f"{self.transactions.name} {line_number}행의 거래 형식 또는 정렬이 잘못되었습니다.") from exc
            previous = transaction.sort_key
            yield transaction

    def save_transactions(self, transactions: Iterable[Transaction]) -> None:
        write_rows(self.transactions, (asdict(transaction) for transaction in transactions))

    def load_categories(self) -> set[str]:
        names = set()
        for row in read_rows(self.categories):
            if set(row) != {"name"} or not isinstance(row["name"], str) or not row["name"].strip():
                raise StorageError("categories.jsonl의 카테고리 형식이 잘못되었습니다.")
            names.add(row["name"])
        return names

    def save_categories(self, names: set[str]) -> None:
        write_rows(self.categories, ({"name": name} for name in sorted(names)))

    def load_budgets(self) -> dict[str, int]:
        budgets = {}
        for row in read_rows(self.budgets):
            if (set(row) != {"month", "amount"} or not isinstance(row["month"], str)
                    or type(row["amount"]) is not int or row["amount"] <= 0):
                raise StorageError("budgets.jsonl의 예산 형식이 잘못되었습니다.")
            budgets[row["month"]] = row["amount"]
        return budgets

    def save_budgets(self, budgets: dict[str, int]) -> None:
        write_rows(self.budgets, ({"month": month, "amount": budgets[month]} for month in sorted(budgets)))

    def load_recurring(self) -> dict[str, RecurringRule]:
        rules: dict[str, RecurringRule] = {}
        categories = self.load_categories()
        for line_number, row in enumerate(read_rows(self.recurring), 1):
            try:
                rule = RecurringRule.from_record(row, categories)
                if rule.id in rules:
                    raise InputError("중복된 반복 규칙 ID")
            except (InputError, KeyError, TypeError) as exc:
                raise StorageError(f"{self.recurring.name} {line_number}행의 반복 규칙이 잘못되었습니다.") from exc
            rules[rule.id] = rule
        return rules

    def save_recurring(self, rules: dict[str, RecurringRule]) -> None:
        write_rows(self.recurring, (rules[key].record() for key in sorted(rules)))
