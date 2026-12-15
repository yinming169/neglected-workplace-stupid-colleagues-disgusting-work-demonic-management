# 指定主库原块：来源清单与渲染

严格入口只插入项目私有清单中已核准的 DXF 原块。保留原名、比例和符号实例，不搜索融合模板，不自动回退。本入口不自动布线，也不替代电气校审。旧 generate 流程仍只作兼容审阅。

## 项目输入

实际原件、经过人工比对的毫米制 DXF 导出件与清单放在同一私有项目目录下。路径在清单目录内，原件和 DXF 分别取 SHA-256。原件和转换件不提交公共仓库。以下是字段示例，不是可运行或已批准的图库。

manifest.json：

    {
      "schema_version": 1,
      "sources": {
        "eplan-multi-v1": {
          "library": "user-eplan",
          "original": "sources/user-eplan-original.sdb",
          "original_sha256": "<原件SHA-256>",
          "dxf": "sources/approved-export.dxf",
          "dxf_sha256": "<导出件SHA-256>"
        }
      },
      "symbols": {
        "reviewed-symbol": {
          "status": "approved",
          "source": "eplan-multi-v1",
          "native_id": "<分库／原符号ID>",
          "variant": "<实际变体>",
          "block": "<DXF准确块名>",
          "pins": {},
          "approval_reference": "<人工比对记录>"
        }
      }
    }

library 只接受 user-eplan 或 mengge。pins 必须明确列出实测图块坐标，无连接点的图形才填空对象。approved 是工程师或用户核对后的记录，不由软件自动授予。哈希只能验证版本，不能证明批准真实性或真实接线正确。

placements.json：

    {
      "schema_version": 1,
      "placements": [
        {"ref": "K1-coil", "symbol": "reviewed-symbol", "x": 50, "y": 100, "rotation": 0}
      ]
    }

ref 是唯一图面实例编号，线圈和各触点分别编号。x/y 是毫米坐标。第一步仅支持可独立导出的原生图块；嵌套引用、外参、动态或属性依赖均不拆平、不降级。

## 运行与核对

    python scripts/electrical_cad_cli.py render-approved-symbols --manifest manifest.json --placements placements.json --out output/placement-review.dxf

缺项、未批准、外库、文件指纹变化或块名冲突时拒绝输出。不覆盖原件或既有交付物。输出 AC1021 DXF 和同名 .symbols.json 报告；回读每个 INSERT 的来源标识和句柄。图框、布线、NO／NC 以及保护动作仍需后续工程校审。本入口只交付图块定位审阅图。

使用 python -m unittest discover -s tests -v 运行合成样本测试，无需复制私有图库。
