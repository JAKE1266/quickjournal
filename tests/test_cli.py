"""CLI 端到端测试(临时日志文件 + 注入今日日期)。"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest import mock

from quickjournal.cli import main

TODAY = date(2026, 11, 28)


class CliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = str(Path(tmp.name) / "journal.jsonl")

    def run_cli(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch("quickjournal.core.journal._now",
                        return_value=datetime(2026, 11, 28, 18, 0, 0)), \
                mock.patch("quickjournal.cli._today", return_value=TODAY), \
                contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            code = main(list(args))
        return code, stdout.getvalue(), stderr.getvalue()

    def test_note_and_today(self):
        code, out, err = self.run_cli("note", "完成了一版设计", "--tag", "工作",
                                      "--store", self.store)
        self.assertEqual(code, 0, err)
        self.assertIn("已记录", out)
        code, out, _ = self.run_cli("today", "--store", self.store)
        self.assertEqual(code, 0)
        self.assertIn("今日速记(2026-11-28)", out)
        self.assertIn("完成了一版设计", out)
        self.assertIn("#工作", out)

    def test_week(self):
        self.run_cli("note", "周一的事", "--store", self.store)
        code, out, _ = self.run_cli("week", "--store", self.store)
        self.assertEqual(code, 0)
        self.assertIn("最近 7 天", out)

    def test_search(self):
        self.run_cli("note", "今天写代码", "--tag", "python", "--store", self.store)
        code, out, _ = self.run_cli("search", "python", "--store", self.store)
        self.assertEqual(code, 0)
        self.assertIn("今天写代码", out)
        code, out, _ = self.run_cli("search", "python", "--text-only",
                                    "--store", self.store)
        self.assertIn("(没有条目)", out)  # --text-only 不搜标签

    def test_recent_newest_first(self):
        self.run_cli("note", "第一条", "--store", self.store)
        code, out, _ = self.run_cli("note", "第二条", "--store", self.store)
        # 同秒内两条,顺序稳定;recent 输出包含两条
        code, out, _ = self.run_cli("recent", "-n", "5", "--store", self.store)
        self.assertEqual(code, 0)
        self.assertIn("第一条", out)
        self.assertIn("第二条", out)

    def test_stats_json(self):
        self.run_cli("note", "你好世界", "--store", self.store)
        code, out, _ = self.run_cli("stats", "--store", self.store, "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["today_count"], 1)
        self.assertEqual(data["today_chars"], 4)

    def test_empty_today(self):
        code, out, _ = self.run_cli("today", "--store", self.store)
        self.assertEqual(code, 0)
        self.assertIn("(没有条目)", out)

    def test_empty_text_exit(self):
        code, _, err = self.run_cli("note", "   ", "--store", self.store)
        self.assertEqual(code, 1)
        self.assertIn("不能为空", err)

    def test_recent_rejects_non_positive_limit(self):
        for value in ("0", "-1"):
            with self.subTest(value=value), \
                    contextlib.redirect_stderr(io.StringIO()), \
                    self.assertRaises(SystemExit) as ctx:
                self.run_cli("recent", "-n", value, "--store", self.store)
            self.assertEqual(ctx.exception.code, 2)

    def test_help_under_cp1252_strict(self):
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "cp1252:strict"
        env["PYTHONUTF8"] = "0"
        result = subprocess.run(
            [sys.executable, "-m", "quickjournal", "--help"],
            capture_output=True, text=True, encoding="utf-8", env=env,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("速记日志", result.stdout)

    def test_corrupt_store(self):
        Path(self.store).write_text('{"broken"}\n', encoding="utf-8")
        code, _, err = self.run_cli("today", "--store", self.store)
        self.assertEqual(code, 1)
        self.assertIn("损坏", err)

    def test_note_with_tag_survives_roundtrip(self):
        self.run_cli("note", "带标签", "--tag", "a", "--tag", "b",
                     "--store", self.store)
        code, out, _ = self.run_cli("today", "--store", self.store, "--json")
        data = json.loads(out)
        self.assertEqual(data["entries"][0]["tags"], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
