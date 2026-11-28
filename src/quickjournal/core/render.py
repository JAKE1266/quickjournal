"""渲染:日期分组 / 检索结果 / 统计(对齐借助同系列微库 cjktable)。"""

from __future__ import annotations

from quickjournal._vendor.cjktable import table as cjk_table

from quickjournal.core.journal import journal_stats


def render_grouped(entries: list, title: str) -> str:
    """按日期分组的速记列表。"""
    if not entries:
        return "(没有条目)"
    grouped = _group(entries)
    lines = [f"【{title}】"]
    for day, items in grouped.items():
        lines.append(f"◆ {day}")
        for entry in items:
            time_part = entry["timestamp"][11:19]
            tags = " ".join(f"#{tag}" for tag in entry["tags"])
            suffix = f"  {tags}" if tags else ""
            lines.append(f"  {time_part}  {entry['text']}{suffix}")
    return "\n".join(lines)


def _group(entries: list) -> dict:
    grouped: dict = {}
    for entry in entries:
        grouped.setdefault(entry["timestamp"][:10], []).append(entry)
    return grouped


def render_stats(entries: list, today) -> str:
    """统计摘要 → 对齐表格。"""
    stats = journal_stats(entries, today=today)
    rows = [
        ["总条数", stats["total"]],
        ["覆盖天数", stats["days"]],
        ["总字符数", stats["chars"]],
        ["今日条数", stats["today_count"]],
        ["今日字符数", stats["today_chars"]],
    ]
    return cjk_table(["指标", "值"], rows, aligns=["left", "right"])
