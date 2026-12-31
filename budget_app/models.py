"""거래 모델과 공통 입력 검증."""

from calendar import monthrange
from dataclasses import dataclass, replace
from datetime import date
import re
from uuid import uuid4


class InputError(ValueError):
    """사용자가 수정할 수 있는 입력 오류."""


def check_date(value: str) -> str:
    try:
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            date.fromisoformat(value)
            return value
    except ValueError:
        pass
    raise InputError(f"올바른 날짜를 입력하세요 (YYYY-MM-DD, 예: 2024-01-15). 입력값: {value!r}")


def check_month(value: str) -> str:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}", value) or value.startswith("0000") or not 1 <= int(value[5:]) <= 12:
        raise InputError(f"올바른 월을 입력하세요 (YYYY-MM, 예: 2024-01). 입력값: {value!r}")
    return value


def positive(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        number = 0
    if not re.fullmatch(r"[0-9]+", value) or number <= 0:
        raise InputError(f"1 이상의 정수를 입력하세요 (예: 15000). 입력값: {value!r}")
    return number


def category_name(value: str) -> str:
    name = value.strip()
    if not name or not name.isprintable():
        raise InputError("카테고리 이름을 입력하세요 (예: food 또는 식비).")
    return name


def parse_tags(value: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(tag.strip() for tag in value.split(",") if tag.strip()))


@dataclass(frozen=True)
class Transaction:
    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: tuple[str, ...] = ()

    @property
    def sort_key(self) -> tuple[str, str]:
        return self.date, self.id

    @classmethod
    def from_fields(cls, fields: dict[str, str], categories: set[str],
                    transaction_id: str | None = None) -> "Transaction":
        kind = fields["type"].strip()
        if kind not in {"income", "expense"}:
            raise InputError(f"타입은 income 또는 expense로 입력하세요. 입력값: {kind!r}")
        category = category_name(fields["category"])
        if category not in categories:
            raise InputError(f"미등록 카테고리 {category!r}입니다. category list로 확인하거나 category add로 등록하세요.")
        return cls(transaction_id or f"TX-{uuid4().hex}", kind,
                   check_date(fields["date"].strip()), positive(fields["amount"].strip()),
                   category, fields.get("memo", ""), parse_tags(fields.get("tags", "")))

    def csv_row(self) -> dict[str, str]:
        return {"date": self.date, "type": self.type, "category": self.category,
                "amount": str(self.amount), "memo": self.memo, "tags": ",".join(self.tags)}


@dataclass(frozen=True)
class RecurringRule:
    id: str
    day: int
    template: Transaction

    @classmethod
    def create(cls, day: int, fields: dict[str, str], categories: set[str],
               rule_id: str | None = None) -> "RecurringRule":
        if not 1 <= day <= 31:
            raise InputError("반복 날짜는 1일부터 31일 사이로 지정하세요 (예: -day 25).")
        key = rule_id or f"R-{uuid4().hex}"
        template = Transaction.from_fields({**fields, "date": f"2000-01-{day:02}"}, categories, key)
        return cls(key, day, template)

    def transaction_for(self, month: str) -> Transaction:
        year, number = map(int, month.split("-"))
        day = min(self.day, monthrange(year, number)[1])
        return replace(self.template, id=f"TX-{self.id}-{month}", date=f"{month}-{day:02}")

    def record(self) -> dict[str, str]:
        fields = self.template.csv_row()
        del fields["date"]
        return {"id": self.id, "day": str(self.day), **fields}

    @classmethod
    def from_record(cls, row: dict[str, object], categories: set[str]) -> "RecurringRule":
        keys = ("id", "day", "type", "category", "amount", "memo", "tags")
        fields: dict[str, str] = {}
        for key in keys:
            value = row[key]
            if not isinstance(value, str):
                raise InputError("반복 규칙 필드가 문자열이 아닙니다.")
            fields[key] = value
        if not re.fullmatch(r"R-[0-9a-f]{32}", fields["id"]):
            raise InputError("반복 규칙 ID가 잘못되었습니다.")
        return cls.create(positive(fields["day"]), fields, categories, fields["id"])
