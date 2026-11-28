"""quickjournal —— 零依赖的速记日志命令行工具(JSON Lines 追加存储)。

::

    from quickjournal import append_entry, search_entries

    append_entry("journal.jsonl", "完成了一版设计", tags=["工作"])
"""

from quickjournal.core.journal import (append_entry, filter_day,
                                       filter_recent, group_by_day,
                                       journal_stats, read_entries,
                                       search_entries)

__version__ = "1.0.1"

__all__ = [
    "append_entry",
    "filter_day",
    "filter_recent",
    "group_by_day",
    "journal_stats",
    "read_entries",
    "search_entries",
    "__version__",
]
