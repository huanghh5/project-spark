---
name: get-ddl
description: "当用户要求获取某张表的 DDL 建表语句时，使用此技能。"
license: 
---
# Oracle DDL 反向提取

当用户要求获取某张表的 DDL 建表语句时，使用此技能。

## 触发条件

用户提到以下关键词时触发：
- "获取DDL"、"建表语句"、"反向DDL"、"表结构"
- "get_ddl"、"DDL脚本"

**隐式触发**：在写代码、分析代码、迁移代码过程中，如果只知道表名但不清楚表的字段结构，应主动使用此技能查询表结构。

## 工具位置

```
bundled-skills/get-ddl/scripts/get_ddl.py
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

## 使用规则

### 规则 1：只读 vs 输出文件

| 场景 | 行为 | 命令 |
|------|------|------|
| 用户只给了表名，想了解表结构 | **只输出到控制台**，不生成文件 | `python bundled-skills/get-ddl/scripts/get_ddl.py <表名> [-s <schema>]` |
| 用户指令包含“输出文件” **且** 配置了 `DEFAULT_OUTPUT_DIR` | 生成 `.sql` 文件到配置目录 | `python bundled-skills/get-ddl/scripts/get_ddl.py <表名> -o <目录> [-s <schema>]` |

> **两个条件缺一不可**：必须用户明确说"输出文件"，并且 `DEFAULT_OUTPUT_DIR` 已配置（非空）。任一条件不满足时，只输出到控制台。

### 规则 2：代码场景自动触发

在以下场景中，如果遇到未知表名且需要了解字段信息，**应主动调用此脚本查询**：
- 写代码时需要创建 DO 类，但不确定表有哪些字段
- 分析老系统代码时遇到 SQL 引用了未知表
- 迁移代码时需要确认新老表的字段映射
- 编写 Mapper XML 时需要确认字段名和类型

## 用法

### 1. 查看表结构（只读，不生成文件）

```bash
python bundled-skills/get-ddl/scripts/get_ddl.py <表名> [-s <schema>]
```

### 2. 提取多张表

```bash
python bundled-skills/get-ddl/scripts/get_ddl.py <表名1> <表名2> <表名3> [-s <schema>]
```

### 3. 输出到指定目录（生成文件）

```bash
python bundled-skills/get-ddl/scripts/get_ddl.py <表名> -o <输出目录> [-s <schema>]
```

### 4. 模糊搜索表名

```bash
python bundled-skills/get-ddl/scripts/get_ddl.py --list <关键字> [-s <schema>]
```

## 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `tables` | 表名，支持多个 | 必填 |
| `-s / --schema` | Schema 名称 | `YOUR_SCHEMA` |
| `-o / --output-dir` | 输出目录（不指定则只输出控制台） | 无 |
| `-l / --list` | 模糊搜索表名 | - |

## 常用 Schema

请根据实际项目配置，示例：

| Schema | 说明 |
|--------|------|
| `YOUR_SCHEMA` | 默认 schema |

## 输出内容

每张表的 DDL 包含三部分：
1. **建表语句** — `CREATE TABLE`
2. **字段注释** — `COMMENT ON COLUMN`
3. **索引** — `CREATE INDEX`

## 注意事项

- 如果表不存在会提示 `[ERROR] 表 XXX 不存在`，建议用 `--list` 模糊搜索
- 数据库连接配置在本文件「使用者配置」表格中，脚本启动时自动解析
