# Electrical CAD Skill (`electrical-cad-skill`)

一个面向多模态大语言模型（**Claude / DeepSeek / GLM / Kimi / Cursor / Codex / Gemini**）的开源电气制图 Skill，用于将**自然语言描述**、**手绘草图照片**或**电气原理图扫描件**转化为符合现行 **IEC 标准** 与 **中国国家标准（GB/T）** 的标准化 `.dxf` / `.dwg` / `.pdf` CAD 图纸与 EPLAN 成套报表，并内置 16 项几何与规范自动审查闭环。

## 核心特性

- **现行 IEC & 国标合规**：对齐 `GB/T 4728`（IEC 60617）、`GB/T 5094.2-2018`（IEC 81346-2）、`GB/T 6988.1-2024`（IEC 61082-1）、`GB/T 7251.1-2023`（IEC 61439-1）与 `GB/T 24275-2019`。
- **一次图 + EPLAN 二次图双轨架构**：
  - **一次系统图**：支持 10 kV 高压柜、0.4 kV MNS 低压抽屉柜、XL-21 动力柜、变频柜、壁挂箱及手绘一次草图转化（内置断路器断口与 MNS 接插件硬性修正）。
  - **EPLAN 二次原理图与成套报表**：复刻 EPLAN Electric P8 规范（顶部 `0~9` 十列栅格、底部通栏标题栏、跨页中断箭头、触点映像表、端子排穿透虚线），并支持生成端子图表、封面、目录、部件汇总表、箱柜清单与电缆总览。
- **融合标准符号库 + 875 个 EPLAN 矢量索引**：`symbols/standard-symbols-IEC-EPLAN-PRIM-MENGGE-134.dxf`（实含 129 个非匿名符号块，预载模板 `NERIN-A2-frame-ready.dxf` 含 132 块）+ 875 个 EPLAN 符号元数据索引，支持通过 `scripts/mengge_sdb_parser.py --sdb` 导入新 `.sdb` 库。
- **无 CAD 开源生图 + AutoCAD 2007 原生兼容**：内置开源 [`mozman/ezdxf`](https://github.com/mozman/ezdxf)（MIT），CLI 生成的所有 `.dxf` 自动重建为 **AutoCAD 2007 (`AC1021`) + UTF-8 + `simplex.shx/gbcbig.shx`** 并通过 `doc.audit()` 零错误校验。
- **16 项严苛几何自审**：自动检测文字重叠、文字压线、导线穿框、悬空引脚、图框越界及防卡死字体编码配置。

## 快速开始

### 1. 环境准备

```bash
git clone https://github.com/yinming169/neglected-workplace-stupid-colleagues-disgusting-work-animalistic-management.git
cd neglected-workplace-stupid-colleagues-disgusting-work-animalistic-management
pip install -r requirements.txt
python scripts/electrical_cad_cli.py check-env
```

### 2. 命令行一键生图、报表与自审

```bash
# 自然语言转 CAD（AutoCAD 2007 DXF + PDF 预览 + 16 项自审）
python scripts/electrical_cad_cli.py generate   --text "37kW风机星三角起动，变压器容量800kVA，带急停和运行指示"   --out output/fan_star_delta.dxf --pdf --audit

# 从 AI 识别出的 IR JSON 生成 CAD
python scripts/electrical_cad_cli.py generate   --json examples/sample_ir_star_delta.json   --out output/from_ir.dxf --pdf --audit

# 对已有 DXF 进行 16 项规范自审
python scripts/electrical_cad_cli.py audit --dxf output/fan_star_delta.dxf --mode secondary

# 一键生成全套一次+二次规范参考样图
python scripts/electrical_cad_cli.py samples --track all --out-dir output/samples

# 生成 EPLAN 规范端子图表 / 封面 / 目录 / 部件汇总表
python scripts/electrical_cad_cli.py report --type bom --json bom_data.json --out output/bom.dxf

# 将既有高版本 DXF 转换为 AutoCAD 2007 (AC1021) 兼容格式
python scripts/electrical_cad_cli.py export-2007 examples/dxf/一次规范样图_P1_10kV高压配电系统图.dxf --out output/P1_2007.dxf
```

## 在不同 AI 平台上调用本 Skill

| AI 平台 / 工具 | 推荐调用方式 |
| :--- | :--- |
| **Claude Code / Cursor / Codex / OpenClaw** | 克隆本仓库至技能目录（如 `.claude/skills/electrical-cad-skill/`），AI 自动识别根目录 `SKILL.md` 并调用 `scripts/electrical_cad_cli.py`。 |
| **DeepSeek / Kimi / GLM（智谱清言）网页端** | 1) 复制 `prompts/universal_system_prompt.md` 作为系统提示词；<br>2) 发送文字需求或草图照片，获取符合 `references/circuit_ir_schema.json` 的 JSON；<br>3) 本地运行 `python scripts/electrical_cad_cli.py generate --json <file.json> --out out.dxf --pdf --audit`。 |
| **支持代码解释器的 AI（Claude / ChatGPT / Kimi）** | 上传本仓库 ZIP，指令 AI 阅读 `SKILL.md` 并按需执行 `scripts/electrical_cad_cli.py`。 |

## 目录结构

```text
electrical-cad-skill/
├── SKILL.md                               # 跨 AI 开放标准技能定义（核心唯一入口）
├── README.md                              # 项目说明与多平台接入指南
├── CHANGELOG.md                           # 版本演进与 v4 梳理修复记录
├── requirements.txt                       # Python 依赖清单 (ezdxf, matplotlib)
├── push_to_github.bat / .sh               # 一键推送至 GitHub 脚本
├── prompts/
│   └── universal_system_prompt.md         # DeepSeek/Kimi/GLM/Claude 网页端单文件提示词
├── references/                            # 现行权威规范（AI 日常检索目录）
│   ├── iec_gb_standards.md                # 现行 IEC / 国标强制规范对照
│   ├── dual_track_spec.md                 # 一次图 + EPLAN 二次图双轨制图细则
│   ├── eplan_symbol_and_frame_master.md   # EPLAN 符号库三级优先级与图框目录
│   ├── eplan_forms_and_terminals_spec.md  # EPLAN 端子图表、封面、目录与成套清单规范
│   └── circuit_ir_schema.json             # 文字/照片转 CAD 统一 IR JSON Schema
├── symbols/
│   ├── standard-symbols-IEC-EPLAN-PRIM-MENGGE-134.dxf  # 129 块融合符号库
│   ├── NERIN-A2-frame.dxf                              # 院标 A2 空白图框
│   ├── NERIN-A2-frame-ready.dxf                        # 预载 132 块符号的 A2 模板
│   ├── mengge_symbol_catalog.json                      # 875 个 EPLAN 符号矢量索引
│   ├── eplan_master_library_index.json                 # 符号库与图框总索引
│   └── electrical_circuit_patterns.json                # 典型回路模板配置
├── scripts/
│   ├── electrical_cad_cli.py              # 统一命令行入口 (check-env/generate/audit/samples/report/export-2007)
│   ├── path_utils.py                      # 跨平台路径与中文字体自动探测
│   ├── one_click_cad_v2.py                # 文字/IR 一键生图引擎
│   ├── eplan_cad_engine.py                # EPLAN 二次图引擎
│   ├── primary_and_secondary_cad_engine_v2.py  # 一次+二次双轨引擎
│   ├── mengge_sample_generator.py         # EPLAN 符号库实战样图生成器
│   ├── generate_sketch_primary_dxf.py     # 手绘草图一次系统图引擎
│   ├── eplan_reports_generator.py         # EPLAN 端子图表与成套清单生成器
│   ├── dxf_2007_exporter.py               # AutoCAD 2007 (AC1021) 重建与零错校验器
│   ├── cad_strict_auditor.py              # 16 项严苛规范审查器
│   ├── cad_self_checker.py                # DXF 底层解析与 12 项基础自检器
│   ├── mengge_sdb_parser.py               # EPLAN .sdb 符号库解析导入工具
│   └── run_acad2018_core.py               # AutoCAD 2018+ accoreconsole 桥接脚本
├── examples/
│   ├── sample_ir_star_delta.json          # 标准 IR 示例
│   ├── pdf/                               # 4 份核心规范参考样图 PDF
│   └── dxf/                               # 11 份一次/二次规范样图 DXF
└── docs/
    └── history_reports/                   # 历史深度学习与符号解析归档报告（溯源用）
```

## 合规与免责声明

- 本仓库**不包含**任何受版权保护的出版教材全文或扫描件，仅保留原创代码、标准符号块、结构化规范摘要与合成参考样图。
- 自动生成的 CAD 图纸供工程设计与评审加速使用；正式施工出图前，仍须由注册电气工程师按现行国家标准及项目设计院规范进行最终人工校审签章。

## 关于 Anthropic 使用本仓库及代码的声明

我反对 Anthropic 对中国大陆用户采取的差别对待政策。基于这一立场，我不向 Anthropic 及其关联公司提供现有许可之外的额外授权，并要求其停止为旗下 AI 产品和模型（包括 Claude）抓取、索引、调用或使用我名下公开仓库及其中的代码，包括用于模型训练、评估和生成服务。

如发现 Anthropic 或其关联方通过破解或绕过技术访问限制，未经授权访问或调用相关仓库及代码，我保留收集证据、要求停止使用及依法追究责任的权利。

本声明不修改各仓库的现有许可证，也不撤回已经有效授予的权利。
