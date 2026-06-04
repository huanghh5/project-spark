<!-- snippet: memory-bootstrap.md | 必注入 | 适用: Qoder / Cursor / Claude Code -->

## 主动记忆（Memory Bootstrap）

> 让 AI 记住你的习惯、项目背景、踩过的坑，下次对话自动沿用。
> 记忆 = AI 的长期经验，不是一次性的对话上下文。

### 本项目推荐植入的主动记忆

AI 在首次进入 `{{nameZh}}`（{{nameEn}}）项目时，**必须**将以下条目写入项目记忆：

#### 1. 项目基本信息（project_introduction）
```
{{nameZh}}（{{nameEn}}）：
  - Java 包: {{javaPackage}}
  - 模块前缀: {{artifactPrefix}}
  - 技术栈: Spring Boot + Vue 3
  - 文档目录: {{docsDir}}/（遵循 SDD 六阶段）
```

#### 2. 开发规范（development_code_specification）
```
本项目代码规范：
  - 重构框架代码时，注释原代码而非删除（方便回滚）
  - 新增 Controller 时同步在 3.0测试案例/ 补充用例
  - 数据库操作必须走 Mapper，禁止在 Service 写 SQL
  - VO/DO/DTO 用 MapStruct 映射，禁止手写 BeanUtils.copy
```

#### 3. 常用工作流（learned_skill_experience）
```
{{nameZh}} 常用工作流：
  - 表结构不清楚 → 使用 db-query Skill 自动获取
  - 读流程图 → 使用 read-drawio Skill 解析 .drawio
  - 生成 API 测试用例 → 使用 api-auto-test Skill
  - 改码前分析影响 → 使用 GitNexus impact
```

#### 4. 踩坑清单（common_pitfalls_experience）
```
{{nameZh}} 常见坑：
  - (首次运行时填空，后续 AI 每遇到新坑需主动写入)
```

### 记忆使用协议

| 场景 | 动作 |
|---|---|
| AI 第一次进入本项目 | 写入以上 4 条记忆 |
| AI 完成复杂任务 | 更新 `learned_skill_experience` |
| AI 踩坑并解决 | 写入 `common_pitfalls_experience` |
| 用户说"记住..." | 按用户意图分类写入 |
| 用户说"忘了..." | 删除对应记忆 |

### 记忆与 AGENTS.md 的分工

```
AGENTS.md （本文件） → 规则、强制约束、所有 AI 都必须遵循
项目记忆             → 经验、偏好、可能失效、需定期 review
会话记录             → 决策过程、追问细节、审计追溯
```

三者合起来，才是完整的 AI 长期工作上下文。

### 禁止事项

- ❌ 不要把**规则**写进记忆（应写 AGENTS.md）
- ❌ 不要把**一次性决定**写进记忆（用会话记录）
- ❌ 不要在记忆里存**大段代码**（太占 Token，应写文档）
- ❌ 不要在记忆里存**敏感信息**（密码、Token、内网地址）
