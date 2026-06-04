#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Oracle 数据库通用查询工具
支持: DDL 提取 / 表数据查询 / 行数统计 / 字段描述 / 模糊搜索表名

用法:
    # DDL 提取（默认模式）
    python db_query.py <表名> [-s <schema>] [-o <输出目录>]

    # 查询表数据
    python db_query.py <表名> --data [-n <行数>] [-s <schema>]

    # 统计行数
    python db_query.py <表名> --count [-s <schema>]

    # 查看字段信息
    python db_query.py <表名> --describe [-s <schema>]

    # 模糊搜索表名
    python db_query.py --list <关键字> [-s <schema>]

示例:
    python db_query.py BACK_UP_TABLES
    python db_query.py BACK_UP_TABLES --data -n 50
    python db_query.py BACK_UP_TABLES --count
    python db_query.py BACK_UP_TABLES --describe
    python db_query.py --list OFFER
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
    os.path.join(_SCRIPT_DIR, "..", "SKILL.md"),           # bundled-skills/db-query/SKILL.md
    os.path.join(_SCRIPT_DIR, "..", "..", "..", ".claude", "skills", "db-query", "SKILL.md"),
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
DEFAULT_LIMIT = 20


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


# ============================================================
# 模式 1：DDL 提取
# ============================================================

def get_table_ddl(cursor, table_name, schema=None):
    """提取表的 DDL（建表语句 + 注释 + 索引）"""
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


# ============================================================
# 模式 2：查询表数据
# ============================================================

def get_table_data(cursor, table_name, limit=DEFAULT_LIMIT, schema=None):
    """查询表数据 (SELECT * FROM table WHERE ROWNUM <= limit)"""
    schema = schema or DEFAULT_SCHEMA
    table_name = table_name.upper()

    # 先获取列名
    cols = _get_columns(cursor, table_name, schema)
    if cols is None:
        return None, None

    col_names = [c[0] for c in cols]

    # 查询数据
    try:
        sql = f'SELECT * FROM {schema}."{table_name}" WHERE ROWNUM <= :limit'
        cursor.execute(sql, {"limit": limit})
        rows = cursor.fetchall()
        return col_names, rows
    except oracledb.DatabaseError as e:
        print(f"  [ERROR] 查询数据失败: {e}")
        return None, None


# ============================================================
# 模式 3：统计行数
# ============================================================

def get_table_count(cursor, table_name, schema=None):
    """统计表行数"""
    schema = schema or DEFAULT_SCHEMA
    table_name = table_name.upper()

    try:
        sql = f'SELECT COUNT(*) FROM {schema}."{table_name}"'
        cursor.execute(sql)
        row = cursor.fetchone()
        return row[0] if row else 0
    except oracledb.DatabaseError as e:
        print(f"  [ERROR] 统计行数失败: {e}")
        return None


# ============================================================
# 模式 4：查看字段信息
# ============================================================

def _get_columns(cursor, table_name, schema=None):
    """获取字段列表（内部用）"""
    schema = schema or DEFAULT_SCHEMA
    try:
        cursor.execute("""
            SELECT
                COLUMN_NAME,
                DATA_TYPE,
                DATA_LENGTH,
                DATA_PRECISION,
                DATA_SCALE,
                NULLABLE,
                DATA_DEFAULT,
                COLUMN_ID
            FROM ALL_TAB_COLUMNS
            WHERE OWNER = :schema AND TABLE_NAME = :tname
            ORDER BY COLUMN_ID
        """, {"schema": schema, "tname": table_name.upper()})
        return cursor.fetchall()
    except oracledb.DatabaseError as e:
        print(f"  [ERROR] 查询字段信息失败: {e}")
        return None


def get_table_describe(cursor, table_name, schema=None):
    """查看表字段描述"""
    schema = schema or DEFAULT_SCHEMA
    table_name = table_name.upper()

    cols = _get_columns(cursor, table_name, schema)
    if cols is None:
        return

    # 获取注释
    cursor.execute("""
        SELECT COLUMN_NAME, COMMENTS
        FROM ALL_COL_COMMENTS
        WHERE OWNER = :schema AND TABLE_NAME = :tname
        ORDER BY COLUMN_NAME
    """, {"schema": schema, "tname": table_name})
    comment_map = {r[0]: r[1] for r in cursor.fetchall() if r[1]}

    return cols, comment_map


def _format_type(row):
    """格式化字段类型显示"""
    dtype = row[1]  # DATA_TYPE
    if dtype in ("VARCHAR2", "NVARCHAR2", "CHAR", "NCHAR", "RAW"):
        return f"{dtype}({row[2]})"  # DATA_LENGTH
    elif dtype in ("NUMBER",):
        if row[3] is not None:  # DATA_PRECISION
            if row[4] and row[4] > 0:  # DATA_SCALE
                return f"NUMBER({row[3]},{row[4]})"
            return f"NUMBER({row[3]})"
        return "NUMBER"
    elif dtype in ("DATE", "TIMESTAMP", "CLOB", "BLOB", "LONG"):
        return dtype
    return f"{dtype}({row[2]})" if row[2] else dtype


# ============================================================
# 模式 5：模糊搜索表名
# ============================================================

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


def save_to_file(content, table_name, output_dir, suffix="sql"):
    """保存内容到文件"""
    os.makedirs(output_dir, exist_ok=True)
    file_path = os.path.join(output_dir, f"{table_name}.{suffix}")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return file_path


# ============================================================
# 输出格式化
# ============================================================

def _print_table(col_names, rows):
    """表格化打印查询结果"""
    if not rows:
        print("  (无数据)")
        return

    # 计算列宽
    col_widths = []
    for i, name in enumerate(col_names):
        max_data = max((len(str(r[i])) if r[i] is not None else 4 for r in rows), default=0)
        col_widths.append(max(len(name), max_data))

    # 分隔线
    sep = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

    # 表头
    print(sep)
    header = "| " + " | ".join(name.ljust(col_widths[i]) for i, name in enumerate(col_names)) + " |"
    print(header)
    print(sep)

    # 数据行
    for row in rows:
        cells = []
        for i, val in enumerate(row):
            if val is None:
                cells.append("NULL".ljust(col_widths[i]))
            else:
                cells.append(str(val).ljust(col_widths[i]))
        print("| " + " | ".join(cells) + " |")

    print(sep)
    print(f"  ({len(rows)} 行)")


# ============================================================
# 主入口
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="Oracle 数据库通用查询工具 — 支持 DDL/数据/行数/字段/搜索",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
模式:
  默认       DDL 提取（建表语句 + 注释 + 索引）
  --data     查询表数据（SELECT *）
  --count    统计表行数（SELECT COUNT(*)）
  --describe 查看表字段信息（字段名/类型/注释）
  --list     模糊搜索表名

示例:
  python db_query.py BACK_UP_TABLES
  python db_query.py BACK_UP_TABLES --data -n 50
  python db_query.py BACK_UP_TABLES --count
  python db_query.py BACK_UP_TABLES --describe
  python db_query.py --list OFFER
        """
    )
    parser.add_argument("tables", nargs="*", help="表名（支持多个，DDL/数据/行数/字段模式）")
    parser.add_argument("--output-dir", "-o", help="输出目录（不指定则仅输出到控制台）")
    parser.add_argument("--schema", "-s", help=f"Schema 名称（默认: {DEFAULT_SCHEMA}）")
    parser.add_argument("--list", "-l", metavar="KEYWORD", help="模糊搜索表名")
    parser.add_argument("--data", "-d", action="store_true", help="查询表数据")
    parser.add_argument("--count", "-c", action="store_true", help="统计表行数")
    parser.add_argument("--describe", "--desc", action="store_true", help="查看表字段信息")
    parser.add_argument("--limit", "-n", type=int, default=DEFAULT_LIMIT, help=f"数据查询行数限制（默认: {DEFAULT_LIMIT}）")

    args = parser.parse_args()

    # 互斥检查：--list 不能与其他模式同时用
    if args.list and (args.tables or args.data or args.count or args.describe):
        print("[ERROR] --list 不能与其他查询模式同时使用")
        sys.exit(1)

    # 至少需要一个操作对象
    if not args.tables and not args.list:
        parser.print_help()
        sys.exit(1)

    # 确定模式
    mode_count = sum([args.data, args.count, args.describe])
    if mode_count > 1:
        # 支持组合：count + describe 可同时
        if args.data and (args.count or args.describe):
            print("[ERROR] --data 不能与 --count / --describe 同时使用")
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

        output_dir = args.output_dir or DEFAULT_OUTPUT_DIR or None

        for table_name in args.tables:
            table_name = table_name.upper()

            # ===== --describe 模式 =====
            if args.describe:
                print(f"--- {table_name} 字段信息 ---")
                result = get_table_describe(cursor, table_name, args.schema)
                if result is None:
                    print(f"  [ERROR] 表 {table_name} 不存在或查询失败\n")
                    continue
                cols, comment_map = result
                print(f"{'序号':<6}{'字段名':<32}{'类型':<22}{'可空':<8}{'注释'}")
                print("-" * 100)
                for i, c in enumerate(cols, 1):
                    col_name = c[0]
                    col_type = _format_type(c)
                    nullable = "Y" if c[5] == "Y" else "N"
                    comment = comment_map.get(col_name, "")
                    print(f"{i:<6}{col_name:<32}{col_type:<22}{nullable:<8}{comment}")
                print()

            # ===== --count 模式 =====
            if args.count:
                print(f"--- {table_name} 行数统计 ---")
                count = get_table_count(cursor, table_name, args.schema)
                if count is not None:
                    print(f"  {table_name}: {count} 行\n")

            # ===== --data 模式 =====
            if args.data:
                print(f"--- {table_name} 表数据 (前 {args.limit} 行) ---")
                col_names, rows = get_table_data(cursor, table_name, args.limit, args.schema)
                if col_names is not None:
                    _print_table(col_names, rows)
                    print()

            # ===== 默认模式：DDL 提取 =====
            if not args.data and not args.count and not args.describe:
                print(f"正在提取 {table_name} 的 DDL ...")
                ddl = get_table_ddl(cursor, table_name, args.schema)
                if not ddl:
                    continue

                if output_dir:
                    file_path = save_to_file(ddl, table_name, output_dir)
                    print(f"  -> 已保存到: {file_path}")
                else:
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
