"""고정 폭 열로 조회 결과를 한 거래씩 출력한다."""

from collections.abc import Iterable, Iterator
from itertools import zip_longest
from unicodedata import combining, east_asian_width

from .models import Transaction

COLUMNS = ("거래 ID", "날짜", "유형", "분류", "금액", "메모", "태그")
WIDTHS = (45, 10, 7, 9, 10, 12, 12)


def cell_width(character: str) -> int:
    if combining(character):
        return 0
    return 2 if east_asian_width(character) in ("W", "F") else 1


def split_cell(value: str, width: int) -> Iterator[str]:
    line = []
    total = 0
    for character in value:
        visible = character if character.isprintable() and character != "|" else ascii(character)[1:-1]
        if character == "|":
            visible = "¦"
        for glyph in visible:
            size = cell_width(glyph)
            if total + size > width:
                yield "".join(line)
                line, total = [], 0
            line.append(glyph)
            total += size
    yield "".join(line)


def table_row(values: tuple[str, ...]) -> Iterator[str]:
    cells = (split_cell(value, width) for value, width in zip(values, WIDTHS))
    for fragments in zip_longest(*cells, fillvalue=""):
        padded = []
        for index, (fragment, width) in enumerate(zip(fragments, WIDTHS)):
            spaces = " " * (width - sum(map(cell_width, fragment)))
            padded.append(spaces + fragment if index == 4 else fragment + spaces)
        yield " | ".join(padded).rstrip()


def transaction_table(transactions: Iterable[Transaction]) -> Iterator[str]:
    opening = True
    for item in transactions:
        if opening:
            yield from table_row(COLUMNS)
            yield "-+-".join("-" * width for width in WIDTHS)
            opening = False
        yield from table_row((item.id, item.date, item.type, item.category,
                              f"{item.amount:,}원", item.memo, ", ".join(item.tags)))
    if opening:
        yield "데이터 없음"
