"""한 번에 한 묶음씩 정렬하고 임시 JSONL을 병합한다."""
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Iterable, Iterator

from .models import Transaction
from .services.transactions import Transactions, key, merge
from .storage import Store


def import_sorted(source: Iterator[Transaction], target: Transactions, root_dir: Path,
                  batch_size: int = 1000) -> int:
    if batch_size < 1:
        raise ValueError("묶음 크기는 양수여야 합니다.")
    # 임시 JSONL 묶음을 이진 병합해 한 번에 여는 파일 수를 제한한다.
    with TemporaryDirectory(dir=root_dir) as folder:
        runs: dict[int, Store] = {}
        count = 0
        while batch := list(islice(source, batch_size)):
            count += len(batch)
            level = 0
            batch.reverse()
            items: Iterable[Transaction] = sorted(batch, key=key, reverse=True)
            consumed = []
            while level in runs:
                older = runs.pop(level)
                consumed.append(older)
                items = merge(items, older.transactions())
                level += 1
            root = Path(folder) / str(count)
            root.mkdir()
            run = Store(root)
            run.save(items)
            for older in consumed:
                older.path("transactions").unlink()
            runs[level] = run
        if count:
            sources = [runs[i].transactions() for i in sorted(runs)]
            target.insert_sorted(merge(*sources), count)
        return count
