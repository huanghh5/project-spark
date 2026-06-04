# Examples - 使用示例

## 示例 1：读取简单流程图

**用户请求：**
```
帮我读取 D:\project\workflow.drawio 文件
```

**执行命令：**
```bash
python scripts/read_drawio.py D:\project\workflow.drawio
```

**输出示例：**
```
Found Draw.io Archive: D:\project\workflow.drawio

--- Diagram: 主流程 ---
<mxGraphModel dx="1422" dy="794" grid="1" gridSize="10">
    <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="2" value="开始" style="ellipse" vertex="1" parent="1">
            <mxGeometry x="100" y="100" width="80" height="40" as="geometry" />
        </mxCell>
        <mxCell id="3" value="处理数据" style="rounded=1" vertex="1" parent="1">
            <mxGeometry x="100" y="180" width="120" height="60" as="geometry" />
        </mxCell>
    </root>
</mxGraphModel>
```

---

## 示例 2：分析流程图结构

**用户请求：**
```
帮我分析 flow.drawio 中的流程节点和连接关系
```

**处理步骤：**

1. 执行脚本获取 XML
2. 提取所有 `vertex="1"` 的节点
3. 提取所有 `edge="1"` 的连接线
4. 根据 source/target 属性构建关系图

**分析输出：**
```
## 流程图分析

### 节点列表
| ID | 名称 | 类型 |
|----|------|------|
| 2 | 开始 | 椭圆（起点） |
| 3 | 处理数据 | 矩形（处理步骤） |
| 4 | 判断条件 | 菱形（判断） |
| 5 | 结束 | 椭圆（终点） |

### 连接关系
- 开始 → 处理数据
- 处理数据 → 判断条件
- 判断条件 → 结束 (条件: 是)
```

---

## 示例 3：处理多图表文件

**用户请求：**
```
这个 drawio 文件有多个页面，帮我全部读取出来
```

**输出示例：**
```
Found Draw.io Archive: D:\project\multi-page.drawio

--- Diagram: 系统架构 ---
<mxGraphModel>...</mxGraphModel>

--- Diagram: 数据流程 ---
<mxGraphModel>...</mxGraphModel>

--- Diagram: 部署拓扑 ---
<mxGraphModel>...</mxGraphModel>
```

---

## 示例 4：处理压缩格式

压缩格式的 drawio 文件内部 diagram 元素包含 Base64 编码的压缩数据。脚本会自动检测并解压：

**压缩前（文件内部）：**
```xml
<diagram name="流程图">
    jZLBDoIwDIafhrtsoujRqPHgwYN38dKwEdgI6xT09m5jE4iiHpr0+/q3bVcK5XV7tqIqL6jAlSLN...
</diagram>
```

**解压后（脚本输出）：**
```xml
<mxGraphModel dx="1422" dy="794" grid="1">
    <root>
        <mxCell id="0" />
        ...
    </root>
</mxGraphModel>
```

---

## 常见问题处理

### Q: 文件无法解析？

检查文件是否为有效的 .drawio 格式：
```bash
python scripts/read_drawio.py test.drawio
```

如果输出 "Unknown XML structure"，说明文件格式非标准。

### Q: 中文乱码？

脚本默认使用 UTF-8 编码，确保文件保存时使用 UTF-8 编码。
