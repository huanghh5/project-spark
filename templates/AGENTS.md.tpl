# {{nameZh}}（{{nameEn}}）· AGENTS.md

<!--
  此文件由 /project-spark 生成 (v0.4)。
  编辑规则：
  - 顶部元信息与「团队规范」章节来自 Skill 模板，升级 Skill 后可重新生成覆盖
  - 「项目专属」章节由本项目团队维护，升级不覆盖
-->

## 全局规则继承

本项目遵循工作区全局规则，请在 `aiCollab.rulesSource` 中配置路径。

---

## 项目元信息

| 项 | 值 |
|---|---|
| **中文名** | {{nameZh}} |
| **英文名** | {{nameEn}} |
| **Java 包** | {{javaPackage}} |
| **模块前缀** | {{artifactPrefix}} |
| **Maven groupId** | {{groupId}} |
| **初始版本** | {{version}} |
| **文档目录** | {{docsDir}}/ |
| **后端目录** | {{serviceDir}}/ |
| **管理端** | {{nameEn}}-ui-admin/ |
| **会员端** | {{memberDir}}  <!-- 若未生成则为 "(未启用)" --> |

---

# 团队规范

以下章节来自 `/project-spark` 的 `agents-md-snippets/`，是团队统一遵循的 AI 协作规则。

{{SNIPPET_CORE_SDD}}

{{SNIPPET_PROGRESSIVE_DISCLOSURE}}

{{SNIPPET_MEMORY_BOOTSTRAP}}

{{SNIPPET_GITNEXUS_WORKFLOW}}

{{SNIPPET_LLM_WIKI}}

{{SNIPPET_TESTING_GUARDRAIL}}

---

# 项目专属

> 以下内容由本项目维护。

## 推荐 Skills

本项目首批推荐使用的 Skills：

{{PRESET_SKILLS_LIST}}

## 推荐 MCP

本项目首批推荐使用的 MCP：

{{PRESET_MCP_LIST}}

## 快速启动

```powershell
# 启动后端（若已 clone 后端骨架）
cd {{serviceDir}}; mvn clean install -DskipTests

# 启动管理端
cd {{nameEn}}-ui-admin; pnpm install; pnpm dev

# 索引到 GitNexus（强烈建议）
gitnexus.analyze "{{location}}"
```

## 项目专属规则

<!-- 在此追加项目自定义规则，不会被 Skill 升级覆盖 -->

（暂无）
