"""날짜, 월, 양의 정수 및 태그의 공통 입력 규칙."""
from datetime import date
import re


def day(value: str) -> str:
    try:
        if date.fromisoformat(value).isoformat() == value:
            return value
    except ValueError:
        pass
    raise ValueError("날짜가 올바르지 않습니다. 예: 2027-01-15")


def month(value: str) -> str:
    try:
        day(value + "-01")
    except ValueError:
        raise ValueError("월을 YYYY-MM 형식으로 입력하세요.")
    return value


def positive(value: str | int) -> int:
    if not re.fullmatch(r"[0-9]+", str(value)) or int(value) <= 0:
        raise ValueError("금액과 개수는 0보다 큰 정수로 입력하세요.")
    return int(value)


def tags(value: str) -> list[str]:
    return [x.strip() for x in value.split(",") if x.strip()]
