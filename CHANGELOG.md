# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-11-28

### 新增
- `note` 追加速记(JSON Lines 追加存储,天然按时间排序;`--tag` 标签去重排序)
- `today` 今日速记;`week` 最近 7 天;`recent -n N` 最新条目(最新在前)
- `search` 子串检索(内容与标签,不区分大小写;`--text-only` 只搜内容)
- `stats` 统计(总条数/覆盖天数/字符数/今日条数与字符数);全子命令 `--json`
- 损坏行报错带行号;渲染复用同系列微库 cjktable
- 19 个单元测试;GitHub Actions 三系统 × 三 Python 版本 CI(四步冒烟)
