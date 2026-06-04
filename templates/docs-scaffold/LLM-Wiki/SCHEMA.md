# SCHEMA.md —— 项目文档 LLM Wiki 页面模板

> 本文件是 [AGENTS.md](./AGENTS.md) 的附属约束，定义每类 wiki 页面的**字段与结构标准**。
> AI 在生成或更新 wiki 页时，**必须严格按本文件的模板**。字段不齐就不要提交。
>
> 本 SCHEMA 为项目无关的通用骨架，通常无需按项目修改。

---

## 通用规则（所有页面共用）

### Frontmatter 必填字段

```yaml
---
title: "页面标题"               # 必填，人类可读
type: summary                 # 必填，枚举：summary | concept | entity | synthesis | query
tags: [标签1, 标签2]            # 必填，至少 1 个
sources:                      # 必填，来源 raw 文件路径清单
  - ../../2.0需求分析/XXX.md
last_updated: YYYY-MM-DD      # 必填
confidence: 0.9               # 可选，0~1，依据：来源数 + 质量 + 新旧 + 交叉引用
lifecycle: active             # 必填，枚举：active | deprecated | pending | superseded | draft
superseded_by: null           # 若 lifecycle = superseded，填替代文件路径
---
```

### 正文必选章节

每个页面必须有 `## 关联` 段落，列出 `[[双向链接]]`，至少 1 条。

### 来源锚链格式

```markdown
退款申请需在订单完成后 7 日内发起 [源: 2.0需求分析/退款流程V2.md#3.1]。
```

路径相对于 `LLM-Wiki/` 目录。章节名用原文档的标题。

---

## 1. Summary 页面（`summaries/<slug>.md`）

**用途：** 每份 raw 文档的压缩版。一篇 raw = 一篇 summary。

**文件名：** raw 源文件名去扩展名 + kebab-case，例如 `退款流程V2.md` → `退款流程-v2.md`。

**模板：**

```markdown
---
title: "退款流程 V2 需求文档"
type: summary
tags: [需求, 售后, 退款]
sources:
  - ../../2.0需求分析/退款流程V2.md
last_updated: 2026-05-10
confidence: 0.9
lifecycle: active
---

# 退款流程 V2 需求文档

## 一句话摘要
用户下单后 7 日内可发起全额退款，系统自动原路返回 [源: 2.0需求分析/退款流程V2.md#1].

## 核心要点（3-5 条）
- **触发条件**：订单状态为"已支付"或"已发货"，且距支付时间 < 7 天 [源: 2.0需求分析/退款流程V2.md#3.1]
- **审核流程**：金额 < 500 元自动通过，≥ 500 元需客服审核 [源: 2.0需求分析/退款流程V2.md#3.2]

## 涉及实体
- 模块：[[entities/modules/订单中心]]、[[entities/modules/客服后台]]
- 服务：[[entities/services/退款服务]]
- 数据表：[[entities/tables/t-refund-order]]、[[entities/tables/t-order-main]]
- 角色：[[entities/roles/客服]]、[[entities/roles/用户]]

## 涉及概念
- [[concepts/全额退款]]、[[concepts/原路返回]]

## ⚠️ 矛盾或疑点
- （如有冲突，保留两种说法 + 来源）

## 关联
- 前置需求：[[summaries/订单支付流程-v1]]
- 后续实施：[[summaries/退款实施方案]]
- 对应测试：[[summaries/退款测试用例]]

## 原文链接
- [2.0需求分析/退款流程V2.md](../../2.0需求分析/退款流程V2.md)
```

**字数要求：** 一句话摘要 ≤ 50 字；核心要点每条 ≤ 80 字；整体主体 ≤ 800 字。

---

## 2. Concept 页面（`concepts/<名称>.md`）

**用途：** 业务术语、领域模型、规则类概念。

```markdown
---
title: "全额退款"
type: concept
aliases: [全退, 完整退款]
tags: [售后, 退款, 业务规则]
sources:
  - ../../2.0需求分析/退款流程V2.md
last_updated: 2026-05-10
lifecycle: active
---

# 全额退款

## 定义
订单按用户实际支付金额（含优惠券抵扣后）全额退回到原支付账户 [源: 2.0需求分析/退款流程V2.md#1]。

## 本质
将订单状态从"已支付"回滚到"已取消"，同时触发资金回路、库存回滚、积分回收 [源: 2.0需求分析/退款流程V2.md#3]。

## 关键规则
- 仅订单完成 7 天内可发起
- 优惠券随订单作废，积分原路回收

## 边界与例外
- **不适用场景**：虚拟商品、已核销优惠券
- **特殊情况**：部分发货订单走"部分退款"流程，不在此概念范围

## 关联实体
- [[entities/services/退款服务]]
- [[entities/tables/t-refund-order]]

## 关联概念
- [[concepts/部分退款]]、[[concepts/原路返回]]

## 关键来源
- [[summaries/退款流程-v2]]

## 关联
- [[concepts/订单状态机]]
```

---

## 3. Entity 页面

### 3.1 Module（`entities/modules/<名称>.md`）

```markdown
---
title: "订单中心"
type: entity
entity_type: module
tags: [核心模块]
sources:
  - ../../../1.0产品调研/产品架构.md
  - ../../../2.0需求分析/订单流程V1.md
last_updated: 2026-05-10
lifecycle: active
---

# 订单中心

## 定义
负责订单创建、支付、发货、完成、退款等完整生命周期的业务模块 [源: 1.0产品调研/产品架构.md#4.2]。

## 核心职责
- 订单状态管理
- 订单拆单/合单
- 支付对接
- 售后入口

## 关键服务
- [[entities/services/订单服务]]
- [[entities/services/支付服务]]

## 关键数据表
- [[entities/tables/t-order-main]]
- [[entities/tables/t-order-item]]

## 相关需求（按时间倒序）
- 2026-Q2 · [[summaries/退款流程-v2]]
- 2026-Q1 · [[summaries/订单流程-v1]]

## 关联
- 上游：[[entities/modules/商品中心]]
- 下游：[[entities/modules/物流中心]]
```

### 3.2 Service（`entities/services/<名称>.md`）

字段同 module，`entity_type: service`。增加：
- `## 主要接口`（列 API 端点，链接到 `entities/apis/`）
- `## 依赖服务`

### 3.3 Table（`entities/tables/<表名>.md`）

```markdown
---
title: "t_order_main - 订单主表"
type: entity
entity_type: table
tags: [数据表, 订单]
sources:
  - ../../../2.0需求分析/订单流程V1.md
last_updated: 2026-05-10
lifecycle: active
---

# t_order_main（订单主表）

## 表说明
存储订单核心信息。

## 关键字段
| 字段 | 类型 | 说明 | 来源 |
|---|---|---|---|
| id | bigint | 主键 | [源: 2.0需求分析/订单流程V1.md] |
| order_no | varchar(32) | 订单号 | [源: 2.0需求分析/订单流程V1.md] |
| status | tinyint | 订单状态，枚举见 [[concepts/订单状态机]] | [源: 2.0需求分析/订单流程V1.md] |

## 涉及需求
- [[summaries/订单流程-v1]]

## 变更历史
- 2026-03 · 新增 `refund_status` 字段

## 关联
- 所属模块：[[entities/modules/订单中心]]
```

### 3.4 API（`entities/apis/<路径>.md`）

```markdown
---
title: "POST /api/v1/refund/apply"
type: entity
entity_type: api
method: POST
path: /api/v1/refund/apply
tags: [API, 退款]
sources:
  - ../../../2.0需求分析/退款流程V2.md
last_updated: 2026-05-10
lifecycle: active
---

# POST /api/v1/refund/apply

## 用途
用户发起退款申请 [源: 2.0需求分析/退款流程V2.md#接口定义].

## 文档级信息（不保证代码一致，代码行为请查 GitNexus）
- 请求参数：order_no, refund_reason, refund_amount
- 响应：refund_id, status

<!-- 需 GitNexus 补充：实际实现类、调用链、影响范围 -->

## 关联
- 所属服务：[[entities/services/退款服务]]
- 涉及需求：[[summaries/退款流程-v2]]
```

### 3.5 Role（`entities/roles/<角色名>.md`）

字段同 module，`entity_type: role`。关注该角色能做什么、权限边界。

---

## 4. Synthesis 页面（`synthesis/<slug>.md`）

**用途：** 跨文档综合，例如"退款链路全景"、"用户下单到完成的全流程"。

````markdown
---
title: "退款链路全景"
type: synthesis
tags: [综合, 退款, 链路]
sources:
  - ../../2.0需求分析/退款流程V2.md
  - ../../4.0需求实施/退款实施方案.md
last_updated: 2026-05-10
lifecycle: active
---

# 退款链路全景

## 问题
退款从用户点击"申请退款"到资金到账的完整链路是什么？涉及哪些模块、服务、数据表、外部系统？

## 答案概要
...（综合 3+ 来源的答案，每句带来源锚链）

## 链路图（mermaid）
```mermaid
graph LR
用户 --> 订单中心
订单中心 --> 退款服务
退款服务 --> 支付网关
退款服务 --> 客服审核
```

## 涉及实体
- 模块：[[entities/modules/订单中心]]、[[entities/modules/客服后台]]

## 关联需求
- [[summaries/退款流程-v2]]

## 开放问题（需人类确认）
- Q1：当退款发起后订单又被物流发出，系统如何处理？raw 里没写。

## 关联
- [[concepts/全额退款]]
````

---

## 5. Query 页面（`queries/<YYYY-MM-DD-slug>.md`）

**用途：** 归档有价值的问答。

```markdown
---
title: "优惠券字段是哪一期需求加的？"
type: query
tags: [查询归档, 优惠券]
asked_by: human
asked_at: 2026-05-10
sources:
  - ../../2.0需求分析/优惠券需求V1.md
last_updated: 2026-05-10
---

# 优惠券字段是哪一期需求加的？

## 问题
在 t_order_main 里看到 `coupon_id` 字段，这个字段是什么时候、哪一期需求加进来的？

## 答案
该字段在 **2026-Q1 优惠券需求 V1 迭代** 中加入 [源: 2.0需求分析/优惠券需求V1.md#3.2]。

## 涉及
- [[summaries/优惠券需求-v1]]
- [[entities/tables/t-order-main]]
- [[concepts/优惠券]]

## 关联
- 相关问答：[[queries/2026-04-15-coupon-deduction-rule]]
```

---

## 6. 主索引（`index.md`）

由 AI 每次 Ingest 后更新。按 `## 模块 / ## 服务 / ## 数据表 / ## API / ## 概念 / ## 摘要 / ## 综合 / ## 问答` 八大类罗列最新条目。

---

## 7. Overview（`overview.md`）

项目总览，由 AI 维护。`<!-- human-edited -->` 段落**任何情况下 AI 不得改动**。

---

## 8. SCHEMA 试用期声明

v0.1 草稿。第一次完整 Ingest 跑完后按实际问题迭代。修改 SCHEMA 由人类操作，AI 不得自改。
