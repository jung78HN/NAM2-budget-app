"""거래 변경과 최신순 스트리밍 검색."""
from dataclasses import replace
import heapq
from itertools import islice
from typing import Iterable, Iterator

from ..models import TRANSACTION_FIELDS, Transaction
from ..storage import Store
from ..validation import day, month, positive, tags
from .categories import Categories


def key(t: Transaction) -> str:
    return t.date


def merge(*sources: Iterable[Transaction]) -> Iterator[Transaction]:
    return heapq.merge(*sources, key=key, reverse=True)


class Transactions:
    def __init__(self, store: Store, categories: Categories):
        self.db = store
        self.categories = categories

    def latest(self, limit: int) -> Iterator[Transaction]:
        return islice(self.db.transactions(), positive(limit))

    def insert_sorted(self, items: Iterable[Transaction], count: int) -> str:
        """입력은 날짜 내림차순이어야 한다. 같은 날짜는 새 거래가 먼저다."""
        last = self.db.reserve_ids(count)
        numbers = range(last, last - count, -1)
        numbered = (replace(item, id=f"TX-{number:06d}")
                    for item, number in zip(items, numbers, strict=True))
        self.db.save(merge(numbered, self.db.transactions()))
        return f"TX-{last:06d}"

    def generated(self, tokens: set[str]) -> set[str]:
        return {t.rule for t in self.db.transactions() if t.rule in tokens}

    def add(self, fields: dict[str, str]) -> str:
        item = Transaction.create(fields, self.categories.names)
        return self.insert_sorted([item], 1)

    def _find(self, uid: str) -> Transaction:
        target = next((t for t in self.db.transactions() if t.id == uid), None)
        if target is None:
            raise ValueError("없는 데이터입니다. list에서 id를 확인하세요.")
        return target

    def _without(self, uid: str) -> Iterator[Transaction]:
        return (t for t in self.db.transactions() if t.id != uid)

    def delete(self, uid: str) -> None:
        self._find(uid)
        self.db.save(self._without(uid))

    def update(self, uid: str, changes: dict[str, str]) -> None:
        if not changes:
            raise ValueError("수정할 항목을 지정하세요. 예: --amount 5000")
        if changes.keys() - set(TRANSACTION_FIELDS):
            raise ValueError("수정할 수 없는 거래 필드입니다.")
        target = self._find(uid)
        data: dict = dict(changes)
        if "amount" in data:
            data["amount"] = positive(data["amount"])
        if "tags" in data:
            data["tags"] = tags(data["tags"])
        item = replace(target, **data)
        if item.category not in self.categories.names:
            raise ValueError("미등록 카테고리입니다. category list를 확인하세요.")
        self.db.save(merge([item], self._without(uid)))

    def search(self, start: str = "", end: str = "", category: str | None = None,
               kind: str | None = None, query: str = "", tag: str = "",
               period: str = "") -> Iterator[Transaction]:
        if start:
            day(start)
        if end and day(end) < start:
            raise ValueError("시작일은 종료일보다 늦을 수 없습니다.")
        if period:
            month(period)
        if category and category not in self.categories.names:
            raise ValueError("미등록 카테고리입니다. category list를 확인하세요.")
        for t in self.db.transactions():
            if t.date < start:
                break
            if end and t.date > end or not t.date.startswith(period):
                continue
            if category and category != t.category or kind and kind != t.type:
                continue
            if query.casefold() not in t.memo.casefold() or tag and tag not in t.tags:
                continue
            yield t
