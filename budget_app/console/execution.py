"""명령마다 독립된 상태를 사용해 실행 로그와 소요 시간을 분리한다."""
import json
import sys
from argparse import Namespace
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path
from time import perf_counter_ns
from typing import Callable, TypeVar

T = TypeVar("T")


@dataclass
class CommandRun:
    args: Namespace
    root: Path
    elapsed_ns: int | None = None


def measure_time(fn: Callable[[CommandRun], T]) -> Callable[[CommandRun], T]:
    """정상 반환과 예외 모두에서 경과 시간을 측정한다."""
    @wraps(fn)
    def wrapper(run: CommandRun) -> T:
        start = perf_counter_ns()
        try:
            return fn(run)
        finally:
            run.elapsed_ns = perf_counter_ns() - start

    return wrapper


def _write_log(run: CommandRun, status: str) -> None:
    # 명령 이름만 허용한다. 옵션, 메모, 오류 원문에는 개인 정보가 있을 수 있다.
    action = getattr(run.args, "action", "")
    record = {
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "command": f"{run.args.cmd} {action}".strip(),
        "status": status,
    }
    if run.elapsed_ns is not None:
        record["elapsed_ms"] = round(run.elapsed_ns / 1_000_000, 3)
    try:
        with (run.root / "execution.log").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        # 이미 저장된 거래를 실패로 보고하면 사용자가 중복 등록할 수 있다.
        print("[경고] 실행 로그를 쓰지 못했습니다. 저장 폴더를 확인하세요.", file=sys.stderr)


def log_execution(fn: Callable[[CommandRun], T]) -> Callable[[CommandRun], T]:
    """명령 결과를 한 줄 남기고 원래 반환값이나 예외를 그대로 전달한다."""
    @wraps(fn)
    def wrapper(run: CommandRun) -> T:
        status = "error"
        try:
            result = fn(run)
            status = "success"
            return result
        finally:
            _write_log(run, status)

    return wrapper
