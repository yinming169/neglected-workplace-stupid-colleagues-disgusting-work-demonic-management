---
name: electrical-cad-skill
description: 将自然语言描述、手绘草图或电气图纸照片转化为符合现行 IEC 标准（IEC 60617 / IEC 81346-2 / IEC 61082-1 / IEC 61439-1）与国家标准（GB/T 4728 / GB/T 5094.2-2018 / GB/T 6988.1-2024 / GB/T 7251.1-2023 / GB/T 24275-2019）的标准 CAD 电气图纸（.dxf / .dwg / .pdf）。支持“一次配电系统图 + EPLAN 规范二次原理图”双轨制图及 EPLAN 端子图表/成套清单生成，内置 129 块融合符号库（模板预载 132 块）、875 个 EPLAN 符号矢量索引与 16 项几何/规范自动审查，兼容 Claude、DeepSeek、GLM、Kimi、Cursor 及 Codex 直接调用。
---

# 电气制图标准 Skill（IEC / GB + EPLAN 双轨引擎 v4）

本 Skill 用于将**文字需求**、**手绘草图照片**或**既有图纸扫描件**转化为可直接用于工程评审与 AutoCAD / EPLAN 协同的标准化 `.dxf` / `.dwg` / `.pdf` 电气图纸，并自动输出 16 项几何与规范自审报告。

---

## 0. 最高优先级绘图与符号基准（EPLAN 样图 + EPLAN 符号库）

- **绘制方式基准**：所有电气原理图与二次控制图的图面布局、顶部 `0~9` 十列栅格、底部通栏标题栏、跨页中断箭头、线圈下方触点映像表、导轨端子排穿透虚线及器件引脚编号，**必须严格参考本仓库提供的 EPLAN 样图**（`examples/pdf/EPLAN工业标准自训练样图集_6页全套.pdf`、`examples/pdf/一次与二次双轨规范样图集_6张全套_断路器修正版.pdf`）。
- **图形符号三级优先级**（详见 `references/eplan_symbol_and_frame_master.md`）：
  1. **一级主库（默认首选）**：`猛哥专用符号库`（`symbols/mengge_symbol_catalog.json`、`symbols/standard-symbols-IEC-EPLAN-PRIM-MENGGE-134.dxf`、`examples/pdf/猛哥专用符号库_30个专属符号图谱.pdf`）中的原生矢量符号与 4 mm 模数引脚定义；
  2. **二级辅库**：`IEC_symbol` / `IEC_single_symbol` / `GB_symbol` / `GB_single_symbol`；
  3. **三级系统库**：`SPECIAL` / `GRAPHICS`（跨页中断点、端子/电缆/屏蔽/盖板图形符号）；
  4. **禁用黑名单**：原则上禁止调用 17 个历史非标 CAD 块（`CCSYM*`、`DYDQ0201`、`COIL01` 等）。
- **后续符号库同步**：如用户提供新的 EPLAN `.sdb` 符号库（解压后 `.eod` 目录），须先用 `scripts/mengge_sdb_parser.py --sdb <目录> --out-dir symbols/` 解析同步。

---

## 1. 强制遵循的现行标准体系

所有图纸创建与审核**必须**严格符合以下现行国际标准（IEC）与国家标准（GB/T），详见 `references/iec_gb_standards.md`：

1. **图形符号**：`GB/T 4728` 系列（等同采用 `IEC 60617` 数据库）+ EPLAN 4 mm 模数栅格。
2. **项目参照代号（位号）**：`GB/T 5094.2-2018`（等同 `IEC 81346-2:2009`，兼容 `IEC 81346-2:2019`）与院标前缀（`-QF`、`-KM`、`-KA`、`-FR`、`-SB`、`-SA`、`-X:`、`-PE`）。
3. **电气文件与简图编制**：`GB/T 6988.1-2024`（对应 `IEC 61082-1:2014`）。
4. **低压成套开关设备和控制设备**：`GB/T 7251.1-2023`（等同 `IEC 61439-1:2020`）与 `GB/T 24275-2019`。

---

## 2. 核心双轨制图路由（先判定，再出图）

收到文字或照片输入后，先判断图纸属于哪一条轨道，**严禁混用图框与画法**（详见 `references/dual_track_spec.md`）：

| 轨道 | 适用图纸类型 | 基准图框与布局 | 符号基准 |
| :--- | :--- | :--- | :--- |
| **轨道 A：电气一次图** (`primary`) | 10 kV / 6 kV 高压系统图、0.4 kV MNS/GGD 低压配电系统图、XL-21 动力柜、变频柜、壁挂配电箱、手绘一次草图 | A2 工程设计院一次系统图框（右侧会签/标题栏 + 顶部 3 行柜体表 + 底部 2/6 行对齐负荷表，无 0–9 列号） | `symbols/standard-symbols-IEC-EPLAN-PRIM-MENGGE-134.dxf` 中的 `PRIM_*` + `IEC_*` / `GB*` 块 |
| **轨道 B：电气二次图** (`secondary`) | 电机起动/互锁控制原理图、PLC DI/DO/AI/AO 接线图、水泵/阀门控制箱、EPLAN 多页原理图 | **EPLAN Electric P8 工业标准图框**（顶部 `0~9` 十列栅格 + 底部通栏标题栏 + `=高层代号/+位置代号` + 跨页中断箭头 + 触点映像表） | `symbols/standard-symbols-IEC-EPLAN-PRIM-MENGGE-134.dxf` + `symbols/mengge_symbol_catalog.json`（EPLAN 符号库基准） |

---

## 3. 文字 / 照片转 CAD 标准执行流

### 原则
- **直接出图，不卡前置确认**：完成解析、生图、PDF 预览与 16 项自审后一并交付，便于工程师在 CAD 中二次微调。
- **低置信度显式标 `?`**：对于模糊照片、低清扫描件或水印遮挡的参数（如整定电流、电缆截面、线号），**严禁盲目猜测**，在标注末尾加 `?` 并写入 `*_audit_report.json`。

### 4 步工作流

1. **解析输入 → 生成标准 IR JSON**
   - 若为**文字需求**：直接调用统一 CLI（自动解析功率、变压器容量、`Ku` 起动判据、电流、断路器与电缆规格），或先按 `references/circuit_ir_schema.json` 输出结构化 IR JSON。
   - 若为**照片 / 手绘草图 / PDF 截图**：先确认方向（0°/90°/180°/270°），过滤水印，按 `references/circuit_ir_schema.json` 提取拓扑、器件位号、型号规格、端子/线号及不确定字段（标 `?`），保存为 `circuit_ir.json`。
2. **调用统一 CLI 生成 DXF + PDF 预览 + 自动自审**
   ```bash
   # 环境自检（检查 Python 依赖、符号库、模板与中文字体）
   python scripts/electrical_cad_cli.py check-env

   # 方式 1：自然语言一键出图（支持直接起动/星三角/自耦/软起/变频/双电源ATSE）
   python scripts/electrical_cad_cli.py generate      --text "37kW风机星三角起动，变压器容量800kVA，带急停和运行指示"      --out output/y_delta.dxf --pdf --audit

   # 方式 2：基于多模态 AI 解析出的 IR JSON 出图
   python scripts/electrical_cad_cli.py generate      --json examples/sample_ir_star_delta.json      --out output/from_ir.dxf --pdf --audit

   # 方式 3：生成全套一次+二次双轨规范样图
   python scripts/electrical_cad_cli.py samples --track all --out-dir output/samples

   # 方式 4：对任意已有 DXF 执行 16 项严苛规范自审
   python scripts/electrical_cad_cli.py audit --dxf output/y_delta.dxf --mode secondary

   # 方式 5：生成 EPLAN 规范端子图表、封面、目录与成套清单（AutoCAD 2007 DXF）
   python scripts/electrical_cad_cli.py report --type terminal --json data.json --out output/terminal.dxf

   # 方式 6：将任意 DXF 重建为 AutoCAD 2007 (AC1021) 零错兼容格式
   python scripts/electrical_cad_cli.py export-2007 input.dxf --out output/compat_2007.dxf
   ```
3. **（可选）调用本机 AutoCAD 2018+ 控制台核心直出 `.dwg`**
   - 仅限已安装 AutoCAD 的 Windows 环境，通过 `accoreconsole.exe` 无界面执行（禁止 GUI 点击）：
     ```bash
     python scripts/run_acad2018_core.py --dxf output/y_delta.dxf --out-dwg output/y_delta.dwg
     ```
4. **（可选）扩展导入新的 EPLAN `.sdb` 符号库**
   ```bash
   python scripts/mengge_sdb_parser.py --sdb path/to/extracted_sdb_dir --out-dir symbols/
   ```

### 3.1 EPLAN 二次原理图：绘制与校审八步

适用于新绘和改绘二次原理图。一次系统图仍走轨道 A；柜内实物布置、线束及点对点接线图不在本节范围。改绘时保留未要求变更的回路，先确认连接与动作，再整理版面。

1. **读图、拆分回路。** 从原图、手稿或需求中提取器件位号、型号、端子、线号与电位。区分主回路、控制电源、启停与保护、状态反馈、通信。看不清或未确认的字段标 `?`，并记入审查报告，不凭经验补齐。
2. **逐状态核对控制逻辑。** 依次检查待机、启动、自保、停止、急停、故障、复位及恢复供电。分别记录触点在参考状态下的 NO／NC、线圈得失电后的实际动作、DCS 最终收到的信号；不能用其中一个状态推断另外两个。未确认的安全功能或复电行为标为待核。
3. **按实际型号核对端子。** 换品牌、型号或选件时，按设备手册、参数配置和原图逐点建立新旧端子对照。核对控制供电、STOP／RUN、故障／运行、内置或外置旁路、触点形式及输入输出的电气类型，不套用旧设备的脚号或把可配置输出当固定功能。
4. **按库选用原生符号。** 按第 0 节顺序检索：猛哥专用符号库优先，其次 IEC／GB 辅库，跨页中断点和专用图形按需用 EPLAN 系统库。匹配的库块直接使用，不重画、不混用；核对引脚编号和 4 mm 模数连接点。无匹配项时记录依据和待核事项，不以相似外观代替正确引脚。
5. **按 EPLAN 样图排版。** 顶部 `0–9` 十列、底部通栏标题栏；电位母线横向排布，控制支路纵向对齐，导线横平竖直。保留能顺着追线的整体结构；空间不够按功能分页，并补齐跨页引用，不靠压缩间距硬塞。
6. **统一位号和交叉引用。** 同一器件的线圈和各触点使用同一位号，标注实际引脚。线圈下方的触点映像表按样图布置，NO 在左、NC 在右，核对页号和列号；跨页中断点两端的电位名及来源／去向必须互相对应。
7. **标清柜内外接口。** 标注端子排号、端子号、柜内／柜外和信号去向。控制电源、DCS 干接点、4–20 mA 回路及 RS‑485 分别追线；逐项核对电源及回线、信号极性／公共端与屏蔽处理依据，不能因画在同一个端子排上就把它们视为同一电位。
8. **自动审图与人工电气校审都要做。** 用现有 16 项自审检查重叠、压线、悬空引脚、越界等；再逐网追踪取电点、保护器件、触点、负载、回线和终端，检查同名电位、跨页引用及端子是否一致。每次改版重新核查受影响的链路，并核对 CAD 与预览。几何自审通过不代表逻辑正确；关键待核项未关闭时仅交付审阅图，不作为施工依据。

**入门练习：ATS480 软起动原理图。** 用手头已核对的项目原图，先沿 `14` 与 `01` 分别追到电源来源、受控支路和回线，查有没有误并或误取电；再标出启动、停止、故障三种状态下的触点动作和信号去向。先完成追线与状态表，再调整版面。**`14`、`01` 是该项目的线号，不是 ATS480 通用端子号，也不是其他项目的固定取电规则。**

---

## 4. 不可违背的工程与制图铁律

1. **塑壳断路器（MCCB）单线画法**：上端竖线必须精确终止于灭弧叉号 `×` 中心，断口区间完全空白断开，斜刀闸从下端出线顶点 `(x, y_bot)` 向左上伸至 `(x-410, y_top)`，严禁竖线穿通断口或斜刀闸下方悬空。
2. **抽屉接插件（`︽`/`︾`）边界**：仅 **MNS 低压抽出式抽屉回路**允许绘制上下接插件；GGD、XL-21、变频柜、壁挂箱等固定式回路**严禁**绘制接插件。
3. **标准图形符号核验**：电压互感器（PT）必须为双圆相交；保护接地（PE）必须为外切圆包围三横杠；热元件必须为 IEC 矩形方波阶梯；熔断器开关动触刀必须带矩形熔体框。
4. **核心电气安全铁律**：
   - CT 二次侧严禁开路且须一点接地；PT 二次侧严禁短路（额定 100 V）。
   - TN-S 双电源/备自投的进线、母联与 ATSE 均须为 **4P** 开关，PLC 测控配在线式 UPS（典型 2 kV·A）。
   - 电机起动方式遵循 `Ku = 0.75 + 0.25 × S/P` 判据（`Ku ≥ 6` 允许直起；`4 ≤ Ku < 6` 推荐降压起动；`Ku < 4` 推荐软起/变频）。
   - 电机型号格式为 `Y-112M-4`（功率另标，严禁写成 `Y-112M-4.4`）。
5. **零碰撞自审闭环**：每次出图必须通过 `scripts/cad_strict_auditor.py` 审查，确保 **0 文字重叠、0 文字压线、0 导线穿框、0 图框越界**；若检出冲突，先调整坐标重新生成再交付。
6. **AutoCAD 2007 兼容与无 CAD 开源引擎**：基于开源 `ezdxf`（MIT），CLI 生成的所有新图纸与 EPLAN 报表均自动通过 `scripts/dxf_2007_exporter.py` 重建为 **AutoCAD 2007 (`AC1021`) + UTF-8 + `simplex.shx/gbcbig.shx`** 并通过 `doc.audit()` 零错校验（仓库内既有静态 `examples/dxf/` 模板原件为 `AC1024`，如需在 AutoCAD 2007 直接打开可先运行 `export-2007` 转换）。
7. **EPLAN 端子图与成套清单**：生成端子图表（`.f13` + `GRAPHICS.sdb`）、封面（`.f26`）、目录（`.f06`）、部件列表（`.f01`）、部件汇总表（`.f02`）、箱柜清单（`.f18`）、电缆总览（`.f10`）与线号统计（`.f27`）时，严格遵循 `references/eplan_forms_and_terminals_spec.md` 并调用 `electrical_cad_cli.py report`。

---

## 5. 目录导航

- `references/iec_gb_standards.md` — 现行 IEC / 国标条款与选型校核手册
- `references/dual_track_spec.md` — 一次图 vs EPLAN 二次图双轨制图细则
- `references/eplan_symbol_and_frame_master.md` — EPLAN 符号库三级优先级与精选图框目录
- `references/eplan_forms_and_terminals_spec.md` — EPLAN 端子图表、封面、目录与成套清单规范
- `references/circuit_ir_schema.json` — 文字/照片转 CAD 统一中间表示（IR）结构定义
- `symbols/` — 129 块融合符号 DXF（`standard-symbols-IEC-EPLAN-PRIM-MENGGE-134.dxf`）、132 块预载 A2 模板（`NERIN-A2-frame-ready.dxf`）、875 个 EPLAN 符号矢量索引与图框索引 JSON
- `scripts/` — 跨平台 Python 统一 CLI、双轨生图、EPLAN 报表、AutoCAD 2007 导出、16 项自审、`.sdb` 解析与 AutoCAD 核心桥接脚本
- `examples/` — IR 示例、`examples/pdf/` 4 份核心规范样图 PDF 与 `examples/dxf/` 11 份标准样图 DXF
- `prompts/universal_system_prompt.md` — 供 DeepSeek / Kimi / GLM / Claude 网页端直接复制使用的单文件提示词
- `docs/history_reports/` — 历史深度学习与符号解析归档报告（仅供溯源，不作为日常冲突规则依据）
- **GitHub 公开仓库**：https://github.com/yinming169/neglected-workplace-stupid-colleagues-disgusting-work-animalistic-management
