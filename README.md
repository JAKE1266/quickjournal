# quickjournal

> 零依赖的速记日志:一条命令记一条,JSON Lines 追加存储,天然按时间排序。
> 与 [quicktodo](https://github.com/JAKE1266/quicktodo)(待办)、
> [pomo](https://github.com/JAKE1266/pomo)(番茄钟)同属效率套件。

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-0-blue)
![Tests](https://img.shields.io/badge/tests-25%20passing-success)

## ✨ 特性

- ✍️ **秒记**:`note "内容"` 即写即存(JSON Lines 只追加一行,绝不重写历史)
- 🏷 **标签**:`--tag 工作 --tag 深夜`,去重排序,检索时可命中
- 📅 **今日 / 最近 7 天**:按日期分组展示;时间注入,测试完全确定
- 🔍 **检索**:内容与标签子串匹配,不区分大小写;`--text-only` 只搜内容
- 📊 **统计**:总条数 / 覆盖天数 / 字符数 / 今日速记量
- 📄 **人类可读存储**:JSON Lines 纯文本,每行一条,任何编辑器都能打开
- 🔒 **并发安全**:跨进程文件锁 + `fsync`,多进程同时速记不互相覆盖
- 🧪 **25 个单元测试**;三系统 × 三 Python 版本,仓库外离线安装真实 wheel 验证

## 📦 安装

```bash
git clone https://github.com/JAKE1266/quickjournal.git
cd quickjournal
python -m pip install .
quickjournal --help
```

## 🚀 快速上手

```bash
quickjournal note "完成了一版设计" --tag 工作
quickjournal today                  # 今日速记
quickjournal week                   # 最近 7 天
quickjournal search 设计            # 检索
quickjournal recent -n 5            # 最近 5 条
quickjournal stats                  # 统计
```

### 效果预览

```
【今日速记(2026-11-28)】
◆ 2026-11-28
  18:16:49  完成了一版设计  #工作
  18:16:50  复习 cron 语法  #学习
```

## ❓ 常见问题

**Q: 为什么用 JSON Lines 而不是 JSON?**
追加写不需要读改整个文件,天然按时间排序,断电最多丢最后一行;
纯文本也方便 grep。

**Q: 日志文件坏了会怎样?**
读取时报错并指出损坏行号;文件是纯文本,手工修复一行即可。

**Q: 想发布到 PyPI?**
`quickjournal` 是占位名,发布前请在 `pyproject.toml` 换一个未被占用的名字。

## 📁 项目结构

```
quickjournal/
├── .github/workflows/ci.yml   # 构建真实 wheel + 三系统 × Python 3.9/3.11/3.13
├── src/quickjournal/
│   ├── _vendor/cjktable/       # 私有 cjktable 0.2.0(含许可证)
│   ├── core/
│   │   ├── journal.py         # 加锁 JSONL 追加 + 过滤/分组/检索/统计
│   │   └── render.py          # 分组与统计渲染
│   └── cli.py                 # 命令行入口
├── tests/                     # 25 个单元测试 + 已安装发行包冒烟
└── pyproject.toml
```

## 🧪 开发与测试

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## 🗺 路线图

- [ ] `--at "时间"` 补记历史时刻
- [ ] `edit ID` 修改既有条目
- [ ] Markdown 导出(按月归档)

## 📄 许可证

[MIT](LICENSE) —— 可自由使用、修改与分发。

---

*同系列项目:[PyToolBox](https://github.com/JAKE1266/py-toolbox) 多功能工具箱 · [CashBook](https://github.com/JAKE1266/cashbook) 命令行记账本 · [gitdash](https://github.com/JAKE1266/gitdash) Git 终端仪表盘 · [DevBox](https://github.com/JAKE1266/devbox) 前端开发工具箱 · [csvq](https://github.com/JAKE1266/csvq) SQL 查 CSV · [cjktable](https://github.com/JAKE1266/cjktable) CJK 排版微库 · [duviz](https://github.com/JAKE1266/duviz) 磁盘占用可视化 · [httpoke](https://github.com/JAKE1266/httpoke) HTTP 调试工具 · [mdown](https://github.com/JAKE1266/mdown) Markdown→HTML · [msite](https://github.com/JAKE1266/msite) 静态文档站 · [crony](https://github.com/JAKE1266/crony) cron 表达式解析 · [pomo](https://github.com/JAKE1266/pomo) 番茄钟 · [termplot](https://github.com/JAKE1266/termplot) 终端数据图表 · [filewatch](https://github.com/JAKE1266/filewatch) 目录变更监控 · [packpeek](https://github.com/JAKE1266/packpeek) 压缩包检查与安全解压 · [statline](https://github.com/JAKE1266/statline) 统计摘要 · [difftool](https://github.com/JAKE1266/difftool) 文本差异 · [wordfreq](https://github.com/JAKE1266/wordfreq) 词频统计 · [hexview](https://github.com/JAKE1266/hexview) 十六进制查看器 · [quicktodo](https://github.com/JAKE1266/quicktodo) 待办清单 · [envcheck](https://github.com/JAKE1266/envcheck) .env 校验 · [ipcalc](https://github.com/JAKE1266/ipcalc) 子网计算器 · [csv2md](https://github.com/JAKE1266/csv2md) CSV→Markdown · [namecase](https://github.com/JAKE1266/namecase) 命名风格转换 · [dirsinc](https://github.com/JAKE1266/dirsinc) 目录增量同步 · [stopwatch](https://github.com/JAKE1266/stopwatch) 正计时秒表 · [wordwrap](https://github.com/JAKE1266/wordwrap) 按显示宽度换行 · [mdtoc](https://github.com/JAKE1266/mdtoc) Markdown 目录生成 · [checksum](https://github.com/JAKE1266/checksum) 批量校验和 · [gitignore-gen](https://github.com/JAKE1266/gitignore-gen) .gitignore 模板 · [filefind](https://github.com/JAKE1266/filefind) 文件搜索 · [filedupe](https://github.com/JAKE1266/filedupe) 重复文件查找 · [passgen](https://github.com/JAKE1266/passgen) 密码/口令生成 · [logparse](https://github.com/JAKE1266/logparse) 访问日志分析 · [batchrename](https://github.com/JAKE1266/batchrename) 批量重命名 · [srttool](https://github.com/JAKE1266/srttool) SRT 字幕工具 · [unitconv](https://github.com/JAKE1266/unitconv) 单位换算 · [csvlint](https://github.com/JAKE1266/csvlint) CSV 数据校验 · [datecalc](https://github.com/JAKE1266/datecalc) 日期计算 · [jsonfmt](https://github.com/JAKE1266/jsonfmt) JSON 格式化 · [colortool](https://github.com/JAKE1266/colortool) 颜色换算与对比度 · [codec](https://github.com/JAKE1266/codec) 编解码工具 · [emoji](https://github.com/JAKE1266/emoji) emoji 处理*
