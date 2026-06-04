# {{nameZh}} 项目文档 · LLM-Wiki

> 这是 **{{nameZh}}（{{nameEn}}）** 项目的**文档编译器**。它把 `{{docsDir}}/0.0~6.0` 的原始 SDD 文档（raw 原料）"编译"成结构化、可追溯、可查询的 wiki。
>
> **范围边界**：只负责项目文档层。代码层的问题（调用链、影响面、字段读写点）请交给 [GitNexus](../../AGENTS.md)。

---

## 快速启动（五步）

### Step 1 · 读契约
```
先读 AGENTS.md + SCHEMA.md，再动手。
```

### Step 2 · 首次 Ingest（单篇试跑）
从 `{{docsDir}}/2.0需求分析/` 里挑**一篇最短、最典型**的文档，让 AI 执行：
```
ingest {{docsDir}}/2.0需求分析/<选中的一篇>
```
AI 会生成 `summaries/` + `entities/` + `concepts/` 的首批页面，然后**暂停**等你审核。

### Step 3 · 人工审核 & 校准
检查：
- ☐ 每条断言都带了 `[源: ...]` 锚链
- ☐ frontmatter 字段齐全（type / tags / sources / last_updated / lifecycle）
- ☐ 双向链接 `[[...]]` 没有死链
- ☐ 没有猜代码行为的地方（必要时用 `<!-- 需 GitNexus 补充 -->` 标注）

不符合的地方直接告诉 AI 调整，或者让它改 `SCHEMA.md` 补规则。

### Step 4 · 批量 Ingest
审核通过后，让 AI 按目录批量执行：
```
ingest {{docsDir}}/2.0需求分析/
ingest {{docsDir}}/3.0测试案例/
...
```
每次 ingest 超过 5 篇会先列清单等你确认。

### Step 5 · Lint 体检
隔一段时间跑一次：
```
跑一次 lint
```
AI 会产出 `lint-report.md`，列出孤儿页、死链、陈旧页、矛盾断言等，交你确认再修。

---

## 目录说明

| 目录 | 内容 | 读写 |
|---|---|---|
| `AGENTS.md` | AI 行为契约（硬性规则） | 人类维护 |
| `SCHEMA.md` | 5 类页面的字段与结构模板 | 人类维护 |
| `README.md` | 本文件 | 人类维护 |
| `index.md` | 主索引 | AI 维护 |
| `overview.md` | 项目总览（含 `<!-- human-edited -->` 段） | AI + 人类共同维护 |
| `log.md` | 追加式操作日志 | AI 追加 |
| `lint-report.md` | 最近一次 lint 报告 | AI 可重写 |
| `summaries/` | 每份 raw 文档的摘要（一份 raw = 一份 summary） | AI 维护 |
| `entities/modules/` | 业务模块 | AI 维护 |
| `entities/services/` | 服务 | AI 维护 |
| `entities/tables/` | 数据表 | AI 维护 |
| `entities/apis/` | API 端点 | AI 维护 |
| `entities/roles/` | 角色权限 | AI 维护 |
| `concepts/` | 业务术语、领域概念 | AI 维护 |
| `synthesis/` | 跨文档综合（链路图、业务全景） | AI 维护 |
| `queries/` | 归档的高质量问答 | AI 维护（人类确认后） |
| `views/` | Obsidian Graph 截图、mermaid 可视化（可选） | 人类维护 |

---

## 典型用法

### 想知道"某需求是哪一期引入的"
```
查一下 coupon_id 这个字段是哪一期需求加的
```
AI 读 `index.md` → 找到相关 `summaries/` + `entities/tables/` → 综合回答。

### 想让 AI 自动整理新增的一批需求
```
ingest {{docsDir}}/2.0需求分析/2026-Q3/
```

### 想导出"退款"相关的全景
```
做一份退款链路的 synthesis
```

### 想检查 wiki 健康度
```
跑一次 lint
```

---

## 与 GitNexus 的分工

| 问题类型 | 问谁 | 示例 |
|---|---|---|
| 需求/产品/业务规则 | 本 wiki | "退款流程有哪些？" |
| 字段定义、来源、变更历史 | 本 wiki | "refund_status 字段从哪一期加的？" |
| 代码调用链、影响面 | GitNexus | "改这个方法影响谁？" |
| 字段在代码里的读写点 | GitNexus | "这个字段被哪些类引用？" |
| API 实际实现逻辑 | GitNexus | "这个接口内部怎么跑的？" |

---

> 本 LLM-Wiki 骨架由 `/project-spark` Skill v0.4 生成。
> 模板来源：基于 LLM-Wiki 知识库编译器规范设计
