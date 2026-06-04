# /project-spark — AI-Powered SDD Project Scaffolding Skill v0.4

[中文](./README.md) | **English**

> Spark a new project from a single sentence. Generates a complete **SDD 6-stage** project skeleton with AI collaboration rules baked in.

---

## What is project-spark?

`project-spark` is an AI Agent Skill that bootstraps a fully-structured project root directory from a one-line description. It:

- **Asks smart questions** (3 rounds: identity → architecture → AI preferences) or accepts a pre-filled config
- **Generates 20+ files** — AGENTS.md, CLAUDE.md, README, docs scaffold, LLM-Wiki knowledge base, and more
- **Optionally clones** [ruoyi-vue-pro](https://gitee.com/zhijiantianya/ruoyi-vue-pro) backend/frontend and batch-renames packages
- **Injects AI collaboration best practices** — SDD workflow, progressive disclosure, memory bootstrap, testing guardrails

Works with **Claude Code / Qoder / Trae / Codex CLI / Cursor** and any agent that understands SKILL.md.

---

## Quick Start

### Mode A: Guided Q&A

```
/project-spark Build a smart campus admin system
```

The skill enters 3 rounds of questions, then generates the full project skeleton.

### Mode B: Config File

```
/project-spark --config ./project-init.json
```

Pre-fill `project-init.json` (see [templates/project-init.example.json](./templates/project-init.example.json)) and skip the Q&A.

---

## What You Get

```
<your-project>/
├── AGENTS.md              ← 3-layer assembly (global rules + 6 snippets + project-specific)
├── CLAUDE.md              ← Claude Code entry point
├── README.md              ← Auto-filled project readme
├── .gitignore             ← Java/Vue/Node hybrid ignore rules
├── .claude/
│   └── settings.local.json
├── .project-init.json     ← Config snapshot (for audit trail)
├── <nameEn>-docs/         ← SDD 6-stage docs + LLM-Wiki knowledge base
│   ├── 0.0 Session Records/
│   ├── 1.0 Product Research/   ← Proposal / Plan / PRD templates
│   ├── 2.0 Requirements Analysis/
│   ├── 3.0 Test Cases/
│   ├── 4.0 Implementation/
│   ├── 5.0 Functional Testing/
│   ├── 6.0 Project Management/
│   └── LLM-Wiki/          ← AI-writable knowledge base (docs only)
├── <nameEn>-service/      ← [optional] Backend skeleton (Spring Boot)
├── <nameEn>-ui-admin/     ← [optional] Admin frontend (Vue 3)
└── <nameEn>-ui-member/    ← [optional] Member frontend (uni-app)
```

---

## Standalone Usage (No AI Agent Required)

```bash
# 1. Validate config
python scripts/validate.py ./project-init.json

# 2. Render project root
python scripts/render_root.py ./project-init.json

# 3. [optional] Pull code skeleton
python scripts/clone_and_rename.py ./project-init.json
```

---

## Design Philosophy

| Principle | Description |
|-----------|-------------|
| **Root directory orchestrator** | Only scaffolds root + docs — no Java/Vue template maintenance |
| **git clone + batch rename** | Code skeleton from community repos, zero sync overhead |
| **3-layer AGENTS.md** | Global rules → pluggable snippets → project-specific config |
| **Dual trigger modes** | Guided (beginner-friendly) / Config file (power users) |
| **AI rules auto-injection** | SDD, progressive disclosure, memory bootstrap — reusable across projects |
| **Docs/code dual channel** | Docs → LLM-Wiki (knowledge compiler); Code → GitNexus (call graph), never cross |

---

## Compatible AI Agents

| Agent | How to use |
|-------|-----------|
| **Claude Code** | Place in `.claude/skills/` or use via slash command |
| **Qoder** | Place in skills directory, trigger with `/project-spark` |
| **Trae** | Place in project `.trae/skills/` |
| **Codex CLI** | Reference SKILL.md in your workflow |
| **Cursor** | Add to `.cursor/skills/` |

---

## Config Fields (Quick Reference)

See [references/field-dict.md](./references/field-dict.md) for full details:

| Field | Example | Description |
|-------|---------|-------------|
| `identity.nameZh` | Smart Campus | Project name (Chinese) |
| `identity.nameEn` | smart-campus | English name (dir/module prefix) |
| `identity.groupId` | com.school | Maven groupId |
| `identity.javaPackage` | com.school.campus | Java root package |
| `backend.action` | clone / skip | Pull backend skeleton? |
| `frontend.admin.action` | clone / skip | Pull admin frontend? |

---

## Bundled Skills

Two skills come pre-packaged in `bundled-skills/`:

| Skill | Description | Requirement |
|-------|-------------|-------------|
| **read-drawio** | Parse and read Draw.io (.drawio) flowchart files | Python 3.8+ |
| **db-query** | Oracle general query — DDL / data / count / describe / search tables | Python 3.8+ + `oracledb` |

---

## Requirements

- Python 3.8+
- Git (for optional code skeleton cloning)

---

## Changelog

| Version | Changes |
|---------|---------|
| v0.4 | AI collaboration best practices → AGENTS.md snippets, memory bootstrap, LLM-Wiki knowledge base |
| v0.3 | Dual trigger modes (guided + config) |
| v0.2 | git clone + batch rename engine |
| v0.1 | Basic root directory rendering |

---

## License

[MIT](./LICENSE)
