<!-- snippet: gitnexus-workflow.md | 选注入 | 适用: 全部 AI 工具 | 前置: gitnexus MCP 已安装 -->

## GitNexus 工作流

> GitNexus 是**地图**，IDE 搜索是**放大镜**。先看地图定路线，再用放大镜看细节。

### 前置条件

本项目**必须**在 GitNexus 中完成索引后，AI 才能开始改码。验证命令：

```
gitnexus.list_repos
→ 应能看到 {{nameEn}} 已出现在列表中
```

未索引时**必须**先执行：

```
gitnexus.analyze <项目绝对路径>
```

### 改码前 3 问（强制）

任何 AI 对 `{{serviceDir}}/` 下的代码修改前，**必须**先回答：

1. **这段逻辑怎么走的？** → `gitnexus.query "<功能关键词>"`
2. **谁调用这个方法？** → `gitnexus.context <类/方法>`
3. **改完会炸到谁？** → `gitnexus.impact <类/方法>`

没有这 3 步的答案，**不能**直接编辑代码。

### 典型场景对应命令

| 场景 | 命令 | 产物 |
|---|---|---|
| 新人接手项目 | `gitnexus.query "用户下单流程"` | 完整调用链路图 |
| 改公共方法前 | `gitnexus.impact <方法全名>` | 所有受影响的模块 |
| 重命名类/字段 | `gitnexus.rename <旧名> <新名>` | 跨文件安全重命名 |
| 提交前自检 | `gitnexus.detect_changes` | 影响的执行流程 |
| 跨项目调研 | `gitnexus.query "<关键词>" --repo=<其他repo>` | 多项目联合检索 |

### 与 IDE 搜索的配合

```
  需求：找到 "订单退款" 相关代码
      ↓
┌─── GitNexus ───┐     ┌─── IDE 搜索 ───┐
│ query → 调用链  │     │ 全文匹配 refund │
└────────────────┘     └─────────────────┘
      │                       │
      └────── 交叉验证 ────────┘
              ↓
         精准定位 + 全局影响
```

### 防幻觉原则

- AI **不能**说"这个方法应该是 xxx 实现的"——**必须**用 GitNexus 验证
- 写代码引用外部类**必须**用 GitNexus 确认该类/方法真实存在
- 修改 API 签名**必须**先 `api_impact` 查看外部调用方

### AI 自我检查清单

```
□ GitNexus 已索引本仓库？
□ 已 query 过相关执行流程？
□ 已 impact 过要改的方法？
□ 改动范围是否与 impact 结果一致？
□ 提交前已 detect_changes？
```
