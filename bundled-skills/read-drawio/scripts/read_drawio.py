"""
Draw.io 文件解析脚本

用于读取和解析 .drawio 文件，支持普通 XML 和压缩格式。

使用方式:
    python read_drawio.py <file_path>                    # 读取第一个 tab
    python read_drawio.py <file_path> --tab 模型设计      # 按名称读取指定 tab
    python read_drawio.py <file_path> --tab 0 2 5        # 按索引读取多个 tab
    python read_drawio.py <file_path> --tab 模型设计 组件设计原型  # 按名称读取多个
    python read_drawio.py <file_path> --list              # 列出所有 tab 名称

支持格式:
    - 普通 XML (mxGraphModel)
    - 压缩格式 (Base64 + Deflate + URLDecode)
"""

import sys
import zlib
import base64
import urllib.parse
import xml.etree.ElementTree as ET
import os
import argparse


def decode_diagram_data(data):
    """
    解码压缩的 diagram 数据
    
    Args:
        data: Base64 编码的压缩数据
        
    Returns:
        解码后的 XML 字符串，失败返回 None
    """
    try:
        compressed_data = base64.b64decode(data)
        xml_bytes = zlib.decompress(compressed_data, -15)
        xml_str = urllib.parse.unquote(xml_bytes.decode('utf-8'))
        return xml_str
    except Exception as e:
        return None


def read_drawio(file_path, tab_filters=None, list_only=False):
    """
    读取并解析 .drawio 文件
    
    Args:
        file_path: .drawio 文件路径
        tab_filters: 要读取的 tab 列表（名称或索引），None 时读取第一个
        list_only: 仅列出所有 tab 名称
    """
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return

    try:
        tree = ET.parse(file_path)
        root = tree.getroot()

        # 直接是 mxGraphModel 格式（单 tab）
        if root.tag == 'mxGraphModel':
            with open(file_path, 'r', encoding='utf-8') as f:
                print(f.read())
            return

        # mxfile 归档格式
        if root.tag == 'mxfile':
            diagrams = root.findall('diagram')

            # --list 模式：仅列出 tab
            if list_only:
                print(f"共 {len(diagrams)} 个 tab 页:\n")
                for i, d in enumerate(diagrams):
                    print(f"  Tab {i}: {d.get('name', '(Untitled)')}")
                return

            # 确定要读取哪些 tab
            selected = _resolve_tabs(diagrams, tab_filters)
            if not selected:
                print("未匹配到任何 tab，使用 --list 查看所有 tab 名称")
                return

            for idx, diagram in selected:
                name = diagram.get('name', 'Untitled')
                graph_model = diagram.find('mxGraphModel')
                if graph_model is not None:
                    print(f"\n--- Diagram [{idx}]: {name} ---")
                    xml_str = ET.tostring(graph_model, encoding='unicode')
                    print(xml_str)
                    continue

                text = diagram.text
                if not text:
                    print(f"\n--- Diagram [{idx}]: {name} (Empty) ---")
                    continue

                decoded = decode_diagram_data(text)
                print(f"\n--- Diagram [{idx}]: {name} ---")
                if decoded:
                    print(decoded)
                else:
                    print(f"[Error: Could not decompress data for diagram '{name}'.]")
            return

        print("Unknown XML structure.")
        with open(file_path, 'r', encoding='utf-8') as f:
            print(f.read())

    except Exception as e:
        print(f"An error occurred: {e}")


def _resolve_tabs(diagrams, tab_filters):
    """
    根据 tab_filters 解析要读取的 diagram 列表
    
    Args:
        diagrams: 所有 diagram 元素列表
        tab_filters: 筛选条件列表（名称或索引字符串），None 时取第一个
    
    Returns:
        [(index, diagram_element), ...] 
    """
    if not tab_filters:
        # 默认读取第一个
        if diagrams:
            return [(0, diagrams[0])]
        return []

    selected = []
    for f in tab_filters:
        # 尝试按索引
        if f.isdigit():
            idx = int(f)
            if 0 <= idx < len(diagrams):
                selected.append((idx, diagrams[idx]))
            else:
                print(f"[WARN] Tab 索引 {idx} 超出范围 (0-{len(diagrams)-1})")
        else:
            # 按名称模糊匹配
            matched = False
            for i, d in enumerate(diagrams):
                name = d.get('name', '')
                if f in name or name in f:
                    selected.append((i, d))
                    matched = True
            if not matched:
                print(f"[WARN] 未找到名称包含 '{f}' 的 tab")
    return selected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='解析 Draw.io (.drawio) 文件')
    parser.add_argument('file_path', help='.drawio 文件路径')
    parser.add_argument('--tab', nargs='+', help='指定 tab 名称或索引（可多个），不指定则读取第一个')
    parser.add_argument('--list', dest='list_tabs', action='store_true', help='列出所有 tab 名称')
    
    args = parser.parse_args()
    read_drawio(args.file_path, tab_filters=args.tab, list_only=args.list_tabs)
