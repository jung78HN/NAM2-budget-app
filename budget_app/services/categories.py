"""카테고리 등록과 참조 중인 항목 보호."""
from ..storage import Store


class Categories:
    def __init__(self, store: Store):
        self.db = store

    @property
    def names(self) -> set[str]:
        return self.db.category_names()

    def change(self, action: str, name: str) -> None:
        names = self.names
        if not name or not name.isprintable():
            raise ValueError("카테고리명을 입력하세요.")
        if action == "add":
            if name in names:
                raise ValueError("이미 등록된 카테고리입니다.")
            names.add(name)
        elif action == "remove":
            if name not in names:
                raise ValueError("없는 카테고리입니다.")
            if any(t.category == name for t in self.db.transactions()) or any(
                    r["category"] == name for r in self.db.rules()):
                raise ValueError("사용 중인 카테고리입니다. 거래와 반복 규칙을 확인하세요.")
            names.remove(name)
        else:
            raise ValueError("알 수 없는 카테고리 명령입니다.")
        self.db.save_categories(names)
