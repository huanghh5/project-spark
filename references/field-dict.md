# 字段字典（field-dict.md）

> `/project-spark` 收集的所有字段定义、默认值推断规则与示例。

---

## 组 1 · 身份字段（必填）

### 1.1 `identity.nameZh`（项目中文名）
- **类型**：string
- **默认推断**：从用户描述首句抽取
- **示例**：`智能采购管理系统`
- **用途**：项目 README、AGENTS.md 标题

### 1.2 `identity.nameEn`（项目英文短名）
- **类型**：string
- **命名规则**：小写字母 + 数字，3-20 字符，不含 `-` `_`
- **默认推断**：从中文名翻译 → 取首字母缩写（3 个候选）
- **示例**：`spms` / `ipurchase` / `smartpurchase`
- **用途**：子工程前缀、Java 包名末段、Docker 镜像名
- **⚠️ 一旦确定不可改**：是所有后续命名的根

### 1.3 `identity.groupId`（Maven groupId）
- **类型**：string
- **命名规则**：`com.<公司>.<项目>` 或 `com.<公司>.boot`
- **默认推断**：上次使用值（项目记忆） → `com.<用户域>.boot`
- **示例**：`com.example.boot` / `com.mycompany.boot`

### 1.4 `identity.artifactPrefix`（模块前缀）
- **类型**：string
- **默认**：同 `nameEn`
- **示例**：`spms` → 生成 `spms-server` / `spms-module-system`

### 1.5 `identity.javaPackage`（Java 根包名）
- **类型**：string
- **命名规则**：`<groupId>.<nameEn>` 或 `com.<公司>.<nameEn>`
- **默认推断**：自动拼接
- **示例**：`com.example.spms`
- **保留字黑名单**：`java` / `javax` / `system` / `sun` / `oracle`

### 1.6 `identity.version`（初始版本号）
- **类型**：string
- **默认**：`2026.03-jdk8-SNAPSHOT`（跟芋道风格）
- **示例**：`2026.03-jdk8-SNAPSHOT` / `1.0.0-SNAPSHOT`

---

## 组 2 · 架构形态（影响生成结构）

### 2.1 `backend.action`（是否拉取后端骨架）
- **枚举**：`clone` | `skip`
- **默认**：`clone`
- **说明**：`skip` 只搭根目录文档结构，后端代码用户自理

### 2.2 `backend.source`（后端 git 地址）
- **默认**：`https://gitee.com/zhijiantianya/ruoyi-vue-pro.git`（JDK8 单体版）
- **备选**：见 `yudao-source-list.md`

### 2.3 `backend.branch`（分支）
- **默认**：`master`

### 2.4 `backend.keepModules`（保留的业务模块）
- **类型**：string[]
- **可选值**：`system` / `infra` / `member` / `mp` / `pay` / `mall` / `crm` / `erp` / `iot` / `mes` / `bpm` / `report` / `ai`
- **默认**：`["system", "infra"]`

### 2.5 `backend.rename`（是否自动批量改名）
- **类型**：boolean
- **默认**：`true`
- **说明**：关闭则只 clone 不改，用户自己处理（调试用）

### 2.6 `frontend.admin.action`
- **枚举**：`clone` | `skip`
- **默认**：`clone`

### 2.7 `frontend.admin.source`
- **默认**：`https://gitee.com/zhijiantianya/yudao-ui-admin-vue3.git`

### 2.8 `frontend.admin.stack`
- **枚举**：`vue3-element-plus` | `vue3-tdesign`
- **默认**：`vue3-element-plus`

### 2.9 `frontend.member.action`
- **枚举**：`clone` | `skip`
- **默认**：`skip`（会员端多数项目不需要）

### 2.10 `frontend.member.source`
- **默认**：`https://gitee.com/zhijiantianya/yudao-mall-uniapp.git`（选装时）

---

## 组 3 · AI 协作配置

### 3.1 `aiCollab.agents`（目标 Agent 工具）
- **类型**：string[]
- **可选**：`qoder` / `cursor` / `claude-code` / `trae` / `antigravity`
- **默认**：`["qoder", "claude-code"]`
- **用途**：决定生成 `CLAUDE.md` / `AGENTS.md` / `.cursorrules` 哪些文件

### 3.2 `aiCollab.rulesSource`（全局规则源）
- **类型**：string（路径）
- **默认**：`<your-workspace>/rule/AGENTS.md`
- **说明**：项目 AGENTS.md 顶部会引用此文件

### 3.3 `aiCollab.presetSkills`（预装 Skills 清单）
- **类型**：string[]
- **可选**：
  - `read-drawio` — 读取 .drawio 流程图
  - `db-query` — Oracle 通用查询（DDL/数据/行数/字段）
  - `api-auto-test` — API 自动化测试
  - `white-box-review` — AI 白盒审查
  - `project-progress` — 项目进度监控
  - `generate-test-cases` — 测试用例生成
- **默认**：`["read-drawio", "db-query", "api-auto-test", "white-box-review"]`

### 3.4 `aiCollab.presetMcp`（预装 MCP）
- **类型**：string[]
- **可选**：`gitnexus` / `markitdown` / `playwright` / `chrome-devtools`
- **默认**：`["gitnexus", "markitdown"]`

---

## 组 4 · 文档与位置

### 4.1 `docs.sddScaffold`
- **类型**：boolean
- **默认**：`true`
- **说明**：是否生成 1.0~6.0 SDD 六阶段目录

### 4.2 `docs.meetingRecord`
- **类型**：boolean
- **默认**：`true`
- **说明**：是否生成 `0.0项目会话记录/` 模板

### 4.3 `location`
- **类型**：string（绝对路径）
- **默认**：`<your-workspace>/project/<nameEn>`
- **校验**：目录不存在 或 存在但为空；非空需用户确认覆盖

---

## 默认值推断引擎

当模式 C（配置单式）被选中时，Skill 必须按以下优先级推断默认值：

1. **项目记忆**：上次执行 `/project-spark` 的 `project-init.json`（若有）
2. **工作区约定**：`<your-workspace>/rule/` 下的全局规则
3. **内置默认**：本文件定义的 defaults
4. **用户输入反推**：中文名→英文名翻译、领域关键词→推荐模块

---

## 字段联动关系

```
nameEn 变化 → artifactPrefix / javaPackage / location 自动同步
groupId 变化 → javaPackage 自动同步
backend.action=skip → backend.keepModules / backend.rename 忽略
frontend.admin.action=skip → frontend.admin.source/stack 忽略
```

Skill 必须在用户修改联动字段时，询问是否同步更新下游字段。
