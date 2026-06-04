# Reference - Draw.io 文件格式详解

## 文件结构

### mxfile 根元素

Draw.io 文件的顶层结构：

```xml
<mxfile host="app.diagrams.net" modified="..." agent="..." version="...">
    <diagram id="..." name="图表名称">
        <!-- 图表内容 -->
    </diagram>
</mxfile>
```

### mxGraphModel 图表模型

```xml
<mxGraphModel dx="..." dy="..." grid="1" gridSize="10" guides="1">
    <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- 实际的图形元素 -->
    </root>
</mxGraphModel>
```

## 压缩格式解码流程

当 `<diagram>` 元素包含文本内容而非子元素时，表示使用了压缩格式：

```
原始压缩数据
    ↓
Base64 解码
    ↓
Deflate 解压 (raw deflate, wbits=-15)
    ↓
URL 解码
    ↓
XML 字符串
```

### Python 解码实现

```python
import base64
import zlib
import urllib.parse

def decode_diagram_data(data):
    compressed_data = base64.b64decode(data)
    xml_bytes = zlib.decompress(compressed_data, -15)
    xml_str = urllib.parse.unquote(xml_bytes.decode('utf-8'))
    return xml_str
```

## mxCell 元素属性

| 属性 | 说明 |
|------|------|
| id | 唯一标识符 |
| value | 显示文本 |
| style | 样式字符串 |
| vertex | "1" 表示是节点 |
| edge | "1" 表示是边/连接线 |
| source | 边的起点 cell id |
| target | 边的终点 cell id |
| parent | 父元素 id |

## 常见 style 属性

### 节点样式
- `rounded=1` - 圆角矩形
- `ellipse` - 椭圆
- `rhombus` - 菱形（判断框）
- `shape=parallelogram` - 平行四边形

### 边样式
- `edgeStyle=orthogonalEdgeStyle` - 正交连接线
- `curved=1` - 曲线
- `startArrow=none` - 起点箭头
- `endArrow=classic` - 终点箭头

## 错误处理

| 错误 | 原因 | 解决方案 |
|------|------|----------|
| File not found | 文件路径错误 | 检查路径是否正确 |
| Could not decompress | 压缩格式异常 | 可能是损坏的文件 |
| Unknown XML structure | 非标准格式 | 手动检查文件内容 |
