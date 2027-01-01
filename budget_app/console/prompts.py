from ..validation import day, positive


def prompt(categories: set[str], recurring: bool = False) -> dict[str, str]:
    fields = {}
    if not recurring:
        fields["date"] = day(input("날짜(YYYY-MM-DD): ").strip())
    fields["type"] = input("타입(income/expense): ").strip()
    if fields["type"] not in ("income", "expense"):
        raise ValueError("income 또는 expense를 입력하세요.")
    print("등록 목록:", ", ".join(sorted(categories)))
    fields["category"] = input("카테고리: ").strip()
    if fields["category"] not in categories:
        raise ValueError("미등록 카테고리입니다. category add로 등록하세요.")
    fields["amount"] = str(positive(input("금액(양수): ").strip()))
    fields["memo"] = input("메모(선택): ")
    fields["tags"] = input("태그(쉼표 구분, 선택): ")
    return fields
