#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Oracle DDL 反向提取工具
从 Oracle 数据库中提取指定表的完整 DDL（建表语句 + 注释 + 索引）

用法:
    python get_ddl.py <表名> [--output-dir <输出目录>] [--schema <schema名>]
    python get_ddl.py <表名1> <表名2> ...  # 支持多表
    python get_ddl.py --list <关键字>       # 模糊搜索表名

示例:
    python get_ddl.py BACK_UP_TABLES
    python get_ddl.py BACK_UP_TABLES ex_tables_dict --output-dir d:/sql
    python get_ddl.py --list OFFER
"""

import argparse
import os
import re
import sys
import oracledb

# ===== 从 SKILL.md 加载配置 =====
# 脚本自动定位同级目录的上层 SKILL.md，解析其中「使用者配置」表格
# 小伙伴只需修改 SKILL.md 中的配置表即可，无需改动脚本代码
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_SKILL_MD_CANDIDATES = [
    os.path.join(_SCRIPT_DIR, "..", "SKILL.md"),           # bundled-skills/get-ddl/SKILL.md
    os.path.join(_SCRIPT_DIR, "..", "..", "..", ".claude", "skills", "get-ddl", "SKILL.md"),
]


def _load_config_from_skill_md():
    """从 SKILL.md 的 Markdown 表格中解析配置项"""
    config = {}
    for candidate in _SKILL_MD_CANDIDATES:
        path = os.path.normpath(candidate)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            # 匹配表格行: | `KEY` | `value` | 说明 |  或  | `KEY` | value | 说明 |
            for match in re.finditer(
                r'\|\s*`(\w+)`\s*\|\s*`?([^|`]*?)`?\s*\|[^|]*\|', content
            ):
                key = match.group(1).strip()
                val = match.group(2).strip()
                if key and val and val != "_(空)_":
                    config[key] = val
            if config:
                return config
    return config


_USER_CONFIG = _load_config_from_skill_md()
if not _USER_CONFIG:
    print("[WARN] 未找到 SKILL.md 或无法解析配置，使用内置默认值")

DB_CONFIG = {
    "host": _USER_CONFIG.get("DB_HOST", "127.0.0.1"),
    "port": int(_USER_CONFIG.get("DB_PORT", 1521)),
    "service_name": _USER_CONFIG.get("DB_SID", "your_sid"),
    "sid": _USER_CONFIG.get("DB_SID", "your_sid"),
    "user": _USER_CONFIG.get("DB_USER", "your_username"),
    "password": _USER_CONFIG.get("DB_PASSWORD", "your_db_password"),
}

DEFAULT_SCHEMA = _USER_CONFIG.get("DEFAULT_SCHEMA", "YOUR_SCHEMA")
DEFAULT_OUTPUT_DIR = _USER_CONFIG.get("DEFAULT_OUTPUT_DIR", "")


def get_connection():
    """创建 Oracle 数据库连接（thin 模式，不需要 Oracle Client）"""
    try:
        # 先尝试 SID 方式
        dsn = oracledb.makedsn(DB_CONFIG["host"], DB_CONFIG["port"], sid=DB_CONFIG["sid"])
        conn = oracledb.connect(user=DB_CONFIG["user"], password=DB_CONFIG["password"], dsn=dsn)
        return conn
    except Exception:
        # 再尝试 service_name 方式
        dsn = oracledb.makedsn(DB_CONFIG["host"], DB_CONFIG["port"], service_name=DB_CONFIG["service_name"])
        conn = oracledb.connect(user=DB_CONFIG["user"], password=DB_CONFIG["password"], dsn=dsn)
        return conn


def get_table_ddl(cursor, table_name, schema=None):
    """提取表的 DDL（建表语句）"""
    schema = schema or DEFAULT_SCHEMA
    table_name = table_name.upper()

    # 设置 DBMS_METADATA 参数，生成更干净的 DDL
    cursor.execute("BEGIN DBMS_METADATA.SET_TRANSFORM_PARAM(DBMS_METADATA.SESSION_TRANSFORM, 'SQLTERMINATOR', TRUE); END;")
    cursor.execute("BEGIN DBMS_METADATA.SET_TRANSFORM_PARAM(DBMS_METADATA.SESSION_TRANSFORM, 'PRETTY', TRUE); END;")
    cursor.execute("BEGIN DBMS_METADATA.SET_TRANSFORM_PARAM(DBMS_METADATA.SESSION_TRANSFORM, 'SEGMENT_ATTRIBUTES', FALSE); END;")
    cursor.execute("BEGIN DBMS_METADATA.SET_TRANSFORM_PARAM(DBMS_METADATA.SESSION_TRANSFORM, 'STORAGE', FALSE); END;")
    cursor.execute("BEGIN DBMS_METADATA.SET_TRANSFORM_PARAM(DBMS_METADATA.SESSION_TRANSFORM, 'TABLESPACE', FALSE); END;")

    result_parts = []

    # 1. 建表语句
    try:
        cursor.execute(
            "SELECT DBMS_METADATA.GET_DDL('TABLE', :tname, :schema) FROM DUAL",
            {"tname": table_name, "schema": schema}
        )
        row = cursor.fetchone()
        if row and row[0]:
            ddl = row[0].read() if hasattr(row[0], 'read') else str(row[0])
            result_parts.append(f"-- ===== 建表语句 =====")
            result_parts.append(ddl.strip())
    except oracledb.DatabaseError as e:
        error_msg = str(e)
        if "ORA-31603" in error_msg:
            print(f"  [ERROR] 表 {schema}.{table_name} 不存在")
            return None
        raise

    # 2. 注释
    try:
        cursor.execute(
            "SELECT DBMS_METADATA.GET_DEPENDENT_DDL('COMMENT', :tname, :schema) FROM DUAL",
            {"tname": table_name, "schema": schema}
        )
        row = cursor.fetchone()
        if row and row[0]:
            comments = row[0].read() if hasattr(row[0], 'read') else str(row[0])
            if comments.strip():
                result_parts.append(f"\n-- ===== 字段注释 =====")
                result_parts.append(comments.strip())
    except oracledb.DatabaseError:
        pass  # 没有注释则跳过

    # 3. 索引
    try:
        cursor.execute(
            "SELECT DBMS_METADATA.GET_DEPENDENT_DDL('INDEX', :tname, :schema) FROM DUAL",
            {"tname": table_name, "schema": schema}
        )
        row = cursor.fetchone()
        if row and row[0]:
            indexes = row[0].read() if hasattr(row[0], 'read') else str(row[0])
            if indexes.strip():
                result_parts.append(f"\n-- ===== 索引 =====")
                result_parts.append(indexes.strip())
    except oracledb.DatabaseError:
        pass  # 没有索引则跳过

    return "\n\n".join(result_parts) if result_parts else None


def list_tables(cursor, keyword, schema=None):
    """模糊搜索表名"""
    schema = schema or DEFAULT_SCHEMA
    cursor.execute(
        """SELECT TABLE_NAME FROM ALL_TABLES 
           WHERE OWNER = :schema AND UPPER(TABLE_NAME) LIKE :keyword 
           ORDER BY TABLE_NAME""",
        {"schema": schema, "keyword": f"%{keyword.upper()}%"}
    )
    rows = cursor.fetchall()
    if rows:
        print(f"\n在 {schema} 下找到 {len(rows)} 张匹配的表：\n")
        for row in rows:
            print(f"  {row[0]}")
    else:
        print(f"\n在 {schema} 下未找到包含 '{keyword}' 的表")
    return [r[0] for r in rows]


def save_ddl(ddl_content, table_name, output_dir):
    """保存 DDL 到文件"""
    os.makedirs(output_dir, exist_ok=True)
    file_path = os.path.join(output_dir, f"{table_name}.sql")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(ddl_content)
    return file_path


def main():
    parser = argparse.ArgumentParser(description="Oracle DDL 反向提取工具")
    parser.add_argument("tables", nargs="*", help="要提取 DDL 的表名（支持多个）")
    parser.add_argument("--output-dir", "-o", help="DDL 输出目录（不指定则使用配置文件中的 DEFAULT_OUTPUT_DIR）")
    parser.add_argument("--schema", "-s", help=f"Schema 名称（默认: {DEFAULT_SCHEMA}）")
    parser.add_argument("--list", "-l", metavar="KEYWORD", help="模糊搜索表名")

    args = parser.parse_args()

    if not args.tables and not args.list:
        parser.print_help()
        sys.exit(1)

    print(f"连接 Oracle: {DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['sid']} ...")
    conn = get_connection()
    cursor = conn.cursor()
    print("连接成功!\n")

    try:
        # 模糊搜索模式
        if args.list:
            list_tables(cursor, args.list, args.schema)
            return

        # DDL 提取模式
        output_dir = args.output_dir or DEFAULT_OUTPUT_DIR or None
        for table_name in args.tables:
            table_name = table_name.upper()
            print(f"正在提取 {table_name} 的 DDL ...")

            ddl = get_table_ddl(cursor, table_name, args.schema)
            if not ddl:
                continue

            if output_dir:
                # 指定了输出目录 → 保存文件
                file_path = save_ddl(ddl, table_name, output_dir)
                print(f"  -> 已保存到: {file_path}")
            else:
                # 未指定输出目录 → 仅输出到控制台
                print(f"\n{'='*60}")
                print(f"-- {table_name}")
                print(f"{'='*60}")
                print(ddl)
                print()

    finally:
        cursor.close()
        conn.close()
        print("\n数据库连接已关闭。")


if __name__ == "__main__":
    main()
