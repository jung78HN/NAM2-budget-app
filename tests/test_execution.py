"""평가 항목 12 · 데코레이터 단독 동작과 실제 명령 연결 검사."""
import io
import json
import unittest
from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from budget_app.cli import main
from budget_app.console.execution import CommandRun, log_execution, measure_time


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.log = self.root / "execution.log"
        self.run_info = CommandRun(Namespace(cmd="list"), self.root)

    def invoke(self, *args):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as errors:
            code = main(["--data-dir", str(self.root), *args])
        return code, errors.getvalue()

    def test_timer_alone_preserves_result(self):
        @measure_time
        def example(run):
            return 42

        with patch("budget_app.console.execution.perf_counter_ns", side_effect=[100, 350]):
            self.assertEqual(example(self.run_info), 42)
        self.assertEqual(self.run_info.elapsed_ns, 250)
        self.assertFalse(self.log.exists())
        self.assertEqual(example.__name__, "example")

    def test_logger_alone_preserves_exception(self):
        @log_execution
        def example(run):
            raise ValueError("private-message")

        with self.assertRaisesRegex(ValueError, "private-message"):
            example(self.run_info)
        raw = self.log.read_text(encoding="utf-8")
        self.assertEqual(json.loads(raw)["status"], "error")
        self.assertNotIn("private-message", raw)
        self.assertNotIn("elapsed_ms", json.loads(raw))

    def test_commands_append_success_and_failure_with_timing(self):
        self.assertEqual(self.invoke("budget", "set", "--month", "2027-01", "--amount", "123456")[0], 0)
        self.assertEqual(self.invoke("search", "--q", "private-query")[0], 0)
        code, error = self.invoke("delete", "--id", "private-id")
        self.assertEqual(code, 1)
        self.assertIn("[힌트]", error)
        self.assertNotIn("Traceback", error)
        raw = self.log.read_text(encoding="utf-8")
        records = [json.loads(line) for line in raw.splitlines()]
        self.assertEqual([(r["command"], r["status"]) for r in records],
                         [("budget set", "success"), ("search", "success"), ("delete", "error")])
        for record in records:
            self.assertEqual(set(record), {"finished_at", "command", "status", "elapsed_ms"})
            self.assertGreaterEqual(record["elapsed_ms"], 0)
        self.assertNotIn("private-", raw)

    def test_interruption_is_timed_and_reported(self):
        with patch("budget_app.cli.execute", side_effect=KeyboardInterrupt):
            code, error = self.invoke("add")
        self.assertEqual(code, 1)
        self.assertIn("중단", error)
        entry = json.loads(self.log.read_text(encoding="utf-8"))
        self.assertEqual(entry["status"], "error")
        self.assertGreaterEqual(entry["elapsed_ms"], 0)

    def test_log_write_failure_does_not_change_command_result(self):
        self.log.mkdir()
        code, warning = self.invoke("budget", "set", "--month", "2027-01", "--amount", "5000")
        self.assertEqual(code, 0)
        self.assertIn("[경고]", warning)
        saved = json.loads((self.root / "budgets.jsonl").read_text(encoding="utf-8"))
        self.assertEqual(saved["amount"], 5000)
        code, error = self.invoke("delete", "--id", "missing")
        self.assertEqual(code, 1)
        self.assertIn("없는 데이터", error)
