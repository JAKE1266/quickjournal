"""速记日志存储与查询(JSON Lines 追加文件)。

行结构::

    {"timestamp": "2026-11-28 17:54:00", "text": "...", "tags": ["工作"]}

JSON Lines 天然适合追加:写操作只 append 一行,不重写整个文件。
查询函数全部为纯函数(注入条目列表即可测)。
"""

from __future__ import annotations

import json
from collections import OrderedDict
from datetime import date, datetime, timedelta
from pathlib import Path

DEFAULT_PATH = Path.home() / ".quickjournal" / "journal.jsonl"


def _now() -> datetime:
    """可被测试替换的时钟。"""
    return datetime.now()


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
    file = Path(path)
    file.parent.mkdir(parents=True, exist_ok=True)
    with open(file, "a", encoding="utf-8") as fp:
        fp.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read_entries(path) -> list:
    """读取全部条目;损坏行抛 ``ValueError`` 并带行号。"""
    file = Path(path)
    if not file.is_file():
        return []
    entries: list = []
    with open(file, encoding="utf-8") as fp:
        for line_no, line in enumerate(fp, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                entries.append({
                    "timestamp": str(data["timestamp"]),
                    "text": str(data["text"]),
                    "tags": list(data.get("tags", [])),
                })
            except (json.JSONDecodeError, KeyError) as exc:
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
    return [e for e in entries if e["timestamp"][:10] >= start]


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
