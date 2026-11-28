"""存储、过滤/分组/检索纯函数测试(注入时间保证确定性)。"""

import json
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest import mock

from quickjournal.core.journal import (append_entry, filter_day, filter_recent,
                                       group_by_day, journal_stats, read_entries,
                                       search_entries)

DAY1 = datetime(2026, 11, 27, 9, 30, 0)
DAY2 = datetime(2026, 11, 28, 18, 0, 0)
TODAY = date(2026, 11, 28)


class JournalTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "journal.jsonl"

    def test_append_and_read(self):
        e1 = append_entry(self.path, "第一条", tags=["工作"], created=DAY1)
        e2 = append_entry(self.path, "第二条", created=DAY2)
        self.assertEqual(e1["timestamp"], "2026-11-27 09:30:00")
        self.assertEqual(e1["tags"], ["工作"])
        entries = read_entries(self.path)
        self.assertEqual([e["text"] for e in entries], ["第一条", "第二条"])

    def test_append_creates_parent_dirs(self):
        nested = self.path.parent / "deep" / "journal.jsonl"
        append_entry(nested, "x", created=DAY1)
        self.assertTrue(nested.is_file())

    def test_empty_text_rejected(self):
        with self.assertRaises(ValueError):
            append_entry(self.path, "   ")

    def test_tags_dedup_sorted(self):
        e = append_entry(self.path, "x", tags=["b", "a", "b"], created=DAY1)
        self.assertEqual(e["tags"], ["a", "b"])

    def test_corrupt_line_reports(self):
        append_entry(self.path, "ok", created=DAY1)
        self.path.write_text('{"timestamp": "2026-11-28 09:00:00", "text": "好"}\n'
                             '{broken json}\n', encoding="utf-8")
        with self.assertRaises(ValueError) as ctx:
            read_entries(self.path)
        self.assertIn("第 2 行", str(ctx.exception))

    def test_filter_day(self):
        append_entry(self.path, "a", created=DAY1)
        append_entry(self.path, "b", created=DAY2)
        hits = filter_day(read_entries(self.path), "2026-11-27")
        self.assertEqual([e["text"] for e in hits], ["a"])

    def test_filter_recent(self):
        append_entry(self.path, "old", created=datetime(2026, 11, 10, 8, 0))
        append_entry(self.path, "a", created=DAY1)
        append_entry(self.path, "b", created=DAY2)
        entries = read_entries(self.path)
        recent = filter_recent(entries, days=7, today=TODAY)
        self.assertEqual([e["text"] for e in recent], ["a", "b"])
        with self.assertRaises(ValueError):
            filter_recent(entries, days=0)

    def test_filter_recent_excludes_future(self):
        append_entry(self.path, "明天", created=datetime(2026, 11, 29, 8, 0))
        recent = filter_recent(read_entries(self.path), days=7, today=TODAY)
        self.assertEqual(recent, [])

    def test_append_fsyncs_file(self):
        with mock.patch("quickjournal.core.journal.os.fsync") as fsync:
            append_entry(self.path, "持久化", created=DAY1)
        self.assertGreaterEqual(fsync.call_count, 1)

    def test_invalid_entry_shapes_report_line(self):
        invalid_lines = [
            "null",
            "[]",
            '{"timestamp": 1, "text": "x"}',
            '{"timestamp": "2026-11-28", "text": "x", "tags": "工作"}',
        ]
        for line in invalid_lines:
            with self.subTest(line=line):
                self.path.write_text(line + "\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "第 1 行损坏"):
                    read_entries(self.path)

    def test_concurrent_appends_preserve_every_entry(self):
        worker_count = 8
        gate = self.path.with_name("gate")
        ready_dir = self.path.parent / "ready"
        ready_dir.mkdir()
        script = """
import sys
import time
from pathlib import Path
from quickjournal.core.journal import append_entry
path, label, ready, gate = sys.argv[1:]
Path(ready).touch()
while not Path(gate).exists():
    time.sleep(0.01)
append_entry(path, label + ":" + "x" * 32768, tags=[label])
"""
        processes = []
        try:
            for index in range(worker_count):
                label = f"worker-{index}"
                processes.append(subprocess.Popen(
                    [sys.executable, "-c", script, str(self.path), label,
                     str(ready_dir / label), str(gate)],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                ))
            deadline = time.monotonic() + 20
            while not all((ready_dir / f"worker-{i}").exists()
                          for i in range(worker_count)):
                if time.monotonic() >= deadline:
                    self.fail("并发写入进程未就绪")
                time.sleep(0.01)
            gate.touch()
            results = [process.communicate(timeout=30) for process in processes]
            for process, (_, stderr) in zip(processes, results):
                self.assertEqual(process.returncode, 0, stderr)
            entries = read_entries(self.path)
            self.assertEqual(len(entries), worker_count)
            self.assertEqual({entry["tags"][0] for entry in entries},
                             {f"worker-{i}" for i in range(worker_count)})
            self.assertEqual(list(self.path.parent.glob("*.jsonl.tmp")), [])
        finally:
            for process in processes:
                if process.poll() is None:
                    process.kill()
                process.wait()

    def test_search_case_insensitive_with_tags(self):
        append_entry(self.path, "今天写代码", tags=["python"], created=DAY1)
        entries = read_entries(self.path)
        self.assertEqual(len(search_entries(entries, "PYTHON")), 1)   # 标签,不区分大小写
        self.assertEqual(search_entries(entries, "PYTHON", include_tags=False), [])
        self.assertEqual(len(search_entries(entries, "写代码")), 1)    # 内容命中

    def test_group_by_day(self):
        append_entry(self.path, "a", created=DAY1)
        append_entry(self.path, "b", created=DAY2)
        append_entry(self.path, "c", created=DAY1)
        grouped = group_by_day(read_entries(self.path))
        self.assertEqual(list(grouped), ["2026-11-27", "2026-11-28"])
        self.assertEqual(len(grouped["2026-11-27"]), 2)

    def test_stats(self):
        append_entry(self.path, "你好世界", created=DAY1)
        append_entry(self.path, "今天的事", created=DAY2)
        stats = journal_stats(read_entries(self.path), today=TODAY)
        self.assertEqual(stats["total"], 2)
        self.assertEqual(stats["days"], 2)
        self.assertEqual(stats["today_count"], 1)
        self.assertEqual(stats["today_chars"], 4)


if __name__ == "__main__":
    unittest.main()
