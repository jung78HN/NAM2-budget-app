import csv
import io
import re
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
from budget_app.cli import main
from budget_app.storage import Store, exclusive

HEADER = "date,type,category,amount,memo,tags\n"
FOOD = "2027-01-10 expense food 5000 점심 간식,분식"


class TestLedger(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "my data"
        self.file = self.data / "transactions.jsonl"

    def call(self, cmd, answers="", fail=False):
        output = io.StringIO()
        with patch("sys.stdin", io.StringIO(answers.replace(" ", "\n") + "\n")), redirect_stdout(output), redirect_stderr(output):
            args = cmd.split() if isinstance(cmd, str) else cmd
            code = main(["--data-dir", str(self.data)] + args)
        text = output.getvalue()
        self.assertEqual(code, int(fail), text)
        self.assertNotIn("Traceback", text)
        if fail:
            self.assertIn("[힌트]", text)
        return text

    def add(self, answers=FOOD):
        return re.search(r"TX-\w+", self.call("add", answers))[0]

    def test_first_run(self):
        self.assertIn("데이터 없음", self.call("list"))
        self.assertEqual(len(list(self.data.glob("*.jsonl"))), 5)
        self.assertIn("food", self.call("category list"))
        self.assertIn("데이터 없음", self.call("summary -month 2027-02"))

    def test_sequence(self):
        first = self.add()
        self.assertEqual(first, "TX-000001")
        self.call(f"delete --id {first}")
        self.assertEqual(self.add(), "TX-000002")
        self.call("repeat add -day 1", "expense rent 500 월세 정기")
        self.call("repeat run -month 2027-01")
        self.assertIn("TX-000003", self.call("list"))
        path = self.root / "batch.csv"
        path.write_text(HEADER + "2027-01-01,expense,food,10,x,y\n" * 2, encoding="utf8")
        self.call(["import", "--from", str(path)])
        self.assertEqual(set(re.findall(r"TX-\w+", self.call("list"))),
                         {f"TX-{i:06d}" for i in range(2, 6)})
        self.assertEqual(self.add(), "TX-000006")

    def test_crud(self):
        uid = self.add()
        other = self.add("2027-01-11 income allowance 70000 용돈 월초")
        self.assertIn(other, self.call("list -limit 1"))
        self.call(f"update -id {uid} --date 2027-02-01 -amount 6000 -tags 새태그")
        text = self.call("list --limit 1")
        for expected in (uid, "6,000", "점심", "새태그"):
            self.assertIn(expected, text)
        self.assertNotIn(other, text)
        self.call(f"delete --id {uid}")
        self.assertNotIn(uid, self.call("list"))
        self.assertIn(other, self.call("list"))
        self.call(f"delete --id {uid}", fail=True)
        self.call(f"update --id {uid} -memo x", fail=True)

    def test_invalid(self):
        for value in ("2027-02-29", "2027-01-01 other", "2027-01-01 income xxx",
                      FOOD.replace("5000", "0"), FOOD.replace("5000", "-1"), FOOD.replace("5000", "1.5")):
            self.call("add", value, True)
        self.assertEqual(self.file.stat().st_size, 0)
        for cmd in ("list --limit 0", "summary -month 2027-13", "summary -month 2027-01 -top -1",
                    "search -from 2027-03-10 --to 2027-03-01", "budget set --month 2027-01 --amount 0"):
            self.call(cmd, fail=True)

    def test_search(self):
        uid = self.add()
        self.add(FOOD.replace("01-10", "01-09"))
        self.add(FOOD.replace("점심", "저녁"))
        text = self.call("search -from 2027-01-10 --to 2027-01-10 -type expense -category food -q 점 -tag 분식")
        self.assertIn(uid, text)
        self.assertIn("총 1건", text)
        self.assertIn("데이터 없음", self.call("search -tag 분"))

    def test_summary(self):
        self.add("2027-01-01 income allowance 70000 용돈 월초")
        self.add()
        self.add(FOOD.replace("food 5000", "transport 95000"))
        self.call("budget set --month 2027-01 --amount 100000")
        self.assertIn("100,000", self.call("budget show -month 2027-01"))
        self.assertNotIn("경고", self.call("summary --month 2027-01"))
        self.add()
        text = self.call("summary -month 2027-01 --top 1")
        for word in ("70,000", "105,000", "-35,000", "105.0%", "경고", "transport"):
            self.assertIn(word, text)
        self.assertNotIn("food", text)

    def test_category(self):
        self.call("category add", "간식")
        self.call("category add -name 간식", fail=True)
        uid = self.add(FOOD.replace("food", "간식"))
        self.call("category remove -name 간식", fail=True)
        self.call(f"delete -id {uid}")
        self.call("category remove", "간식")
        self.assertNotIn("간식", self.call("category list"))

    def test_csv(self):
        self.add()
        out = str(self.root / "export.csv")
        self.call(["export", "--out", out], fail=True)
        self.call(["export", "--out", out, "-month", "2027-01"])
        with open(out, encoding="utf8") as stream:
            self.assertEqual(list(csv.reader(stream))[1][-1], "간식,분식")
        self.assertIn("imported=1", self.call(["import", "-from", out]))
        self.assertIn("총 2건", self.call("list"))
        self.call(["export", "--out", out, "-month", "2027-01"], fail=True)
        self.call(["export", "--out", out+"2.csv", "-from", "2027-01-10", "-to", "2027-01-10"])

    def test_multi_batch(self):
        path = self.root / "big.csv"
        rows = "".join(f"2027-01-{i%28+1:02},expense,food,10,x,y\n" for i in range(4030))
        path.write_text(HEADER + rows, encoding="utf8")
        self.assertIn("4030", self.call(["import", "--from", str(path)]))
        dates = [t.date for t in Store(self.data).transactions()]
        self.assertEqual(dates, sorted(dates, reverse=True))
        self.assertEqual(len(dates), 4030)
        before = self.file.read_bytes()
        path.write_text(HEADER + rows + "2027-02-01,expense,food,-1,x,y\n", encoding="utf8")
        self.call(["import", "--from", str(path)], fail=True)
        self.assertEqual(before, self.file.read_bytes())

    def test_atomic(self):
        uid = self.add()
        before = self.file.read_bytes()
        with patch("budget_app.storage.os.replace", side_effect=OSError("실패")):
            self.call(f"delete -id {uid}", fail=True)
            self.call(f"update -id {uid} -amount 100", fail=True)
        self.assertEqual(before, self.file.read_bytes())
        self.assertFalse(list(self.data.glob("*.tmp")))

    def test_repeat(self):
        rid = re.search("R-\\w+", self.call("repeat add -day 31", "expense rent 30000 월세 정기"))[0]
        self.assertIn(rid, self.call("repeat list"))
        self.call("category remove --name rent", fail=True)
        self.call("repeat run --month 2028-02")
        self.assertIn("0 건", self.call("repeat run -month 2028-02"))
        self.assertIn("2028-02-29", self.call("list"))
        self.call("repeat remove -id " + rid)
        self.assertIn("0 건", self.call("repeat run -month 2028-03"))

    def test_backup(self):
        self.add()
        self.call("backup")
        with ZipFile(next(self.data.glob("backups/backup_*.zip"))) as z:
            self.assertEqual(len(z.namelist()), 5)
            self.assertEqual(z.read(self.file.name), self.file.read_bytes())

    def test_lock(self):
        with exclusive(self.data):
            self.call("list", fail=True)

    def test_stream(self):
        self.add()
        with self.file.open("a") as f:
            f.write("bad json\n")
        self.assertIn("점심", self.call("list -limit 1"))
        before = self.file.read_bytes()
        self.call("add", FOOD, True)
        self.assertEqual(before, self.file.read_bytes())

    def test_help(self):
        for name in ("", "list", "add", "search", "category list", "category add", "category remove",
                     "budget set", "budget show", "summary", "export", "import", "update", "delete",
                     "backup", "repeat run", "repeat add", "repeat list", "repeat remove", "category", "repeat", "budget"):
            for flag in ("-help", "--help"):
                with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as result:
                    main(name.split()+[flag])
                self.assertEqual(result.exception.code, 0)
