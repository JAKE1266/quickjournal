# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.1] - 2026-11-28

### 修复
- cjktable 0.2.0 改为私有 vendor 打包,发行 wheel 不再依赖 Git 或外部同名包
- JSONL 追加增加跨进程锁与 `fsync`,读取同样加锁,避免并发写入交错
- CLI 标准流统一 UTF-8,修复 cp1252 strict 环境下中文帮助与输出崩溃
- `recent -n` 拒绝零和负数;最近 7 天不再包含未来日期条目
- 损坏 JSON 的对象结构、字段类型和标签类型统一报告行号

### 新增
- `MANIFEST.in` 与已安装发行包冒烟测试,校验元数据、入口、vendor 许可证和 CLI
- CI 增加 tag 触发、wheel/sdist 构建、`twine check` 与三系统 × 三版本真实 wheel 矩阵
- 全部 `.jsonl` 日志及锁文件纳入 Git 忽略规则,防止个人速记误提交

### 测试
- 25 个单元测试,包含 8 进程并发追加、fsync、编码和边界回归

## [1.0.0] - 2026-11-28

### 新增
- `note` 追加速记(JSON Lines 追加存储,天然按时间排序;`--tag` 标签去重排序)
- `today` 今日速记;`week` 最近 7 天;`recent -n N` 最新条目(最新在前)
- `search` 子串检索(内容与标签,不区分大小写;`--text-only` 只搜内容)
- `stats` 统计(总条数/覆盖天数/字符数/今日条数与字符数);全子命令 `--json`
- 损坏行报错带行号;渲染复用同系列微库 cjktable
- 19 个单元测试;GitHub Actions 三系统 × 三 Python 版本 CI(四步冒烟)
