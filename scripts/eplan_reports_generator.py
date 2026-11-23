#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EPLAN 规范配套报表与端子图表生成器 (eplan_reports_generator.py)
严格按照用户 `eplan图表.7z` 模板字段与布局，使用开源 CAD 引擎 ezdxf 输出 AutoCAD 2007 (AC1021) 标准 DXF：
  - cover     : 封面 (对照 费斯通封面.f26 / 辉泰环保封面.f26)
  - toc       : 目录 (对照 猛哥专用目录.f06: 页码/页类型/页描述/日期/编辑者)
  - bom       : 部件汇总表 (对照 猛哥专用部件汇总表.f02: 9 列)
  - parts     : 部件列表 (对照 猛哥专用部件列表.f01: 7 列)
  - cabinet   : 箱柜设备清单 (对照 猛哥专用箱柜清单.f18: 4 列)
  - cable     : 电缆总览 (对照 猛哥专用电缆总览.f10: 9 列)
  - terminal  : 端子图表 (对照 0猛哥端子图表-带电缆带属性.f13 竖/横版 + GRAPHICS.sdb 常规/接地/盖板/屏蔽符号)
"""

import argparse
import json
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment


def _new_acad2007_doc():
    doc = ezdxf.new("R2007", setup=True)
    doc.header["$INSUNITS"] = 4
    for lname, lw in [("01_细实线", 18), ("02_粗实线", 50), ("07_文字", 18)]:
        if lname not in doc.layers:
            doc.layers.add(lname, color=7, lineweight=lw)
    if "NERIN_ISOCP" not in doc.styles:
        doc.styles.add("NERIN_ISOCP", font="simplex.shx", dxfattribs={"bigfont": "gbcbig.shx", "width": 0.75})
    return doc


def _draw_table(msp, title: str, headers: list, col_widths: list, rows: list, origin=(15.0, 276.0), row_h=8.0):
    x0, y_top = origin
    total_w = sum(col_widths)
    # Title
    t = msp.add_text(title, dxfattribs={"layer": "07_文字", "style": "NERIN_ISOCP", "height": 5.0})
    t.set_placement((x0 + total_w / 2.0, y_top + 4.0), align=TextEntityAlignment.MIDDLE_CENTER)

    # Outer border (A3 landscape 420x297)
    msp.add_lwpolyline([(10, 10), (410, 10), (410, 287), (10, 287), (10, 10)], dxfattribs={"layer": "02_粗实线"})

    all_rows = [headers] + rows
    for r_idx, row in enumerate(all_rows):
        y1 = y_top - r_idx * row_h
        y2 = y1 - row_h
        layer = "02_粗实线" if r_idx == 0 else "01_细实线"
        msp.add_line((x0, y1), (x0 + total_w, y1), dxfattribs={"layer": layer})
        msp.add_line((x0, y2), (x0 + total_w, y2), dxfattribs={"layer": "01_细实线"})
        cx = x0
        for c_idx, w in enumerate(col_widths):
            msp.add_line((cx, y1), (cx, y2), dxfattribs={"layer": "01_细实线"})
            val = str(row[c_idx]) if c_idx < len(row) else ""
            if val:
                tx = msp.add_text(val, dxfattribs={"layer": "07_文字", "style": "NERIN_ISOCP", "height": 3.0 if r_idx == 0 else 2.6})
                tx.set_placement((cx + w / 2.0, (y1 + y2) / 2.0), align=TextEntityAlignment.MIDDLE_CENTER)
            cx += w
        msp.add_line((x0 + total_w, y1), (x0 + total_w, y2), dxfattribs={"layer": "01_细实线"})


def generate_terminal_diagram_dxf(spec: dict, out_dxf: Path):
    """严格按 0猛哥端子图表-带电缆带属性.f13（竖版）+ GRAPHICS.sdb 符号生成 AutoCAD 2007 端子图表。"""
    doc = _new_acad2007_doc()
    msp = doc.modelspace()
    strip = spec.get("terminal_strip", "-X1")
    terminals = spec.get("terminals", [])

    # A3 landscape frame
    msp.add_lwpolyline([(10, 10), (410, 10), (410, 287), (10, 287), (10, 10)], dxfattribs={"layer": "02_粗实线"})
    title = msp.add_text(f"端子图表 {strip}（EPLAN F13 标准）", dxfattribs={"layer": "07_文字", "style": "NERIN_ISOCP", "height": 5.0})
    title.set_placement((210, 279), align=TextEntityAlignment.MIDDLE_CENTER)

    # Column header: 内部目标 | 线号 | 端子号/符号(GRAPHICS) | 跳线 | 外部目标 | 电缆型号/芯线 | 功能描述
    headers = ["内部目标", "内部线号", "端子号", "端子符号", "外部线号", "外部目标", "电缆/芯线", "功能描述"]
    widths = [55, 30, 22, 24, 30, 60, 75, 94]
    x0, y_top, row_h = 15.0, 270.0, 9.0
    total_w = sum(widths)

    # Header row
    msp.add_line((x0, y_top), (x0 + total_w, y_top), dxfattribs={"layer": "02_粗实线"})
    msp.add_line((x0, y_top - row_h), (x0 + total_w, y_top - row_h), dxfattribs={"layer": "02_粗实线"})
    cx = x0
    for h_txt, w in zip(headers, widths):
        msp.add_line((cx, y_top), (cx, y_top - row_h), dxfattribs={"layer": "01_细实线"})
        t = msp.add_text(h_txt, dxfattribs={"layer": "07_文字", "style": "NERIN_ISOCP", "height": 3.0})
        t.set_placement((cx + w / 2.0, y_top - row_h / 2.0), align=TextEntityAlignment.MIDDLE_CENTER)
        cx += w
    msp.add_line((x0 + total_w, y_top), (x0 + total_w, y_top - row_h), dxfattribs={"layer": "01_细实线"})

    sym_col_x = x0 + sum(widths[:3]) + widths[3] / 2.0
    for idx, term in enumerate(terminals):
        y1 = y_top - (idx + 1) * row_h
        y2 = y1 - row_h
        yc = (y1 + y2) / 2.0
        msp.add_line((x0, y2), (x0 + total_w, y2), dxfattribs={"layer": "01_细实线"})
        vals = [
            term.get("internal_target", ""),
            term.get("internal_wire", ""),
            str(term.get("pin", idx + 1)),
            "",
            term.get("external_wire", ""),
            term.get("external_target", ""),
            term.get("cable", ""),
            term.get("desc", ""),
        ]
        cx = x0
        for c_idx, (val, w) in enumerate(zip(vals, widths)):
            msp.add_line((cx, y1), (cx, y2), dxfattribs={"layer": "01_细实线"})
            if val:
                t = msp.add_text(val, dxfattribs={"layer": "07_文字", "style": "NERIN_ISOCP", "height": 2.5})
                t.set_placement((cx + w / 2.0, yc), align=TextEntityAlignment.MIDDLE_CENTER)
            cx += w
        msp.add_line((x0 + total_w, y1), (x0 + total_w, y2), dxfattribs={"layer": "01_细实线"})

        # Draw GRAPHICS.sdb terminal symbol (常规端子 / 接地端子 PE / 跳线桥接)
        ttype = term.get("type", "normal")
        msp.add_line((sym_col_x - 8, yc), (sym_col_x - 2.2, yc), dxfattribs={"layer": "01_细实线"})
        msp.add_line((sym_col_x + 2.2, yc), (sym_col_x + 8, yc), dxfattribs={"layer": "01_细实线"})
        msp.add_circle((sym_col_x, yc), 2.2, dxfattribs={"layer": "02_粗实线"})
        if ttype == "pe":
            msp.add_line((sym_col_x - 1.5, yc - 1.5), (sym_col_x + 1.5, yc + 1.5), dxfattribs={"layer": "01_细实线"})
            msp.add_line((sym_col_x - 1.5, yc + 1.5), (sym_col_x + 1.5, yc - 1.5), dxfattribs={"layer": "01_细实线"})
        if term.get("bridge_next"):
            msp.add_line((sym_col_x, yc - 2.2), (sym_col_x, yc - row_h + 2.2), dxfattribs={"layer": "02_粗实线"})

    auditor = doc.audit()
    out_dxf.parent.mkdir(parents=True, exist_ok=True)
    doc.saveas(out_dxf, encoding="utf-8")
    return {"dxf": str(out_dxf), "dxfversion": doc.dxfversion, "audit_errors": len(auditor.errors)}


def generate_report_dxf(report_type: str, data: dict, out_dxf: Path):
    if report_type == "terminal":
        return generate_terminal_diagram_dxf(data, out_dxf)

    doc = _new_acad2007_doc()
    msp = doc.modelspace()
    presets = {
        "toc": ("目录（EPLAN F06）", ["页码", "页类型", "页描述", "日期", "编辑者"], [35, 75, 160, 60, 60]),
        "parts": ("部件列表（EPLAN F01）", ["序号", "标识符", "名称", "规格型号", "技术参数", "品牌", "位置"], [22, 48, 65, 85, 85, 45, 40]),
        "bom": ("部件汇总表（EPLAN F02）", ["序号", "标识符", "名称", "规格型号", "技术参数", "数量", "单位", "品牌", "备注"], [20, 42, 58, 72, 72, 22, 20, 40, 44]),
        "cabinet": ("箱柜设备清单（EPLAN F18）", ["序号", "设备标识符", "型号", "规格"], [35, 95, 130, 130]),
        "cable": ("电缆总览（EPLAN F10）", ["电缆代号", "从", "至", "描述", "电缆型号", "ø", "长度(m)", "连接数", "线径(mm²)"], [38, 46, 46, 68, 68, 22, 34, 32, 36]),
        "wires": ("线号统计表（EPLAN F27）", ["线号名称", "数量"], [200, 190]),
    }
    if report_type == "cover":
        fields = [
            ("公司/客户", data.get("client", "")),
            ("项目名称", data.get("project_name", "")),
            ("项目描述", data.get("project_desc", "")),
            ("图号", data.get("drawing_no", "")),
            ("设计 / 负责人", data.get("designer", "")),
            ("制造商(公司)", data.get("manufacturer", "")),
            ("安装地点", data.get("location", "")),
            ("编辑日期 / 审核 / 页数", f"{data.get('date', '')} | 审核: {data.get('reviewer', '')} | 共 {data.get('pages', '')} 页"),
        ]
        _draw_table(msp, "电气工程项目封面（EPLAN F26）", ["项目属性", "内容"], [110, 280], fields, row_h=14.0)
    else:
        title, headers, widths = presets[report_type]
        _draw_table(msp, title, headers, widths, data.get("rows", []))

    auditor = doc.audit()
    out_dxf.parent.mkdir(parents=True, exist_ok=True)
    doc.saveas(out_dxf, encoding="utf-8")
    return {"dxf": str(out_dxf), "dxfversion": doc.dxfversion, "audit_errors": len(auditor.errors)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="EPLAN 规范端子图、封面、目录与成套清单 AutoCAD 2007 DXF 生成器")
    ap.add_argument("--type", required=True, choices=["cover", "toc", "parts", "bom", "cabinet", "cable", "wires", "terminal"])
    ap.add_argument("--json", required=True, help="输入数据 JSON 路径")
    ap.add_argument("--out", required=True, help="输出 AutoCAD 2007 DXF 路径")
    args = ap.parse_args()
    payload = json.loads(Path(args.json).read_text(encoding="utf-8"))
    res = generate_report_dxf(args.type, payload, Path(args.out))
    print(json.dumps(res, ensure_ascii=False, indent=2))
