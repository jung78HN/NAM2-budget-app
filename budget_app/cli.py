"""CLI 시작점. 실행 중에만 저장 폴더를 잠근다."""
from pathlib import Path

from .console.arguments import parser
from .console.commands import execute
from .console.errors import guarded
from .service import Ledger
from .storage import Store, exclusive


@guarded
def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    root = getattr(args, "data_dir", Path("data"))
    with exclusive(root):
        execute(args, Ledger(Store(root)))
    return 0
