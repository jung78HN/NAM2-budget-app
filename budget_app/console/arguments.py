import argparse
from pathlib import Path

from ..validation import positive


class Parser(argparse.ArgumentParser):
    def __init__(self, **kwargs):
        super().__init__(add_help=False, allow_abbrev=False, **kwargs)
        self.add_argument("-h", "-help", "--help", action="help", help="사용법")
        self.opt("data-dir", "저장 폴더 (기본 ./data)", type=Path, default=argparse.SUPPRESS)

    def opt(self, name: str, label: str, **kwargs) -> None:
        self.add_argument("-" + name, "--" + name, help=label, **kwargs)

    def error(self, message: str) -> None:
        raise ValueError(message)


def number(value: str) -> int:
    try:
        return positive(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc))


def parser() -> Parser:
    root = Parser(prog="python -m budget_app", description="나만의 용돈 기입장")
    commands = root.add_subparsers(dest="cmd", required=True)

    def cmd(name: str, label: str) -> Parser:
        return commands.add_parser(name, help=label, description=label)

    cmd("add", "대화형 거래 추가")
    cmd("backup", "전체 JSONL 백업")
    cmd("list", "최신 거래 목록").opt("limit", "출력 개수", type=number, default=10)
    search = cmd("search", "여러 조건을 모두 만족하는 거래 검색")
    search.opt("q", "메모 일부", default="")
    search.opt("tag", "태그 하나", default="")
    out = cmd("export", "월 또는 시작일과 종료일을 지정하여 CSV 저장")
    out.opt("out", "새 CSV 경로", required=True, type=Path)
    out.opt("month", "YYYY-MM", default="")
    for p in (search, out):
        p.opt("from", "시작일 YYYY-MM-DD", dest="start", default="")
        p.opt("to", "종료일 YYYY-MM-DD", dest="end", default="")
    cmd("import", "CSV 전체 검증 후 등록").opt("from", "CSV 경로", dest="source", required=True, type=Path)
    summary = cmd("summary", "월별 요약")
    summary.opt("month", "YYYY-MM", required=True)
    summary.opt("top", "지출 순위 개수", type=number, default=3)
    update = cmd("update", "ID와 변경할 필드 지정")
    for p in (update, cmd("delete", "거래 삭제")):
        p.opt("id", "거래 ID", required=True)
    for p in (search, update):
        p.opt("category", "카테고리명")
        p.opt("type", "거래 유형", choices=["income", "expense"])
    for name, label in [("date", "YYYY-MM-DD"), ("amount", "금액"), ("memo", "메모"), ("tags", "쉼표 구분 태그")]:
        update.opt(name, label)
    category = cmd("category", "카테고리 관리").add_subparsers(dest="action", required=True)
    category.add_parser("list", help="목록")
    for action in ("add", "remove"):
        category.add_parser(action, help="추가" if action == "add" else "삭제").opt("name", "생략 시 직접 입력")
    budget = cmd("budget", "월 예산").add_subparsers(dest="action", required=True)
    for action in ("set", "show"):
        p = budget.add_parser(action, help="설정" if action == "set" else "조회")
        p.opt("month", "YYYY-MM", required=True)
        if action == "set":
            p.opt("amount", "예산 금액", required=True, type=number)
    repeat = cmd("repeat", "월별 반복 거래").add_subparsers(dest="action", required=True)
    repeat.add_parser("add", help="대화형 규칙 등록").opt("day", "매월 1~31일", type=number, required=True)
    repeat.add_parser("list", help="규칙 목록")
    repeat.add_parser("run", help="해당 월 거래 생성").opt("month", "YYYY-MM", required=True)
    repeat.add_parser("remove", help="규칙 삭제").opt("id", "규칙 ID", required=True)
    return root
