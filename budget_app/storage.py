import json
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Iterable, Iterator, TextIO
from dataclasses import asdict

from .models import Rule, Transaction
from .validation import month, positive

FILES = ("transactions", "categories", "budgets", "recurring", "sequence")
DEFAULTS = "food transport rent etc allowance salary education shopping hobby".split()


@contextmanager
def atomic(path: Path) -> Iterator[TextIO]:
    temp = NamedTemporaryFile("w", encoding="utf-8", newline="", delete=False,
                              dir=path.parent, suffix=".tmp")
    try:
        with temp:
            yield temp
            temp.flush()
            os.fsync(temp.fileno())
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


@contextmanager
def exclusive(root: Path) -> Iterator[None]:
    root.mkdir(parents=True, exist_ok=True)
    with (root / ".lock").open("a+b") as lock:
        lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise ValueError("저장 폴더가 사용 중입니다. 다른 실행을 마친 후 다시 시도하세요.")
        yield


class Store:
    def __init__(self, root: Path):
        self.root = root
        for name in FILES:
            if not self.path(name).exists():
                self.write(name, ())
        if not any(self.rows("categories")):
            self.write("categories", ({"name": x} for x in DEFAULTS))

    def path(self, name: str) -> Path:
        return self.root / (name + ".jsonl")

    def rows(self, name: str) -> Iterator[dict]:
        with self.path(name).open(encoding="utf-8") as stream:
            for n, line in enumerate(stream, 1):
                if name == "categories" and not line.strip():
                    continue
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        raise ValueError
                    yield row
                except ValueError:
                    raise ValueError(f"{name}.jsonl {n}행 손상. 백업을 확인하세요.")

    def write(self, name: str, rows: Iterable[dict]) -> None:
        with atomic(self.path(name)) as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")

    def reserve_ids(self, count: int) -> int:
        """폴더 잠금 안에서 번호 범위를 먼저 확보하고 마지막 번호를 반환한다."""
        last = 0
        for row in self.rows("sequence"):
            last = max(last, positive(row["last"]))
        for item in self.transactions():
            suffix = item.id.removeprefix("TX-")
            if item.id.startswith("TX-") and suffix.isdecimal() and len(suffix) != 32:
                last = max(last, int(suffix))
        last += positive(count)
        self.write("sequence", [{"last": last}])
        return last

    def category_names(self) -> set[str]:
        return {r["name"] for r in self.rows("categories")}

    def save_categories(self, names: set[str]) -> None:
        self.write("categories", ({"name": x} for x in sorted(names)))

    def budgets(self) -> dict[str, int]:
        return {month(r["month"]): positive(r["amount"]) for r in self.rows("budgets")}

    def save_budgets(self, values: dict[str, int]) -> None:
        self.write("budgets", ({"month": k, "amount": v} for k, v in values.items()))

    def rules(self) -> Iterator[Rule]:
        for row in self.rows("recurring"):
            yield Rule(**row)

    def save_rules(self, rules: Iterable[Rule]) -> None:
        self.write("recurring", (dict(rule) for rule in rules))

    def transactions(self) -> Iterator[Transaction]:
        for n, row in enumerate(self.rows("transactions"), 1):
            try:
                yield Transaction(**row)
            except (ValueError, TypeError, AttributeError) as exc:
                raise ValueError(f"거래 파일 {n}행을 확인하세요. {exc}")

    def save(self, items: Iterable[Transaction]) -> None:
        self.write("transactions", (asdict(t) for t in items))
