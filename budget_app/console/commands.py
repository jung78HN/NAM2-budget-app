"""명령을 서비스 호출과 콘솔 출력으로 연결한다."""
import argparse

from ..models import TRANSACTION_FIELDS
from ..service import Ledger
from ..validation import month
from .output import format_summary, table
from .prompts import prompt


def execute(a: argparse.Namespace, book: Ledger) -> None:
    match a.cmd:
        case "add":
            print("[저장 완료] id=" + book.transactions.add(prompt(book.categories.names)))
        case "list":
            table(book.transactions.latest(a.limit))
        case "search":
            table(book.transactions.search(a.start, a.end, a.category, a.type, a.q, a.tag))
        case "summary":
            print(format_summary(book.summary(a.month, a.top)))
        case "budget":
            period = month(a.month)
            if a.action == "set":
                book.budgets.set(period, a.amount)
                print("[저장 완료]")
            amount = book.budgets.get(period)
            print(period, "예산", f"{amount:,}원" if amount is not None else "미설정")
        case "category":
            if a.action == "list":
                print(*sorted(book.categories.names), sep="\n")
            else:
                name = (a.name if a.name is not None else input("카테고리명: ")).strip()
                book.categories.change(a.action, name)
                print("[완료]", a.action, name)
        case "update":
            changes = {k: vars(a)[k] for k in TRANSACTION_FIELDS if vars(a)[k] is not None}
            book.transactions.update(a.id, changes)
            print("[수정 완료]", a.id)
        case "delete":
            book.transactions.delete(a.id)
            print("[삭제 완료]", a.id)
        case "export":
            print("[완료]", a.out, book.csv.export(a.out, a.month, a.start, a.end), "건")
        case "import":
            print(f"[완료] imported={book.csv.load(a.source)}")
        case "backup":
            print("[백업 완료]", book.backup())
        case "repeat":
            if a.action == "add":
                print("[규칙 등록]", book.recurring.register(a.day, prompt(book.categories.names, True)))
            elif a.action == "run":
                print("[생성 완료]", book.recurring.generate(a.month), "건")
            elif a.action == "remove":
                book.recurring.remove(a.id)
                print("[규칙 삭제]", a.id)
            else:
                rules = book.recurring.rules()
                for r in rules:
                    print(r["id"], r["day"], "일", r["type"], r["category"], r["amount"], r["memo"])
                if not rules:
                    print("데이터 없음")
