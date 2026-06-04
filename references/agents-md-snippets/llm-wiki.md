<!-- snippet: llm-wiki.md | 选注入 | 适用: 全部 AI 工具 | 前置: docs/LLM-Wiki/ 骨架已生成 -->

## LLM-Wiki 项目文档编译器

> **知识库只对项目文档起作用，不对代码起作用。**
> 文档类问题（需求/字段来源/业务规则/术语）走 `docs/LLM-Wiki/`；代码类问题（调用链/影响面/方法实现）走 GitNexus。两者**不越界**。

### 三层架构

```
docs/
├── 0.0项目会话记录/ ─┐
├── 1.0产品调研/      │
├── 2.0需求分析/      │── 📦 Raw 层：人工原料（AI 只读，不改、不删、不推断）
├── 3.0测试案例/      │
├── 4.0需求实施/      │
├── 5.0功能测试/      │
├── 6.0项目管理/     ─┘
├── LLM-Wiki/        ─── 📖 Wiki 层：AI 唯一可写区（编译切片 + 锚链回 Raw）
└── views/           ─── 🖼  派生视图（基于 Wiki 生成，不手写）
```

### 硬性禁令（Wiki 层）

| 禁令 | 说明 |
|---|---|
| ❌ 修改 Raw 层 | 0.0~6.0 下的文档**只读**，发现错漏只能在 Wiki 里记录 `lifecycle: pending` |
| ❌ 无锚链断言 | Wiki 里每条结论**必须**用 `sources:` 列出来源文档相对路径 |
| ❌ 跨越文档/代码边界 | Wiki 里**不能**写"这个接口的实现是 xxx.java 的 yyy 方法"——代码问题用 GitNexus 查 |
| ❌ 覆盖 human-edited 段 | `overview.md` 的 `<!-- human-edited -->` 段 AI **不得**改动 |
| ❌ 一次 Ingest 多文档 | 每次只处理一份 Raw 文档，便于回溯 |

### 三大工作流

**1. Ingest（编译）**

```
输入：docs/<N.N xxx>/某份 Raw 文档
输出：docs/LLM-Wiki/ 下的 N 张切片（summary + concept/entity/synthesis 若干）
强制：每张切片 frontmatter 必填 type/tags/sources/last_updated/lifecycle
```

**2. Query（检索）**

```
用户：本项目里"XX 字段"是怎么定义的？
→ 先查 docs/LLM-Wiki/concepts/ 或 entities/tables/
→ 命中则引用 sources 原文追溯
→ 未命中则回 Raw 层定位后，补一条 Wiki 切片
```

**3. Lint（体检）**

```
□ 所有切片 frontmatter 字段齐全？
□ sources 锚链路径存在？
□ 有无孤儿页（没被 index.md 收录）？
□ 有无 lifecycle: pending 超过 7 天未处理？
```

### 与 GitNexus 的分工（严格对照）

| 问题类型 | 去哪查 | 举例 |
|---|---|---|
| 字段来源/业务规则 | **LLM-Wiki** | "订单金额字段在需求文档哪一节定义？" |
| 需求生命周期 | **LLM-Wiki** | "这个功能点是否已废弃？被谁取代？" |
| 术语/概念对齐 | **LLM-Wiki** | "会员等级在本项目叫什么？" |
| 方法调用链 | **GitNexus** | "createOrder 被哪些类调用？" |
| 改动爆炸半径 | **GitNexus** | "改这个 DTO 会炸到哪些接口？" |
| 代码实现追溯 | **GitNexus** | "这个计算逻辑在哪个 Service？" |

**判断口诀**：问**人写的文档**就查 LLM-Wiki；问**人写的代码**就查 GitNexus。

### 改码/改文档前 2 问（强制）

任何 AI 在 `{{nameZh}}` 项目里输出结论前**必须**先回答：

1. **这个结论的来源是什么？**
   - 文档类 → `docs/LLM-Wiki/` 命中的切片 + sources 锚链
   - 代码类 → `gitnexus.query` / `gitnexus.context` 结果
2. **我是否跨越了文档/代码边界？**
   - 跨越了 → **停止**，改走另一条通道

### AI 自我检查清单

```
□ 问题是"文档类"还是"代码类"？已走对通道？
□ Wiki 结论是否都有 sources 锚链？
□ 是否改动了 Raw 层？（应为 0）
□ 是否改动了 <!-- human-edited --> 段？（应为 0）
□ 新增切片是否已更新 index.md？
```

### 入口

- 行为契约：`docs/LLM-Wiki/AGENTS.md`
- 页面模板：`docs/LLM-Wiki/SCHEMA.md`
- 主索引：`docs/LLM-Wiki/index.md`
- 项目总览：`docs/LLM-Wiki/overview.md`
