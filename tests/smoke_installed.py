import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from importlib import metadata
from pathlib import Path

import quickjournal
from quickjournal._vendor.cjktable import __version__ as vendor_version
from quickjournal._vendor.cjktable import width
from quickjournal.core.journal import append_entry, read_entries

assert quickjournal.__version__ == "1.0.1"
dist = metadata.distribution("quickjournal")
assert dist.version == "1.0.1"
assert dist.metadata["Requires-Python"] == ">=3.9"
assert not dist.requires
assert vendor_version == "0.2.0"
assert width("中文") == 4

files = {str(item).replace("\\", "/") for item in dist.files or []}
assert "quickjournal/_vendor/cjktable/LICENSE" in files
top_levels = {
    name.split("/", 1)[0] for name in files
    if not name.split("/", 1)[0].endswith(".dist-info")
    and not name.startswith("../")
}
assert top_levels == {"quickjournal"}, top_levels
entry_points = {ep.name: ep.value for ep in dist.entry_points}
assert entry_points.get("quickjournal") == "quickjournal.cli:main"

with tempfile.TemporaryDirectory() as tmp:
    store = Path(tmp) / "journal.jsonl"
    append_entry(store, "已安装冒烟", tags=["测试"],
                 created=datetime(2026, 11, 28, 18, 0))
    entries = read_entries(store)
    assert entries[0]["text"] == "已安装冒烟"
    assert entries[0]["tags"] == ["测试"]

    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["PYTHONIOENCODING"] = "cp1252:strict"
    env["PYTHONUTF8"] = "0"

    def run(*args):
        result = subprocess.run(
            [sys.executable, "-m", "quickjournal", *args],
            cwd=tmp, env=env, capture_output=True, text=True,
            encoding="utf-8", timeout=30,
        )
        assert result.returncode == 0, result.stderr
        return result.stdout

    assert "速记日志" in run("--help")
    assert "1.0.1" in run("--version")
    run("note", "命令行冒烟", "--tag", "测试", "--store", str(store))
    today = json.loads(run("today", "--store", str(store), "--json"))
    assert today["count"] >= 1
    stats = json.loads(run("stats", "--store", str(store), "--json"))
    assert stats["total"] == 2

    executable_name = "quickjournal.exe" if os.name == "nt" else "quickjournal"
    root = Path(sys.executable).parent
    candidates = [root / executable_name, root / "Scripts" / executable_name]
    executable = next((path for path in candidates if path.is_file()), None)
    assert executable is not None, candidates
    result = subprocess.run(
        [str(executable), "--version"], cwd=tmp, env=env,
        capture_output=True, text=True, encoding="utf-8", timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert "1.0.1" in result.stdout

print("quickjournal installed smoke: OK")
