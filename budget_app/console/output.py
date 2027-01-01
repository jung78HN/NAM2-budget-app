from typing import Iterable
from unicodedata import east_asian_width

from ..models import Transaction
from ..services.reports import MonthlyReport


def format_summary(report: MonthlyReport) -> str:
    lines = [f"[{report.period}] 월별 요약"]
    if not report.income and not report.spent:
        lines.append("데이터 없음")
    lines.extend([f"총 수입: {report.income:,}원", f"총 지출: {report.spent:,}원",
                  f"잔액: {report.balance:,}원"])
    if report.budget is None:
        lines.append("예산 미설정")
    else:
        lines.append(f"예산: {report.budget:,}원 (사용률 {report.usage:.1%})")
        lines.append(f"[경고] 예산 {report.excess:,}원 초과" if report.excess else "예산 범위 내")
    if report.ranking:
        lines.append(f"지출 TOP {report.top}")
        for n, (name, total) in enumerate(report.ranking, 1):
            lines.append(f"{n}) {name} {total:,}원")
    return "\n".join(lines)


def table(items: Iterable[Transaction]) -> None:
    def cell(value: str, width: int) -> str:
        value = "".join(c if c.isprintable() else " " for c in value)
        size = sum(2 if east_asian_width(c) in "WF" else 1 for c in value)
        return value + " " * max(0, width-size)

    def line(*fields: str) -> None:
        print(" | ".join(cell(v, w) for v, w in zip(fields, (9, 10, 7, 12, 13, 16, 0))))

    count = 0
    for t in items:
        if not count:
            line("ID", "날짜", "유형", "카테고리", "금액(원)", "메모", "태그")
        line(t.id, t.date, t.type, t.category, f"{t.amount:,}", t.memo, ",".join(t.tags))
        count += 1
    print(f"총 {count}건" if count else "데이터 없음")
