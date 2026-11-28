"""quickjournal 命令行入口。

::

    quickjournal note "完成了一版设计" --tag 工作
    quickjournal today
    quickjournal week
    quickjournal search 设计
    quickjournal recent -n 5
    quickjournal stats
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta

from . import __version__
from .core.journal import (append_entry, filter_day, filter_recent,
                           read_entries, search_entries)
from .core.render import render_grouped, render_stats


def _read(args) -> list:
    entries = read_entries(args.store)
    return entries


def cmd_note(args) -> int:
    entry = append_entry(args.store, args.text, tags=args.tag)
    tags = " ".join(f"#{tag}" for tag in entry["tags"])
    print(f"[OK] 已记录 {entry['timestamp']}"
          + (f" {tags}" if tags else ""))
    return 0


def cmd_today(args) -> int:
    entries = _read(args)
    day = _today().isoformat()
    todays = filter_day(entries, day)
    if args.json:
        print(json.dumps({"day": day, "count": len(todays), "entries": todays},
                         ensure_ascii=False, indent=2))
        return 0
    print(render_grouped(todays, f"今日速记({day})"))
    return 0


def cmd_week(args) -> int:
    entries = _read(args)
    recent = filter_recent(entries, days=7)
    if args.json:
        print(json.dumps({"count": len(recent), "entries": recent},
                         ensure_ascii=False, indent=2))
        return 0
    print(render_grouped(recent, "最近 7 天"))
    return 0


def cmd_search(args) -> int:
    entries = _read(args)
    hits = search_entries(entries, args.query, include_tags=not args.text_only)
    if args.json:
        print(json.dumps({"query": args.query, "count": len(hits),
                          "entries": hits}, ensure_ascii=False, indent=2))
        return 0
    print(render_grouped(hits, f"搜索「{args.query}」({len(hits)} 条)"))
    return 0


def cmd_recent(args) -> int:
    entries = _read(args)
    recent = list(reversed(entries[-args.limit:]))  # 最新在前
    if args.json:
        print(json.dumps({"count": len(recent), "entries": recent},
                         ensure_ascii=False, indent=2))
        return 0
    print(render_grouped(recent, f"最近 {len(recent)} 条"))
    return 0


def cmd_stats(args) -> int:
    entries = _read(args)
    today = _today()
    from quickjournal.core.journal import journal_stats
    stats = journal_stats(entries, today=today)
    if args.json:
        print(json.dumps(stats, ensure_ascii=False, indent=2))
        return 0
    print(render_stats(entries, today))
    return 0


def _today() -> date:
    """可被测试替换的今日日期。"""
    from quickjournal.core.journal import _now
    return _now().date()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="quickjournal",
        description="quickjournal —— 零依赖的速记日志:追加 / 今日 / 最近 7 天 / 检索 / 统计"
                    "(JSON Lines 追加存储)",
    )
    parser.add_argument("--version", action="version", version=f"quickjournal {__version__}")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("note", help="追加一条速记")
    p.add_argument("text", help="内容")
    p.add_argument("-t", "--tag", action="append", default=None, metavar="标签",
                   help="标签(可重复)")
    p.add_argument("--store", default=None, help=f"日志文件(默认 {_default_store()})")
    p.set_defaults(func=cmd_note)

    p = sub.add_parser("today", help="今日速记")
    p.add_argument("--store", default=None)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_today)

    p = sub.add_parser("week", help="最近 7 天速记")
    p.add_argument("--store", default=None)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_week)

    p = sub.add_parser("search", help="子串检索(内容与标签,不区分大小写)")
    p.add_argument("query", help="关键词")
    p.add_argument("--text-only", action="store_true", help="只搜内容,不含标签")
    p.add_argument("--store", default=None)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("recent", help="最近 N 条(最新在前)")
    p.add_argument("-n", "--limit", type=_positive_int, default=10, help="条数(默认 10)")
    p.add_argument("--store", default=None)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_recent)

    p = sub.add_parser("stats", help="统计")
    p.add_argument("--store", default=None)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_stats)

    return parser


def _default_store() -> str:
    from quickjournal.core.journal import DEFAULT_PATH
    return str(DEFAULT_PATH)


def _positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("必须是正整数") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("必须是正整数")
    return number


def _configure_standard_streams() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")


def main(argv=None) -> int:
    _configure_standard_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    if not hasattr(args, "store"):
        args.store = None
    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\n已取消。")
        return 130
    except BrokenPipeError:
        return 0
    except (ValueError, TypeError, OSError) as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
