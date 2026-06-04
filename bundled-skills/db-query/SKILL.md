---
name: db-query
description: "Oracle 数据库通用查询 — 查 DDL、查数据、查行数、查字段、搜表名。"
license: 
---
# Oracle 数据库通用查询

当用户需要查询 Oracle 数据库时使用此技能，支持 **查 DDL / 查数据 / 查行数 / 查字段 / 搜表名**。

## 触发条件

用户提到以下关键词时触发：
- **查 DDL**："获取DDL"、"建表语句"、"反向DDL"、"表结构"、"get_ddl"、"DDL脚本"
- **查数据**："查数据"、"查一下表"、"看看数据"、"SELECT"、"表里有啥"
- **查行数**："有多少行"、"行数"、"数据量"、"COUNT"、"统计"
- **查字段**："有哪些字段"、"字段列表"、"表结构"、"DESCRIBE"、"DESC"
- **搜表名**："有哪些表"、"搜表名"、"模糊搜索"、"找表"

**隐式触发**：在写代码、分析代码、迁移代码过程中，如果只知道表名但不清楚表的字段结构或数据样例，应主动使用此技能查询。

## 工具位置

```
bundled-skills/db-query/scripts/db_query.py
```

---

## 使用者配置

首次使用前，请根据本机环境修改下方配置表。**脚本启动时会自动解析本文件中的配置表格**，无需额外配置文件。

| 配置项 | 当前值 | 说明 |
|--------|--------|------|
| `DB_HOST` | `127.0.0.1` | Oracle 数据库 IP 地址 |
| `DB_PORT` | `1521` | Oracle 数据库端口 |
| `DB_SID` | `your_sid` | Oracle SID / Service Name |
| `DB_USER` | `your_username` | 数据库用户名 |
| `DB_PASSWORD` | `your_db_password` | 数据库密码 |
| `DEFAULT_SCHEMA` | `YOUR_SCHEMA` | 默认 Schema（不传 `-s` 时使用） |
| `DEFAULT_OUTPUT_DIR` | _(空)_ | 默认输出目录，为空则仅输出到控制台 |

> **修改方式**：直接修改上表「当前值」列。脚本会自动读取本 SKILL.md 并解析配置，**只需改这一个文件**。

---

## 五大查询模式

### 模式 1：查 DDL（默认）

提取表的完整建表语句（含注释 + 索引）。

```bash
# 单表
python bundled-skills/db-query/scripts/db_query.py <表名> [-s <schema>]

# 多表
python bundled-skills/db-query/scripts/db_query.py <表名1> <表名2> [-s <schema>]

# 输出到文件
python bundled-skills/db-query/scripts/db_query.py <表名> -o <输出目录> [-s <schema>]
```

### 模式 2：查数据

```bash
# 查前 20 行（默认）
python bundled-skills/db-query/scripts/db_query.py <表名> --data [-s <schema>]

# 自定义行数
python bundled-skills/db-query/scripts/db_query.py <表名> --data -n 100 [-s <schema>]
```

输出为表格形式，含列名和行数。

### 模式 3：查行数

```bash
python bundled-skills/db-query/scripts/db_query.py <表名> --count [-s <schema>]
```

### 模式 4：查字段

```bash
python bundled-skills/db-query/scripts/db_query.py <表名> --describe [-s <schema>]
```

输出：序号、字段名、类型、可空、注释。

### 模式 5：搜表名

```bash
python bundled-skills/db-query/scripts/db_query.py --list <关键字> [-s <schema>]
```

---

## 组合查询

`--count` 和 `--describe` 可以同时使用：

```bash
python bundled-skills/db-query/scripts/db_query.py <表名> --count --describe
```

`--data` 不能与其他模式组合（数据量大时建议先 `--count` 再 `--data`）。

---

## 参数速查

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `tables` | 表名，支持多个 | 必填（`--list` 除外） |
| `-s / --schema` | Schema 名称 | 配置表中的 `DEFAULT_SCHEMA` |
| `-o / --output-dir` | 输出目录（DDL 模式用） | 配置表中的 `DEFAULT_OUTPUT_DIR` |
| `-l / --list` | 模糊搜索表名 | - |
| `-d / --data` | 查询表数据 | - |
| `-c / --count` | 统计行数 | - |
| `--describe / --desc` | 查看字段信息 | - |
| `-n / --limit` | 数据查询行数上限 | 20 |

---

## 使用规则

### 规则 1：只读 vs 输出文件（DDL 模式）

| 场景 | 行为 | 命令 |
|------|------|------|
| 用户只给了表名，想了解表结构 | **只输出到控制台**，不生成文件 | `python bundled-skills/db-query/scripts/db_query.py <表名>` |
| 用户指令包含"输出文件" **且** 配置了 `DEFAULT_OUTPUT_DIR` | 生成 `.sql` 文件到配置目录 | `python bundled-skills/db-query/scripts/db_query.py <表名> -o <目录>` |

> **两个条件缺一不可**：必须用户明确说"输出文件"，并且 `DEFAULT_OUTPUT_DIR` 已配置。任一条件不满足时，只输出到控制台。

### 规则 2：大表先 count 再 data

如果对未知表执行 `--data`，AI 应提醒用户先 `--count` 看数据量。超过 1000 行时建议加 `-n` 限制。

### 规则 3：代码场景自动触发

在以下场景中，如果遇到未知表名且需要了解字段信息，**应主动调用此脚本查询**：
- 写代码时需要创建 DO 类，但不确定表有哪些字段
- 分析老系统代码时遇到 SQL 引用了未知表
- 迁移代码时需要确认新老表的字段映射
- 编写 Mapper XML 时需要确认字段名和类型

---

## 常用 Schema

请根据实际项目配置，示例：

| Schema | 说明 |
|--------|------|
| `YOUR_SCHEMA` | 默认 schema |

## 输出内容

### DDL 模式
- **建表语句** — `CREATE TABLE`
- **字段注释** — `COMMENT ON COLUMN`
- **索引** — `CREATE INDEX`

### 数据模式
- 表格化输出，含列名、数据行、行数

### 字段模式
- 序号、字段名、类型（含长度/精度）、可空、注释

## 注意事项

- 如果表不存在会提示 `[ERROR] 表 XXX 不存在`，建议用 `--list` 模糊搜索
- 数据库连接配置在本文件「使用者配置」表格中，脚本启动时自动解析
- 依赖 `oracledb` 包：`pip install oracledb`
