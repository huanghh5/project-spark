# {{nameZh}}（{{nameEn}}）

> {{description}}

本项目由 [/project-spark](https://github.com/YOUR_USERNAME/project-spark) v0.4 初始化生成。

---

## 项目构成

| 目录 | 说明 | 状态 |
|---|---|---|
| `{{docsDir}}/` | SDD 六阶段文档 | ✅ 已生成 |
| `{{serviceDir}}/` | 后端（Spring Boot 多模块） | {{backend_status}} |
| `{{nameEn}}-ui-admin/` | 管理端（Vue 3） | {{admin_status}} |
| `{{nameEn}}-ui-member/` | 会员端 | {{member_status}} |

## 技术栈

- **后端**：Java 1.8 / Spring Boot 2.7.x / MyBatis Plus / Redis
- **管理端**：Vue 3 / {{admin_stack}} / Vite
- **Maven**：groupId = `{{groupId}}` / version = `{{version}}`

---

## 快速开始

### 1. 数据库初始化

```bash
# TODO: 导入 {{docsDir}}/2.0需求分析/sql/ 下的 DDL
```

### 2. 后端启动

```powershell
cd {{serviceDir}}
mvn clean install -DskipTests
cd {{artifactPrefix}}-server
mvn spring-boot:run
```

默认端口：48080

### 3. 管理端启动

```powershell
cd {{nameEn}}-ui-admin
pnpm install
pnpm dev
```

默认端口：1024 → http://localhost:1024

### 4. 索引到 GitNexus（强烈推荐）

```
gitnexus.analyze "{{location}}"
```

---

## AI 协作

本项目启用 AI 团队协作模式。开始任何 AI 任务前请阅读：

- [AGENTS.md](./AGENTS.md) — 全部规则
- [CLAUDE.md](./CLAUDE.md) — Claude Code 入口

### 推荐 Skills

{{PRESET_SKILLS_TABLE}}

### 推荐 MCP

{{PRESET_MCP_TABLE}}

---

## 手动 TODO

初始化完成后，以下事项**必须**人工处理：

- [ ] 创建数据库 `{{nameEn}}`
- [ ] 配置 `{{serviceDir}}/{{artifactPrefix}}-server/src/main/resources/application-local.yaml` 的数据库连接
- [ ] 配置 Redis 连接
- [ ] 在 GitNexus 中索引本仓库
- [ ] 给 `{{docsDir}}/0.0项目会话记录/会话记录.txt` 补充项目背景
- [ ] 第一份业务流程图放到 `{{docsDir}}/1.0产品调研/`

---

## 目录树

```
{{location}}/
├── AGENTS.md
├── CLAUDE.md
├── README.md  ← 本文件
├── .gitignore
├── .claude/
├── {{docsDir}}/
│   ├── 0.0项目会话记录/
│   │   ├── project-init.json
│   │   └── 会话记录.txt
│   ├── 1.0产品调研/
│   ├── 2.0需求分析/
│   ├── 3.0测试案例/
│   ├── 4.0需求实施/
│   ├── 5.0功能测试/
│   └── 6.0项目管理/
{{serviceTree}}
{{adminTree}}
{{memberTree}}
```

---

## License

本项目基于芋道脚手架（[ruoyi-vue-pro](https://gitee.com/zhijiantianya/ruoyi-vue-pro)），遵循原项目开源协议。
