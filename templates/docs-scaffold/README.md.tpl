# {{docsDir}}/ —— 项目文档目录（SDD 六阶段 + LLM-Wiki）

> 本目录是 **{{nameZh}}（{{nameEn}}）** 项目的文档中心，按 **SDD 六阶段** 组织原料，并在 `LLM-Wiki/` 里挂了一台**项目文档编译器**。
>
> ⚠️ **知识库只对项目文档起作用，不对代码起作用。** 代码层的问题交给 [GitNexus](../AGENTS.md)。

---

## 三层架构

```
{{docsDir}}/
├── 📦 Raw 层（只读原料）
│   ├── 0.0项目会话记录/       ← 所有会话、种子记录
│   ├── 1.0产品调研/           ← 行业背景、竞品、用户画像
│   ├── 2.0需求分析/           ← PRD、DESIGN、领域模型
│   ├── 3.0测试案例/           ← 测试用例清单
│   ├── 4.0需求实施/           ← 实施方案、会话记录
│   ├── 5.0功能测试/           ← 测试报告、缺陷
│   └── 6.0项目管理/           ← 迭代计划、复盘、风险
│
├── 📖 LLM-Wiki/               ← 文档编译器（AI 唯一可写）
│   ├── AGENTS.md              ← AI 行为契约
│   ├── SCHEMA.md              ← 页面模板
│   ├── index.md / overview.md
│   ├── summaries/ concepts/ synthesis/ queries/
│   └── entities/{modules,services,tables,apis,roles}/
│
└── 🖼 views/（在 LLM-Wiki 下）  ← 可视化/图表/截图（可选）
```

### 为什么要分 Raw 与 Wiki？

| 维度 | Raw 层 | Wiki 层 |
|---|---|---|
| 产生方 | 人（产品/开发/测试） | AI 编译器 |
| 读写权限 | AI 只读 | AI 可写 |
| 单位粒度 | 一篇完整文档 | 切片（summary / entity / concept …） |
| 追溯方向 | 不追溯 | **每条断言必须锚链回 Raw** |
| 改动成本 | 高（讨论 + 决策） | 低（重新 ingest 即可） |

---

## 标准工作流

### 1️⃣ 写 Raw（人）
按阶段放到对应目录，文档里写清楚**需求、决策、理由**。不用考虑格式统一。

### 2️⃣ 编译 Wiki（AI）
在 `{{docsDir}}/LLM-Wiki/` 里执行：
```
ingest {{docsDir}}/2.0需求分析/<文档名>
```
AI 会读契约（AGENTS.md + SCHEMA.md），按模板切片成 summaries/entities/concepts。

### 3️⃣ 查 Wiki（人 / AI）
```
查一下 退款流程 相关的需求、表、API
```
AI 读 `LLM-Wiki/index.md` + `overview.md` → 找到相关切片 → 综合回答。

### 4️⃣ 体检（AI + 人）
```
跑一次 wiki lint
```
AI 产出 `lint-report.md`，列出孤儿页、死链、陈旧页、矛盾断言。

---

## 与 GitNexus 的分工

| 问题 | 谁回答 |
|---|---|
| "这个需求的业务规则是什么？" | **LLM-Wiki** |
| "这个字段是哪一期需求加的？" | **LLM-Wiki** |
| "改 OrderService.refund() 会影响谁？" | GitNexus |
| "这个 API 的实际实现逻辑是什么？" | GitNexus |

**混合问题**（"需求 X 对应的代码在哪里"）：先 LLM-Wiki 拿到模块/类名，再 GitNexus 查代码位置。

---

## 阶段目录说明

每个阶段目录下都有一份 `README.md`，列出建议产出物、质量清单、AI 协作建议。按需阅读：

- [0.0 项目会话记录](./0.0项目会话记录/)
- [1.0 产品调研](./1.0产品调研/README.md)
- [2.0 需求分析](./2.0需求分析/README.md)
- [3.0 测试案例](./3.0测试案例/README.md)
- [4.0 需求实施](./4.0需求实施/README.md)
- [5.0 功能测试](./5.0功能测试/README.md)
- [6.0 项目管理](./6.0项目管理/README.md)
- [📖 LLM-Wiki（文档编译器）](./LLM-Wiki/README.md)

---

> 骨架由 `/project-spark` Skill v0.4 生成。
