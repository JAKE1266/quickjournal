"""速记日志存储与查询(JSON Lines 追加文件)。

行结构::

    {"timestamp": "2026-11-28 17:54:00", "text": "...", "tags": ["工作"]}

JSON Lines 天然适合追加:写操作只 append 一行,不重写整个文件。
查询函数全部为纯函数(注入条目列表即可测)。
"""

from __future__ import annotations

import json
import os
import time
from collections import OrderedDict
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path

if os.name == "nt":
    import msvcrt
else:
    import fcntl

DEFAULT_PATH = Path.home() / ".quickjournal" / "journal.jsonl"


def _now() -> datetime:
    """可被测试替换的时钟。"""
    return datetime.now()


@contextmanager
def _locked(file: Path):
    file.parent.mkdir(parents=True, exist_ok=True)
    lock_path = file.with_name(file.name + ".lock")
    with lock_path.open("a+b", buffering=0) as lock_file:
        lock_file.seek(0, os.SEEK_END)
        while lock_file.tell() == 0:
            try:
                lock_file.write(b"\0")
                lock_file.flush()
            except PermissionError:
                time.sleep(0.01)
            lock_file.seek(0, os.SEEK_END)
        lock_file.seek(0)
        if os.name == "nt":
            while True:
                try:
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    time.sleep(0.01)
        else:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            lock_file.seek(0)
            if os.name == "nt":
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def _sync_parent(directory: Path) -> None:
    if os.name == "nt":
        return
    dir_fd = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)


def append_entry(path, text: str, *, tags: list | None = None,
                 created: datetime | None = None) -> dict:
    """追加一条速记并返回该条目。

    :param text: 内容(不能为空)
    :param tags: 标签列表(去重排序)
    :param created: 注入时间(缺省取当前时间)
    """
    text = str(text).strip()
    if not text:
        raise ValueError("内容不能为空")
    moment = created or _now()
    entry = {
        "timestamp": moment.replace(microsecond=0).isoformat(sep=" "),
        "text": text,
        "tags": sorted(set(tags or [])),
    }
    payload = (json.dumps(entry, ensure_ascii=False) + "\n").encode("utf-8")
    file = Path(path)
    with _locked(file):
        with file.open("ab") as fp:
            fp.write(payload)
            fp.flush()
            os.fsync(fp.fileno())
        _sync_parent(file.parent)
    return entry


def read_entries(path) -> list:
    """读取全部条目;损坏行抛 ``ValueError`` 并带行号。"""
    file = Path(path)
    if not file.is_file():
        return []
    entries: list = []
    with _locked(file), file.open(encoding="utf-8") as fp:
        for line_no, line in enumerate(fp, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                if not isinstance(data, dict):
                    raise ValueError("条目必须是 JSON 对象")
                timestamp = data["timestamp"]
                text = data["text"]
                tags = data.get("tags", [])
                if not isinstance(timestamp, str) or not isinstance(text, str):
                    raise ValueError("timestamp/text 必须是字符串")
                if not isinstance(tags, list) or not all(
                        isinstance(tag, str) for tag in tags):
                    raise ValueError("tags 必须是字符串列表")
                entries.append({
                    "timestamp": timestamp,
                    "text": text,
                    "tags": list(tags),
                })
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                raise ValueError(
                    f"日志文件第 {line_no} 行损坏:{line[:60]!r}({exc})") from exc
    return entries


def filter_day(entries: list, day: str) -> list:
    """按日期(YYYY-MM-DD)过滤:时间戳前缀匹配。"""
    day = str(day).strip()
    return [e for e in entries if e["timestamp"].startswith(day)]


def filter_recent(entries: list, days: int = 7, *, today: date | None = None) -> list:
    """最近 ``days`` 天(含今天)的条目。"""
    if days < 1:
        raise ValueError(f"days 至少为 1:{days}")
    today = today or _now().date()
    start = (today - timedelta(days=days - 1)).isoformat()
    end = today.isoformat()
    return [e for e in entries if start <= e["timestamp"][:10] <= end]


def search_entries(entries: list, query: str, *,
                   include_tags: bool = True) -> list:
    """子串检索(不区分大小写):匹配内容或标签。"""
    query = str(query).strip().lower()
    if not query:
        return list(entries)
    result = []
    for entry in entries:
        haystack = entry["text"].lower()
        if include_tags:
            haystack += " " + " ".join(entry["tags"]).lower()
        if query in haystack:
            result.append(entry)
    return result


def group_by_day(entries: list) -> "OrderedDict":
    """按日期分组(保持出现顺序),返回 ``{日期: [条目]}``。"""
    grouped: "OrderedDict" = OrderedDict()
    for entry in entries:
        day = entry["timestamp"][:10]
        grouped.setdefault(day, []).append(entry)
    return grouped


def journal_stats(entries: list, *, today: date | None = None) -> dict:
    """统计:总数 / 字符数 / 覆盖天数 / 今日条数与字符数。"""
    today = today or _now().date()
    days = {e["timestamp"][:10] for e in entries}
    today_entries = [e for e in entries if e["timestamp"][:10] == today.isoformat()]
    return {
        "total": len(entries),
        "chars": sum(len(e["text"]) for e in entries),
        "days": len(days),
        "today_count": len(today_entries),
        "today_chars": sum(len(e["text"]) for e in today_entries),
        "today": today.isoformat(),
    }
