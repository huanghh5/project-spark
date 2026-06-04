---
name: read-drawio
description: 读取和解析 Draw.io (.drawio) 流程图文件，支持普通 XML 和压缩格式的自动解压。当用户需要读取、解析、查看 .drawio 文件内容或分析流程图结构时使用此技能。
---

# Read Draw.io

读取和解析 Draw.io 流程图文件的工具。

## Quick Start

当用户需要读取 .drawio 文件时：

1. 确认文件路径存在
2. 执行解析脚本
3. 分析输出的 XML 结构

## 执行命令

```bash
# 默认读取第一个 tab
python scripts/read_drawio.py <file_path>

# 列出所有 tab 名称
python scripts/read_drawio.py <file_path> --list

# 按名称读取指定 tab（支持模糊匹配）
python scripts/read_drawio.py <file_path> --tab 模型设计

# 按索引读取指定 tab
python scripts/read_drawio.py <file_path> --tab 7

# 同时读取多个 tab（名称或索引可混用）
python scripts/read_drawio.py <file_path> --tab 模型设计 组件设计原型
python scripts/read_drawio.py <file_path> --tab 0 7 10
```

## 支持的格式

| 格式 | 说明 |
|------|------|
| 普通 XML | 直接解析的 mxGraphModel 格式 |
| 压缩格式 | Base64 + Deflate + URLDecode 自动解压 |
| 多图表 | 支持单文件包含多个 diagram |

## 工作流程

```
Task Progress:
- [ ] Step 1: 验证文件路径
- [ ] Step 2: 执行解析脚本
- [ ] Step 3: 分析 XML 输出
- [ ] Step 4: 根据需求处理结果
```

**Step 1: 验证文件路径**
确认 .drawio 文件存在且路径正确。

**Step 2: 执行解析脚本**
运行命令并获取输出。

**Step 3: 分析 XML 输出**
解析 mxGraphModel 结构，识别节点和连接关系。

**Step 4: 根据需求处理结果**
根据用户需求提供结构分析、内容提取等。

## Additional Resources

- 详细技术文档，参见 [REFERENCE.md](REFERENCE.md)
- 使用示例，参见 [EXAMPLES.md](EXAMPLES.md)
- 分析模板，参见 [templates/analysis-template.md](templates/analysis-template.md)
- 示例文件，参见 [templates/sample-diagram.drawio](templates/sample-diagram.drawio)
