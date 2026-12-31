"""명령 인자와 사용자 메시지를 처리하는 콘솔 진입점."""

import argparse
from collections.abc import Callable
import csv
from contextlib import closing
from decimal import Decimal
from functools import wraps
from pathlib import Path
import sqlite3
import sys
from typing import NoReturn, ParamSpec

from .formatting import transaction_table
from .models import InputError, category_name, check_date, check_month, positive
from .service import CSV_COLUMNS, LedgerService, TransactionFilter
from .storage import LedgerStore, StorageError

P = ParamSpec("P")
KINDS = ("income", "expense")
PROMPTS = ("날짜 (YYYY-MM-DD)", "타입 (income/expense)", "카테고리",
           "금액 (양수 정수)", "메모 (선택)", "태그 (쉼표 구분, 선택)")


def handle_errors(command: Callable[P, int]) -> Callable[P, int]:
    @wraps(command)
    def wrapped(*args: P.args, **kwargs: P.kwargs) -> int:
        try:
            return command(*args, **kwargs)
        except (EOFError, KeyboardInterrupt):
            print("\n[오류] 입력이 중단되었습니다. 명령을 다시 실행하세요.", file=sys.stderr)
            return 1
        except InputError as exc:
            print(f"[오류] {exc}\n[힌트] 입력값을 확인하거나 해당 명령에 -help를 붙여 실행하세요.",
                  file=sys.stderr)
            return 2
        except (StorageError, OSError, UnicodeError, csv.Error, sqlite3.Error) as exc:
            print(f"[오류] {exc}\n[힌트] 파일 위치, 접근 권한, UTF-8 인코딩과 저장 형식을 확인하세요.",
                  file=sys.stderr)
            return 1
    return wrapped


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        self.exit(2, f"[오류] {message}\n[힌트] {self.prog} -help로 사용법을 확인하세요.\n")


def option(parser: argparse.ArgumentParser, name: str, **kwargs: object) -> None:
    parser.add_argument(f"-{name}", f"--{name}", **kwargs)


def parser_for_app() -> Parser:
    common = Parser(add_help=False, allow_abbrev=False)
    option(common, "help", action="help", help="사용법 보기")
    option(common, "data-dir", default=argparse.SUPPRESS, type=Path, help="저장 폴더 (기본값 ./data)")
    root = Parser(prog="python -m budget_app", description="NAM2 나만의 용돈 기입장",
                  parents=[common], add_help=False, allow_abbrev=False)

    def commands(parent: argparse.ArgumentParser, dest: str,
                 descriptions: dict[str, str]) -> dict[str, argparse.ArgumentParser]:
        group = parent.add_subparsers(dest=dest, required=True)
        return {name: group.add_parser(name, help=description, description=description,
                                       parents=[common], add_help=False, allow_abbrev=False)
                for name, description in descriptions.items()}

    cli = commands(root, "command", {
        "add": "거래 추가", "list": "최신 거래 조회", "search": "조건으로 거래 검색",
        "summary": "월별 요약", "budget": "월 예산 관리", "category": "카테고리 관리",
        "update": "거래 수정", "delete": "거래 삭제",
        "import": "CSV 가져오기", "export": "CSV 내보내기",
        "backup": "저장 데이터 백업", "recurring": "월별 반복 거래 관리",
    })
    option(cli["list"], "limit", default="10", metavar="N")
    for name in ("search", "export"):
        option(cli[name], "from", dest="start", metavar="YYYY-MM-DD")
        option(cli[name], "to", dest="end", metavar="YYYY-MM-DD")
    for name in ("category", "q", "tag"):
        option(cli["search"], name)
    option(cli["search"], "type", choices=KINDS)
    option(cli["summary"], "month", required=True, metavar="YYYY-MM")
    option(cli["summary"], "top", default="3", metavar="N")

    budget = commands(cli["budget"], "action", {"set": "예산 설정", "get": "예산 조회"})
    for action in budget.values():
        option(action, "month", required=True, metavar="YYYY-MM")
    option(budget["set"], "amount", required=True)
    commands(cli["category"], "action", {"add": "카테고리 추가", "list": "카테고리 조회",
                                        "remove": "카테고리 삭제"})

    for name in ("update", "delete"):
        option(cli[name], "id", required=True)
    for field in CSV_COLUMNS:
        option(cli["update"], field)
    option(cli["import"], "from", dest="source", required=True, type=Path)
    option(cli["export"], "out", required=True, type=Path)
    option(cli["export"], "month", metavar="YYYY-MM")
    recurring = commands(cli["recurring"], "action", {
        "add": "반복 규칙 등록", "list": "반복 규칙 조회",
        "remove": "반복 규칙 삭제", "generate": "지정 월에 반복 거래 생성",
    })
    option(recurring["add"], "day", required=True, metavar="1-31")
    option(recurring["add"], "type", required=True, choices=KINDS)
    for field in ("category", "amount"):
        option(recurring["add"], field, required=True)
    for field in ("memo", "tags"):
        option(recurring["add"], field, default="")
    option(recurring["remove"], "id", required=True)
    option(recurring["generate"], "month", required=True, metavar="YYYY-MM")
    return root


def print_summary(service: LedgerService, month: str, top: int) -> None:
    result = service.summary(month)
    print(f"[{month} 요약]")
    if not result.count:
        print("데이터 없음")
    print(f"총 수입: {result.income:,}원")
    print(f"총 지출: {result.expense:,}원")
    print(f"잔액: {result.income - result.expense:,}원")
    if result.budget is not None:
        usage = Decimal(result.expense) * 100 / result.budget
        print(f"예산: {result.budget:,}원 (사용률 {usage:.1f}%)")
        if result.expense > result.budget:
            print(f"[경고] 예산 초과: {result.expense - result.budget:,}원")
    print(f"지출 TOP {top}")
    if not result.spending:
        print("지출 데이터 없음")
    ranked = sorted(result.spending.items(), key=lambda item: (-item[1], item[0]))
    for rank, (category, amount) in enumerate(ranked[:top], 1):
        print(f"{rank}) {category} {amount:,}원")


def read_filters(args: argparse.Namespace) -> TransactionFilter:
    start = check_date(args.start) if args.start is not None else None
    end = check_date(args.end) if args.end is not None else None
    if start and end and start > end:
        raise InputError("-from 날짜는 -to 날짜와 같거나 앞서야 합니다.")
    if args.command == "export":
        month = check_month(args.month) if args.month is not None else None
        if (start is None) != (end is None) or (month is None and start is None):
            raise InputError("-month 또는 -from과 -to를 함께 지정하세요.")
        return TransactionFilter(start=start, end=end, month=month)
    return TransactionFilter(start=start, end=end, category=args.category,
                             kind=args.type, keyword=args.q, tag=args.tag)


def run_recurring(args: argparse.Namespace, service: LedgerService) -> None:
    match args.action:
        case "add":
            fields = {field: getattr(args, field) for field in CSV_COLUMNS if field != "date"}
            rule = service.add_recurring(positive(args.day), fields)
            print(f"[저장 완료] id={rule.id}")
        case "list":
            rules = service.store.load_recurring()
            if not rules:
                print("데이터 없음")
            for rule in rules.values():
                item = rule.template
                print(f"{rule.id} | 매월 {rule.day}일 | {item.type} | {item.category} | {item.amount:,}원")
        case "remove":
            service.remove_recurring(args.id)
            print(f"[삭제 완료] id={args.id}")
        case "generate":
            month = check_month(args.month)
            added, skipped = service.generate_recurring(month)
            print(f"[완료] {month} 생성 {added}건, 기존 {skipped}건 건너뜀")


def run(args: argparse.Namespace, service: LedgerService) -> None:
    match args.command:
        case "add":
            print("등록 카테고리: " + ", ".join(sorted(service.store.load_categories())))
            fields = {}
            for field, prompt in zip(CSV_COLUMNS, PROMPTS):
                fields[field] = input(f"{prompt}: ")
            item = service.add(fields)
            print(f"[저장 완료] id={item.id}")
        case "list":
            limit = positive(args.limit)
            with closing(service.store.iter_transactions()) as transactions:
                for line in transaction_table(item for _, item in zip(range(limit), transactions)):
                    print(line)
        case "search":
            with closing(service.search(read_filters(args))) as results:
                for line in transaction_table(results):
                    print(line)
        case "summary":
            print_summary(service, check_month(args.month), positive(args.top))
        case "budget":
            month = check_month(args.month)
            if args.action == "set":
                amount = positive(args.amount)
                service.set_budget(month, amount)
                print(f"[저장 완료] {month} 예산 {amount:,}원")
            else:
                amount = service.store.load_budgets().get(month)
                print(f"{month} 예산: {amount:,}원" if amount is not None else f"{month} 예산이 없습니다.")
        case "category":
            if args.action == "list":
                for name in sorted(service.store.load_categories()):
                    print(f"- {name}")
            else:
                name = category_name(input("카테고리명: "))
                if args.action == "add":
                    service.add_category(name)
                    print(f"[저장 완료] category={name}")
                else:
                    service.remove_category(name)
                    print(f"[삭제 완료] category={name}")
        case "update":
            changes = {field: getattr(args, field) for field in CSV_COLUMNS if getattr(args, field) is not None}
            if not changes:
                raise InputError("수정할 필드를 하나 이상 지정하세요 (예: -amount 12000).")
            service.update(args.id, changes)
            print(f"[수정 완료] id={args.id}")
        case "delete":
            service.delete(args.id)
            print(f"[삭제 완료] id={args.id}")
        case "import":
            count = service.import_csv(args.source)
            print(f"[완료] imported={count}, skipped=0")
        case "export":
            count = service.export_csv(args.out, read_filters(args))
            print(f"[완료] {args.out} ({count}건)")
        case "backup":
            print(f"[백업 완료] {service.store.backup()} ({len(service.store.data_files)}개 파일)")
        case "recurring":
            run_recurring(args, service)


@handle_errors
def main(argv: list[str] | None = None) -> int:
    args = parser_for_app().parse_args(argv)
    store = LedgerStore(getattr(args, "data_dir", Path("data")))
    with store.locked():
        store.initialize()
        run(args, LedgerService(store))
    return 0
