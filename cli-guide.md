# 从技能根目录运行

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
