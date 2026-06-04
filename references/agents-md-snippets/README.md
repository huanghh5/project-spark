# AGENTS.md 条款片段库

> 这些片段是 `/project-spark` 把团队 AI 协作经验注入新项目的**载体**。
>
> 每一份都是可直接嵌入项目 `AGENTS.md` 的独立章节，用 `{{placeholder}}` 标注需要项目上下文替换的字段。

---

## 片段清单

| 片段 | 来源理念 | 何时注入 |
|---|---|---|
| `core-sdd.md` | AI 协作规范「SDD 六阶段」 | **必注入** |
| `progressive-disclosure.md` | AI 协作规范「渐进式披露」 | **必注入** |
| `gitnexus-workflow.md` | AI 协作规范「GitNexus 爆炸半径」 | 勾选 gitnexus MCP 时 |
| `memory-bootstrap.md` | AI 协作规范「主动记忆」 | **必注入** |
| `testing-guardrail.md` | AI 协作规范「双 Agent 对抗」 | 勾选 api-auto-test Skill 时 |
| `llm-wiki.md` | LLM-Wiki「文档编译器」 | 勾选 `docs.llmWiki=true` 时（默认开） |

---

## 拼装顺序

`render_root.py` 在生成 `AGENTS.md` 时按以下顺序拼装：

```
1. 顶部 Frontmatter + 引用 rule/AGENTS.md
2. 项目元信息（中文名/英文名/技术栈）
3. 【团队规范】章节
   ├── core-sdd.md              (必)
   ├── progressive-disclosure.md (必)
   ├── memory-bootstrap.md      (必)
   ├── gitnexus-workflow.md     (选 · 代码层问答)
   ├── llm-wiki.md              (选 · 文档层问答，默认开)
   └── testing-guardrail.md     (选)
4. 【项目专属】章节（动态生成）
   ├── 目录约定（从 docs-scaffold 推导）
   ├── 包名/模块命名
   └── 推荐 Skills 列表
```

---

## 占位符约定

所有片段使用以下占位符，`render_root.py` 会统一替换：

| 占位符 | 替换内容 |
|---|---|
| `{{nameZh}}` | 项目中文名 |
| `{{nameEn}}` | 项目英文名 |
| `{{javaPackage}}` | Java 根包名 |
| `{{artifactPrefix}}` | 模块前缀 |
| `{{docsDir}}` | 文档目录名（默认 `<nameEn>-docs`） |
| `{{serviceDir}}` | 后端目录名（默认 `<nameEn>-service`） |

---

## 维护原则

1. **片段独立**：每个 .md 文件可以单独启用/禁用
2. **可执行语言**：禁止"应该""建议"，全部用"必须""不能"这类机器友好动词
3. **带正反例**：每条规则给 ✅ / ❌ 示例
4. **版本标注**：片段顶部写明适用的 AI 工具（Qoder / Cursor / Claude Code）
