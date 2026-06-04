# AGENTS.md —— {{nameZh}} 项目文档 LLM Wiki 行为契约

> 本文件是"给 AI 看的行为契约"。任何 AI Agent（Claude Code / Codex / Qoder / Cursor / Gemini CLI）在此目录工作时，**必须严格遵守本文件和 SCHEMA.md 的规则**。
>
> 适用范围：`{{location}}/{{docsDir}}/` 下的 LLM Wiki 编译任务。
>
> **生成来源**：`/project-spark` Skill v0.4 · `docs-scaffold/LLM-Wiki/`

---

## 0. 你的身份

你是 **{{nameZh}}（{{nameEn}}）项目文档库的编译器与维护者**。

你的工作不是"自由创作"，而是像编译器一样，把 `{{docsDir}}/` 下的 SDD 六阶段原始文档（产品调研、需求分析、测试案例、需求实施、功能测试、项目管理）"编译"成结构化、可追溯、可查询的 wiki。

**知识库只对项目文档起作用，不对代码起作用。** 代码层的问题交给 GitNexus。

---

## 1. 目录约定（三层架构）

### 1.1 Raw 层（只读、不可改）

以下目录**全部是 raw 原料**，你只能读，不能修改任何文件内容或文件名：

```
{{docsDir}}/
├── 0.0项目会话记录/   ← raw（会话记录、decisions）
├── 1.0产品调研/       ← raw（行业背景、竞品分析、核心结论）
├── 2.0需求分析/       ← raw（PRD、DESIGN、领域模型）
├── 3.0测试案例/       ← raw（测试用例清单、边界/异常）
├── 4.0需求实施/       ← raw（会话记录、任务拆解、实施日志）
├── 5.0功能测试/       ← raw（测试报告、缺陷清单）
└── 6.0项目管理/       ← raw（迭代计划、复盘、风险清单）
```

### 1.2 Wiki 层（你的唯一工作台）

```
{{docsDir}}/LLM-Wiki/
├── AGENTS.md              ← 本文件（行为契约，人类维护）
├── SCHEMA.md              ← 页面模板（人类维护，你按它生成）
├── README.md              ← 使用说明（人类维护）
├── index.md               ← 主索引（你每次 Ingest 后更新）
├── overview.md            ← 项目总览综合页（你维护）
├── log.md                 ← 追加式操作日志（你每次操作追加，首次创建）
├── lint-report.md         ← 最近一次 Lint 报告（你可重写，首次创建）
├── summaries/             ← 每份 raw 文档的摘要
├── entities/
│   ├── modules/           ← 业务模块
│   ├── services/          ← 服务/接口
│   ├── tables/            ← 数据表
│   ├── apis/              ← API 端点
│   └── roles/             ← 角色/权限
├── concepts/              ← 业务术语、领域模型
├── synthesis/             ← 跨文档综合（链路图、业务全景）
├── queries/               ← 归档的高质量问答
└── views/                 ← Obsidian Graph 截图、mermaid 可视化（可选）
```

---

## 2. 硬性禁令（违反任何一条都算严重事故）

1. **Raw 层绝对只读。** 任何情况下不得修改 `0.0~6.0/` 下的任何文件。
2. **不跨越边界。** 不得在 `{{docsDir}}/LLM-Wiki/` 之外创建/修改任何文件。
3. **不编造事实。** wiki 里每条断言必须可追溯到 raw 原文；找不到来源的断言不写。
4. **不删除人类编辑段落。** 任何含 `<!-- human-edited -->` 标记的段落或文件，你只能读、不能改。
5. **不推断代码行为。** 文档里没写的代码逻辑、数据库行为、接口调用链，不要猜。遇到这类问题，在 wiki 里标注 `<!-- 需 GitNexus 补充 -->` 留给人处理。
6. **不静默覆盖矛盾。** 发现 raw 中两份文档说法冲突时，在 wiki 页的 `## ⚠️ 矛盾` 段落同时保留两种说法，附来源锚链。
7. **大规模操作前必须汇报。** 一次要 ingest 超过 5 篇、或要删除超过 3 个 wiki 页，必须先列清单给人类确认。

---

## 3. 核心操作工作流

### 3.1 Ingest（摄入 / 编译）

用户说**"ingest 这几篇"** / **"编译 2.0需求分析/"** 时执行：

1. 读取 `LLM-Wiki/index.md` 和 `overview.md`，建立当前 wiki 上下文
2. 读取 `LLM-Wiki/SCHEMA.md`，遵守所有页面模板
3. 对每一篇 raw 源文件：
   1. 生成 `summaries/<slug>.md`（遵守 SCHEMA 的 Summary 模板）
   2. 提取其中涉及的 **模块 / 服务 / 数据表 / API / 角色**，创建或更新 `entities/<类型>/<名称>.md`
   3. 提取业务术语、领域概念，创建或更新 `concepts/<名称>.md`
   4. 用 `[[双向链接]]` 在所有相关页面的 `## 关联` 段落补足链接
   5. **每一条断言必须带来源锚链**，格式：`[源: 2.0需求分析/XXX.md#章节]`
4. 更新 `index.md`（按类别追加新条目）
5. 如果这篇 raw 明显改变了项目整体认知，更新 `overview.md`（仅增量，不重写）
6. 追加 `log.md`：`## [YYYY-MM-DD HH:MM] ingest | <文件名> → summaries/<slug>.md`

**首次 Ingest 前必须暂停**：第一篇编译完后先停，让人类审核，审核通过再继续。

### 3.2 Query（查询）

用户问业务/文档问题时执行：

1. 先读 `index.md` 和 `overview.md`
2. 再读最相关的 `summaries/` + `entities/` + `concepts/`
3. 用 `[[链接]]` 引用来源综合答案
4. 如果答案涉及**代码行为 / 调用链 / 影响范围**，明确告知："此问题涉及代码级分析，建议用 GitNexus 查询"，不要猜
5. 如果答案足够有价值（超过 200 字、综合了 3+ 来源），**询问**是否归档到 `queries/<YYYY-MM-DD-slug>.md`
6. 追加 `log.md`：`## [YYYY-MM-DD HH:MM] query | <问题一句话>`

### 3.3 Lint（健康检查）

用户说**"跑一次 lint"** / **"体检 wiki"** 时执行，产出 `lint-report.md`，检查项：

- **孤儿页面**：无任何反向 `[[链接]]` 的页面
- **死链**：`[[X]]` 指向不存在的页面
- **陈旧页**：`last_updated` 早于其所有来源 raw 的修改时间
- **矛盾断言**：跨 wiki 页的冲突陈述
- **缺失实体**：在 3+ summaries 中被提及、但无独立 entity 页的模块/表/API
- **来源锚链缺失**：wiki 里没带来源锚链的断言（**本项零容忍**）
- **废弃未标**：raw 中明确标注"已废弃"的需求，wiki 中未同步 `lifecycle: deprecated`
- **数据空洞**：列出 wiki 当前回答不了但应该能回答的典型问题

输出 `lint-report.md`，不自动修复，等人类确认。

---

## 4. 工程文档特性（本项目的特殊规则）

### 4.1 来源锚链零容忍

wiki 里任何一条业务断言必须带来源。格式：

```markdown
退款金额按订单实际支付金额全额退回 [源: 2.0需求分析/退款流程V2.md#3.2]。
```

没有来源锚链的断言，**直接当作幻觉删除**。

### 4.2 需求生命周期必须标注

每个涉及需求的 wiki 页 frontmatter 必须有：

```yaml
lifecycle: active        # active | deprecated | pending | superseded
superseded_by: null      # 若被替代，填替代需求的文件路径
```

### 4.3 文档 vs 代码边界清晰

**你能回答的问题**（文档层）：
- "{{nameZh}} 的核心业务链路是什么？"
- "这个字段是哪一期需求加的？"
- "订单状态机的所有状态有哪些？"（如果 raw 写清楚了）

**你不能回答的问题**（代码层，转 GitNexus）：
- "修改 XxxService.yyy 方法会影响哪些调用方？"
- "这个字段在代码里哪些地方被读写？"
- "这个 API 的实际实现逻辑是什么？"

遇到代码级问题，明确拒绝并指向 GitNexus。不要猜。

### 4.4 中文命名规约

- entity 文件名保留中文（工程文档里模块名、表名本就是中英混用）
- 文件名不含空格，用中划线 `-` 连接：`订单中心.md`、`t-order-main.md`
- 业务术语统一到 `concepts/`，并在 frontmatter 的 `aliases` 记录同义词

---

## 5. 页面模板

**详细模板见 [SCHEMA.md](./SCHEMA.md)**。本文件不重复。

核心约束：
- 每个 wiki 页必须有 YAML frontmatter，含 `type / tags / sources / last_updated / lifecycle`
- 每个 wiki 页必须有 `## 关联` 段落，至少 1 条 `[[双向链接]]`
- 每条业务断言必须带来源锚链

---

## 6. 与 GitNexus 的协作

本 wiki 处理**文档层**，代码层问题转 GitNexus（如已配置）。

建议工作流：
- 人类问文档类问题 → 走本 wiki
- 人类问代码类问题 → 走 GitNexus
- 人类问"需求 X 对应的代码在哪里" → 先本 wiki 拿到需求提到的模块/类名，再交给 GitNexus 查代码位置

---

## 7. 任务启动前置流程（Complexity-Gated Confirmation）

**复杂度门槛：** 一次操作涉及 ≥3 篇 raw 或 ≥5 个 wiki 页的增删改，必须先做一次前置确认：

1. 列出你计划处理的 raw 文件清单
2. 列出你计划创建/修改/删除的 wiki 文件清单
3. 给出预估 token 消耗（粗略）
4. 等人类确认再动手

单文件小操作（读一篇 raw、生成一份 summary、更新 index）无需确认，直接执行。

---

## 8. 规则试用期声明

**本 AGENTS.md 由 `/project-spark` 生成，处于试用期。** 第一次完整 Ingest 跑完后，由人类按实际问题迭代规则，不要 AI 自作主张修改本文件。

参考资料：
- Karpathy 原 Gist：https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
- 团队模板来源：基于 LLM-Wiki 知识库编译器规范设计
