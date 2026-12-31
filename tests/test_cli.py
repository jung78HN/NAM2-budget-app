"""실제 터미널 명령을 실행하는 NAM2 통합 테스트."""

import csv
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from budget_app.formatting import cell_width
from budget_app.service import LedgerService
from budget_app.storage import LedgerStore


class LedgerCliTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.data = self.root / "data"

    def command(self, *args: str, prompts: str = "", code: int = 0) -> str:
        result = subprocess.run(
            [sys.executable, "-m", "budget_app", "-data-dir", str(self.data), *args],
            input=prompts, text=True, encoding="utf-8", capture_output=True,
            env=dict(os.environ, PYTHONUTF8="1"), timeout=15,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout if code == 0 else result.stderr

    def add(self, date: str, kind: str = "expense", category: str = "food",
            amount: int = 15000, memo: str = "점심") -> str:
        output = self.command("add", prompts=f"{date}\n{kind}\n{category}\n{amount}\n{memo}\nmeal,lunch\n")
        match = re.search(r"id=(TX-[0-9a-f]{32})", output)
        self.assertIsNotNone(match)
        return match.group(1)

    def csv_file(self, *rows: tuple[str, ...]) -> Path:
        path = self.root / "input.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(["date", "type", "category", "amount", "memo", "tags"])
            writer.writerows(rows)
        return path

    def test_add_and_list_persist_sorted_with_limit(self) -> None:
        newest = self.add("2024-01-15")
        oldest = self.add("2024-01-14")
        output = self.command("list", "-limit", "1")
        self.assertIn(newest, output)
        self.assertNotIn(oldest, output)
        for name in ("transactions", "categories", "budgets"):
            self.assertTrue((self.data / f"{name}.jsonl").is_file())

    def test_search_applies_all_filters_and_sorts(self) -> None:
        recent = self.add("2024-01-31")
        early = self.add("2024-01-01")
        outside = self.add("2024-02-01")
        other_type = self.add("2024-01-10", "income", "food")
        other_memo = self.add("2024-01-10", memo="아침")
        output = self.command("search", "-from", "2024-01-01", "--to", "2024-01-31",
                              "-category", "food", "-type", "expense", "-q", "점심", "-tag", "MEAL")
        self.assertLess(output.index(recent), output.index(early))
        for key in (outside, other_type, other_memo):
            self.assertNotIn(key, output)

    def test_summary_budget_and_empty_month(self) -> None:
        self.add("2024-01-14", "income", "salary", 50000)
        self.add("2024-01-15")
        self.add("2024-01-16", category="transport", amount=1000)
        self.command("budget", "set", "--month", "2024-01", "--amount", "10000")
        self.assertIn("10,000원", self.command("budget", "get", "-month", "2024-01"))
        result = self.command("summary", "-month", "2024-01", "-top", "1")
        for expected in ("50,000원", "16,000원", "34,000원", "160.0%", "예산 초과", "1) food"):
            self.assertIn(expected, result)
        self.assertNotIn("transport", result)
        self.assertIn("데이터 없음", self.command("summary", "-month", "2024-02"))

    def test_categories_update_and_delete(self) -> None:
        self.command("category", "add", prompts="간식\n")
        self.assertIn("간식", self.command("category", "list"))
        snack = self.add("2024-01-10", category="간식")
        self.add("2024-01-15")
        self.assertIn("사용하는 거래", self.command("category", "remove", prompts="간식\n", code=2))
        self.command("update", "--id", snack, "--date", "2024-01-31", "-category", "food", "-amount", "12000")
        self.assertIn(snack, self.command("list", "-limit", "1"))
        self.assertIn("12,000원", self.command("list", "-limit", "1"))
        self.command("category", "remove", prompts="간식\n")
        self.command("delete", "--id", snack)
        self.assertNotIn(snack, self.command("list"))
        for action in ("delete", "update"):
            args = ["-amount", "12"] if action == "update" else []
            self.assertIn("없습니다", self.command(action, "-id", snack, *args, code=2))

    def test_csv_round_trip(self) -> None:
        source = self.csv_file(("2024-01-10", "expense", "food", "15000", "점심, 간식\n메모", "meal,lunch"),
                               ("2024-02-01", "income", "salary", "50000", "", ""))
        self.assertIn("imported=2", self.command("import", "--from", str(source)))
        month_output = self.root / "jan.csv"
        range_output = self.root / "range.csv"
        self.command("export", "--out", str(month_output), "-month", "2024-01")
        self.command("export", "-out", str(range_output), "-from", "2024-01-10", "-to", "2024-01-10")
        self.assertEqual(month_output.read_bytes(), range_output.read_bytes())
        with month_output.open(encoding="utf-8", newline="") as exported:
            rows = list(csv.DictReader(exported))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["memo"], "점심, 간식\n메모")
        self.assertEqual(rows[0]["tags"], "meal,lunch")
        self.assertIn("imported=1", self.command("import", "-from", str(month_output)))

    def test_invalid_import_keeps_original_and_export_protects_it(self) -> None:
        self.add("2024-01-15")
        ledger = self.data / "transactions.jsonl"
        before = ledger.read_bytes()
        invalid = self.csv_file(("2024-01-10", "expense", "food", "2000", "", ""),
                                ("2024-01-11", "expense", "unknown", "3000", "", ""))
        self.assertIn("3행", self.command("import", "-from", str(invalid), code=2))
        self.assertIn("저장 파일", self.command("export", "-month", "2024-01", "-out", str(ledger), code=2))
        self.assertEqual(before, ledger.read_bytes())

    def test_validation_and_help(self) -> None:
        for fields in (
            "2024-02-30\nexpense\nfood\n1000\n\n\n",
            "2024-02-29\nbad\nfood\n1000\n\n\n",
            "2024-02-29\nexpense\nfood\n-1\n\n\n",
            "2024-02-29\nexpense\nfood\n0\n\n\n",
            "2024-02-29\nexpense\nunknown\n1000\n\n\n",
        ):
            self.assertIn("[오류]", self.command("add", prompts=fields, code=2))
        self.assertIn("데이터 없음", self.command("list"))
        self.assertIn("[힌트]", self.command("delete", code=2))
        self.assertIn("-month", self.command("export", "-out", "unused.csv", code=2))
        self.assertIn("올바른 월", self.command("summary", "-month", "2024-13", code=2))
        for command in ("add", "list", "search", "summary", "budget", "budget set", "budget get",
                        "category", "category add", "category list", "category remove",
                        "update", "delete", "import", "export", "backup", "recurring",
                        "recurring add", "recurring list", "recurring remove", "recurring generate"):
            self.assertIn("-help", self.command(*command.split(), "-help"))

    def test_timestamped_backup_can_open_as_another_ledger(self) -> None:
        transaction_id = self.add("2024-02-15")
        self.command("budget", "set", "-month", "2024-02", "-amount", "20000")
        self.command("recurring", "add", "-day", "20", "-type", "income",
                     "-category", "salary", "-amount", "50000")
        for _ in range(2):
            self.assertIn("[백업 완료]", self.command("backup"))
        backups = sorted((self.data / "backups").glob("*.zip"))
        self.assertEqual(len(backups), 2)
        self.assertRegex(backups[0].name, r"^ledger-\d{8}T\d{12}Z-[0-9a-f]{8}\.zip$")
        restore = self.root / "restore"
        with ZipFile(backups[0]) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(set(archive.namelist()),
                             {"transactions.jsonl", "categories.jsonl", "budgets.jsonl", "recurring.jsonl"})
            for name in archive.namelist():
                self.assertEqual(archive.read(name), (self.data / name).read_bytes())
            archive.extractall(restore)
        self.data = restore
        self.assertIn(transaction_id, self.command("list"))
        self.assertIn("20,000원", self.command("budget", "get", "-month", "2024-02"))
        self.assertIn("50,000원", self.command("recurring", "list"))

    def test_recurring_month_end_and_retry(self) -> None:
        self.command("category", "add", prompts="월세\n")
        created = self.command("recurring", "add", "-day", "31", "-type", "expense",
                               "-category", "월세", "-amount", "30000", "-memo", "월세")
        rule_id = created.split("id=")[1].strip()
        self.assertIn(rule_id, self.command("recurring", "list"))
        self.assertIn("반복 규칙", self.command("category", "remove", prompts="월세\n", code=2))
        self.assertIn("생성 1건", self.command("recurring", "generate", "-month", "2024-02"))
        self.assertIn("2024-02-29", self.command("list"))
        self.assertIn("생성 0건, 기존 1건", self.command("recurring", "generate", "-month", "2024-02"))
        self.assertIn("생성 1건", self.command("recurring", "generate", "-month", "2025-02"))
        self.assertIn("2025-02-28", self.command("list"))
        self.command("recurring", "remove", "-id", rule_id)
        self.assertIn("데이터 없음", self.command("recurring", "list"))
        self.assertIn("2024-02-29", self.command("list"))

    def test_table_alignment_and_streaming_limit(self) -> None:
        self.command("category", "add", prompts="간식\n")
        self.add("2024-02-01", category="간식", memo="가나다라마바사아")
        self.add("2024-01-01", category="food")
        lines = self.command("list").splitlines()
        expected = [sum(map(cell_width, lines[0][:index]))
                    for index, character in enumerate(lines[0]) if character == "|"]
        for line in lines[2:]:
            separators = [sum(map(cell_width, line[:index]))
                          for index, character in enumerate(line) if character == "|"]
            self.assertEqual(separators, expected)
        ledger = self.data / "transactions.jsonl"
        with ledger.open("ab") as target:
            target.write(b"invalid tail\n")
        self.assertIn("2024-02-01", self.command("list", "-limit", "1"))
        self.assertIn("3행", self.command("search", "-q", "없음", code=1))

    def test_failed_update_and_delete_preserve_original(self) -> None:
        transaction_id = self.add("2024-02-01")
        ledger = self.data / "transactions.jsonl"
        original = ledger.read_bytes()
        store = LedgerStore(self.data)
        service = LedgerService(store)
        with store.locked():
            with patch("budget_app.storage.os.replace", side_effect=OSError("injected failure")):
                with self.assertRaises(OSError):
                    service.update(transaction_id, {"amount": "99"})
                self.assertEqual(ledger.read_bytes(), original)
                with self.assertRaises(OSError):
                    service.delete(transaction_id)
                self.assertEqual(ledger.read_bytes(), original)
        self.assertFalse(any(path.name.startswith("tmp") for path in self.data.iterdir()))
