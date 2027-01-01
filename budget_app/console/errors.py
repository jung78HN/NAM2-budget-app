from functools import wraps
import sys
from typing import Callable


def guarded(fn: Callable[..., int]) -> Callable[..., int]:
    @wraps(fn)
    def wrapper(*args, **kwargs) -> int:
        try:
            return fn(*args, **kwargs)
        except (Exception, KeyboardInterrupt) as exc:
            reason = str(exc) or "입력이 중단되었습니다."
            print(f"[오류] {reason}\n[힌트] 입력값과 파일 경로를 확인하세요. 사용법은 -help로 확인하세요.", file=sys.stderr)
            return 1
    return wrapper
