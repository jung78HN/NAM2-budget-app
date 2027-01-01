from dataclasses import dataclass
from typing import TypedDict

from .validation import day, positive, tags

TRANSACTION_FIELDS = ("date", "type", "category", "amount", "memo", "tags")


class Rule(TypedDict):
    id: str
    day: int
    type: str
    category: str
    amount: str
    memo: str
    tags: str


@dataclass(frozen=True)
class Transaction:
    date: str
    type: str
    category: str
    amount: int
    memo: str
    tags: list[str]
    id: str
    rule: str = ""

    def __post_init__(self) -> None:
        day(self.date)
        if self.type not in ("income", "expense"):
            raise ValueError("타입은 income 또는 expense입니다.")
        if type(self.amount) is not int:
            raise ValueError("금액은 정수여야 합니다.")
        positive(self.amount)
        if not all(isinstance(x, str) for x in (self.category, self.id, self.memo, self.rule)) or not self.category.strip() or not self.id:
            raise ValueError("거래의 문자 필드가 잘못되었습니다.")
        if not isinstance(self.tags, list) or not all(isinstance(x, str) for x in self.tags):
            raise ValueError("태그 목록을 확인하세요.")

    @classmethod
    def create(cls, fields: dict[str, str], categories: set[str], rule: str = "") -> "Transaction":
        if fields["category"] not in categories:
            raise ValueError("미등록 카테고리입니다. category list 또는 category add를 사용하세요.")
        return cls(day(fields["date"]), fields["type"], fields["category"],
                   positive(fields["amount"]), fields.get("memo", ""),
                   tags(fields.get("tags", "")), "pending", rule)
