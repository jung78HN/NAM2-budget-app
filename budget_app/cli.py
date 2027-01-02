"""CLI 시작점. 실행 중에만 저장 폴더를 잠근다."""
from pathlib import Path

from .console.arguments import parser
from .console.commands import execute
from .console.errors import guarded
from .console.execution import CommandRun, log_execution, measure_time
from .service import Ledger
from .storage import Store, exclusive


@guarded
def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    root = getattr(args, "data_dir", Path("data"))
    with exclusive(root):
        run_command(CommandRun(args, root))
    return 0


@log_execution
@measure_time
def run_command(run: CommandRun) -> None:
    """저장소 준비부터 명령 처리까지 한 번 실행한다."""
    execute(run.args, Ledger(Store(run.root)))
