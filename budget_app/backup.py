"""저장 파일의 복사와 ZIP 무결성 검증."""
from datetime import datetime
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

from .storage import FILES, Store


def backup(store: Store) -> Path:
    folder = store.root / "backups"
    folder.mkdir(exist_ok=True)
    path = folder / datetime.now().strftime("backup_%Y%m%d_%H%M%S_%f.zip")
    with NamedTemporaryFile(dir=folder, delete=False) as temp:
        tmp = Path(temp.name)
    try:
        with ZipFile(tmp, "w", ZIP_DEFLATED) as archive:
            for name in FILES:
                archive.write(store.path(name), store.path(name).name)
        with ZipFile(tmp) as archive:
            if archive.testzip():
                raise ValueError("백업 검증 실패")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
    return path
