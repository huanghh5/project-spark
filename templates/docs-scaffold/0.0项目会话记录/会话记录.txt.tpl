====== 项目种子会话记录 ======
项目名称：{{nameZh}}（{{nameEn}}）
创建时间：{{createdAt}}
创建方式：/project-spark Skill v0.4 自动生成

------ 一句话描述 ------
{{oneLiner}}

------ 项目身份字段 ------
- 中文名：      {{nameZh}}
- 英文名：      {{nameEn}}
- Maven groupId：   {{groupId}}
- 模块前缀：     {{artifactPrefix}}
- Java 包名：    {{javaPackage}}
- 版本号：      {{version}}
- 代码位置：     {{location}}

------ 后端骨架决策 ------
- 动作：       {{backend.action}}        # clone / skip
- 来源：       {{backend.source}}
- 分支/Tag：    {{backend.branch}}
- 保留模块：     {{backend.keepModules}}
- 包名替换：     cn.iocoder.yudao → {{javaPackage}}

------ 前端决策 ------
- admin：      {{frontend.admin.action}}  # clone / skip
  源：        {{frontend.admin.source}}
- member：     {{frontend.member.action}} # clone / skip
  源：        {{frontend.member.source}}

------ AI 协作配置 ------
- 规则集成：     {{aiCollab.rulesSource}}  # 继承工作区全局 AGENTS.md
- 预置条款片段：   {{aiCollab.snippets}}
- 预置 Skill：   {{aiCollab.presetSkills}}
- 预置 MCP：    {{aiCollab.presetMcp}}

------ 初次讨论备忘 ------
（以下内容由用户自行补充 / Qoder 后续追加）

1）业务目标：
2）核心用户：
3）关键场景：
4）特殊约束：
5）待确认事项：

------ 接下来做什么 ------
  ✅ 根目录已生成 AGENTS.md / CLAUDE.md / README.md
  ⏭ 进入 1.0产品调研/ —— 填写行业背景、竞品分析
  ⏭ 或直接进入 2.0需求分析/ —— 编写 PRD
  ⏭ 如需要代码骨架，进入 {{nameEn}}-service / {{nameEn}}-ui-admin
