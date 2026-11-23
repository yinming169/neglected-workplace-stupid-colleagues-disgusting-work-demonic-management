# Changelog

## v4.0.0 (2026-11-23) — 跨账号全量梳理与重构版
### 修复错误 (Fixed)
- 修复 `scripts/generate_sketch_primary_dxf.py` 导入不存在模块 `primary_and_secondary_cad_engine` 导致的 `ModuleNotFoundError`（改为 `primary_and_secondary_cad_engine_v2`）。
- 修复 `scripts/cad_strict_auditor.py` R10 编码检查仅认 `ANSI_936` 导致与 `dxf_2007_exporter.py` 输出的 AutoCAD 2007 (`AC1021`) UTF-8 冲突必挂的问题。
- 修复 `scripts/mengge_sdb_parser.py` 缺少 `--sdb`/`--out-dir` 命令行参数、硬编码 `/tmp/mengge_sdb/` 路径及引用不存在的 `standard-symbols-IEC-EPLAN.dxf` 的问题。
- 修复 `scripts/primary_and_secondary_cad_engine_v2.py` 对不存在的 `standard-symbols-IEC-EPLAN.dxf` 的引用。
- 修复 `SKILL.md`、`README.md` 与 `references/dual_track_spec.md` 中 3 处遗漏 `examples/pdf/` 子目录的断链路径，修正 `README.md` 占位仓库地址 `<your-username>`。
- 统一符号块数量口径：`standard-symbols-IEC-EPLAN-PRIM-MENGGE-134.dxf` 实含 129 个非匿名符号块，`NERIN-A2-frame-ready.dxf` 含 132 块，并如实注明仓库既有静态 DXF 模板为 `AC1024`、CLI 输出经 `dxf_2007_exporter.py` 转为 `AC1021`。
- 同步修正归档笔记 `docs/history_reports/规则总览.md` 中残留的 `Y-112M-4.4` 与 `(b)/(c)` 回路写反旧错。

### 目录与工程化改进 (Changed)
- 将历史深度学习与解析过程报告由 `references/reports/` 迁至 `docs/history_reports/`，避免 AI 日常调用时混淆历史笔记与现行规范。
- 从 `examples/pdf/` 清理 3 份已被取代的早期过渡样图 PDF，保留 4 份核心规范 PDF 与 11 份标准 DXF。
- 在 `scripts/electrical_cad_cli.py` 中新增 `report`（EPLAN 报表/端子图）与 `export-2007` 子命令，并在 `check-env` 中增加 `ezdxf` 与 `matplotlib` 依赖检查。
- 预配置 `push_to_github.bat` / `push_to_github.sh` 默认推送目标为 `https://github.com/yinming169/neglected-workplace-stupid-colleagues-disgusting-work-animalistic-management.git`，支持已有仓库增量提交推送。
