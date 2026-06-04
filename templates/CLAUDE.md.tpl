# CLAUDE.md · {{nameZh}}（{{nameEn}}）

> 面向 Claude Code 的项目入口文件。
> 所有 AI 协作规则请看 [AGENTS.md](./AGENTS.md)。

## 快速上下文

- 项目中文名：{{nameZh}}
- Java 包：{{javaPackage}}
- 文档目录：{{docsDir}}/（SDD 六阶段结构）
- 后端目录：{{serviceDir}}/
- 管理端：{{nameEn}}-ui-admin/

## 必读

开始任何任务前，AI **必须**阅读：
1. [AGENTS.md](./AGENTS.md) — 本项目 AI 协作规则
2. [{{docsDir}}/0.0项目会话记录/会话记录.txt]({{docsDir}}/0.0项目会话记录/会话记录.txt) — 项目起源与关键决策
3. 对应任务相关的 `{{docsDir}}/2.0需求分析/*.md` 设计方案

## 常用命令

```powershell
# 后端构建
cd {{serviceDir}}; mvn clean install -DskipTests

# 后端启动
cd {{serviceDir}}/{{artifactPrefix}}-server; mvn spring-boot:run

# 管理端启动
cd {{nameEn}}-ui-admin; pnpm dev

# GitNexus 索引
gitnexus.analyze "{{location}}"
```

## 目录导航

```
{{location}}/
├── AGENTS.md                   ← 规则
├── CLAUDE.md                   ← 本文件
├── README.md                   ← 项目说明
├── {{docsDir}}/                ← 所有文档
│   ├── 0.0项目会话记录/
│   ├── 1.0产品调研/
│   ├── 2.0需求分析/
│   ├── 3.0测试案例/
│   ├── 4.0需求实施/
│   ├── 5.0功能测试/
│   └── 6.0项目管理/
├── {{serviceDir}}/             ← 后端 ({{backend_status}})
├── {{nameEn}}-ui-admin/        ← 管理端 ({{admin_status}})
└── {{nameEn}}-ui-member/       ← 会员端 ({{member_status}})
```

## 版本

- 初始化：由 /project-spark v0.4 生成
- 当前版本：{{version}}
