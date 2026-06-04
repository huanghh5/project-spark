# {{nameZh}} - 项目立项方案书

<!-- TODO: 本模板由 /project-spark 自动生成，带 {{}} 的字段已由配置注入；
     其它字段（并发量/服务器规格/模块清单/迭代周期 等）保留样本值 + TODO 提示，
     请按本项目实际情况逐项调整后删除本段提示。 -->

## 一、项目基本信息

| 项目属性 | 内容 |
|---------|------|
| 项目中文名 | {{nameZh}} |
| 项目英文名 | {{nameEn}} |
| 项目简称 | <!-- TODO: 填项目简称（通常首字母大写驼峰，如 SmartPro） --> |
| 项目阶段 | <!-- TODO: 需求调研 / UI设计 / 正式开发 / 测试 / 上线 --> |
| 预计并发量 | <!-- TODO: 如 100 人同时在线 --> |

## 二、工程命名与初始化配置

基于芋道 `ProjectReactor.java` 一键改名工具，配置如下：

```java
// ========== 项目初始化配置 ==========
String groupIdNew = "{{groupId}}";                      // Maven groupId
String artifactIdNew = "{{artifactPrefix}}";            // Maven artifactId（模块前缀）
String packageNameNew = "{{javaPackage}}";              // Java 包名
String titleNew = "{{nameZh}}";                          // 系统标题
String projectBaseDirNew = projectBaseDir + "-{{artifactPrefix}}-service"; // 新项目目录
```

### 工程改名后目录结构

```
{{artifactPrefix}}-service/                          (原 yudao-init)
├── {{artifactPrefix}}-dependencies/              (依赖版本管理)
├── {{artifactPrefix}}-framework/                 (通用框架层)
│   ├── {{artifactPrefix}}-common/
│   ├── {{artifactPrefix}}-spring-boot-starter-mybatis/
│   ├── {{artifactPrefix}}-spring-boot-starter-redis/
│   ├── {{artifactPrefix}}-spring-boot-starter-security/
│   ├── {{artifactPrefix}}-spring-boot-starter-web/
│   └── ...
├── {{artifactPrefix}}-module-system/             (系统管理模块)
├── {{artifactPrefix}}-module-infra/              (基础设施模块)
├── {{artifactPrefix}}-module-business/           <!-- TODO: 替换为本项目业务模块名，如 procurement -->
├── {{artifactPrefix}}-server/                    (启动入口)
├── sql/
└── pom.xml
```

### 前端工程

```
{{artifactPrefix}}-ui-admin/                 (原 yudao-ui-admin-vue3)
├── src/
│   ├── api/                                 (接口层)
│   ├── views/                               (页面)
│   │   ├── system/                          (系统管理)
│   │   ├── <!-- TODO: 业务模块1 -->/
│   │   ├── <!-- TODO: 业务模块2 -->/
│   │   └── portal/                          (门户首页)
│   ├── components/                          (公共组件)
│   └── router/                              (路由)
└── package.json
```

## 三、技术选型

### 3.1 后端技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| Java | 1.8 (JDK 8) | 运行环境 |
| Spring Boot | 2.7.x | 基础框架 |
| Spring Security | 5.x | 认证授权 |
| MyBatis Plus | 3.5.x | ORM 框架 |
| MySQL | 8.0+ | 主数据库 |
| Redis | 7.x | 缓存/会话/分布式锁 |
| Knife4j | 4.x | API 文档 |
| MapStruct | 1.6.x | 对象映射 |
| Lombok | 1.18.x | 代码简化 |
| Hutool | 5.x | 工具库 |

### 3.2 前端技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| Vue | 3.x | 前端框架 |
| TypeScript | 5.x | 开发语言 |
| Element Plus | 2.x | UI 组件库 |
| Vite | 5.x | 构建工具 |
| Pinia | 2.x | 状态管理 |
| Vue Router | 4.x | 路由管理 |
| Axios | 1.x | HTTP 客户端 |
| ECharts | 5.x | 数据可视化 |

### 3.3 中间件与基础设施

| 组件 | 用途 |
|------|------|
| Redis | 会话缓存、数据缓存、分布式锁、消息队列(Stream) |
| Nginx | 前端静态资源托管、反向代理、负载均衡、SSL终端 |
| MinIO/OSS | 文件存储（附件、图片等） |

## 四、系统架构设计

### 4.1 部署架构

```
                    ┌─────────────┐
                    │   客户端     │
                    │ (浏览器)     │
                    └──────┬──────┘
                           │ HTTPS
                    ┌──────▼──────┐
                    │   Nginx     │
                    │ (端口: 80/443)│
                    ├─────────────┤
                    │ /           │ → 前端静态资源 (Vue3 dist)
                    │ /api        │ → 反向代理到后端
                    └──────┬──────┘
                           │ HTTP
                    ┌──────▼──────┐
                    │ Spring Boot │
                    │ (端口: 48080) │
                    └──┬───────┬──┘
                       │       │
              ┌────────▼─┐  ┌─▼────────┐
              │  MySQL   │  │  Redis   │
              │ (3306)   │  │ (6379)   │
              └──────────┘  └──────────┘
```

### 4.2 前后端分离说明

| 层级 | 说明 |
|------|------|
| 前端 | Vue3 SPA 应用，Vite 构建生成静态文件，由 Nginx 托管 |
| 后端 | Spring Boot RESTful API 服务，提供 JSON 接口 |
| 通信 | 前端通过 Axios 调用后端 `/api/*` 接口，Nginx 反向代理 |
| 认证 | JWT Token 方案，Redis 存储用户会话信息 |

### 4.3 门户与后台管理 - 统一前端方案

采用**同一个前端工程**，通过权限体系区分：

<!-- TODO: 按本项目角色体系调整以下表格 -->

| 角色类型 | 可见模块 | 说明 |
|---------|---------|------|
| 系统管理员 | 全部模块 | 系统配置、用户管理、全局监控 |
| 业务管理员 | <!-- TODO --> | <!-- TODO --> |
| 普通用户 | <!-- TODO --> | <!-- TODO --> |
| 外部协作方 | <!-- TODO --> | <!-- TODO --> |

> **后续扩展建议**：若某类用户门户需要独立域名、独立UI风格、对外公开访问，
> 可新建 `{{artifactPrefix}}-ui-portal` 工程单独开发，共用后端 API。

## 五、功能模块规划

### 5.1 核心业务模块

<!-- TODO: 按本项目业务填充模块清单 -->

| 模块 | 功能 | 优先级 |
|------|------|--------|
| <!-- TODO 模块1 --> | <!-- TODO --> | P0 |
| <!-- TODO 模块2 --> | <!-- TODO --> | P0 |
| <!-- TODO 模块3 --> | <!-- TODO --> | P1 |
| <!-- TODO 模块4 --> | <!-- TODO --> | P2 |

### 5.2 系统基础模块（芋道框架已提供）

| 模块 | 功能 |
|------|------|
| 用户管理 | 用户、角色、部门、岗位、权限 |
| 系统配置 | 菜单、字典、参数、通知公告 |
| 日志管理 | 操作日志、登录日志 |
| 文件管理 | 文件上传、存储配置 |
| 工作流 | 审批流程设计 |

## 六、性能与容量规划

### 6.1 并发需求分析

<!-- TODO: 按本项目实际负载调整指标 -->

| 指标 | 目标值 | 说明 |
|------|--------|------|
| 同时在线用户 | 100 人 | 含门户和后台管理 |
| 日活用户 | 200-500 人 | 预估 |
| 峰值 QPS | ~200 | 按100人同时操作估算 |
| 平均响应时间 | < 500ms | 核心接口 |
| 数据库连接池 | 20-50 | HikariCP |

### 6.2 服务器资源建议

| 资源 | 最低配置 | 推荐配置 | 说明 |
|------|---------|---------|------|
| 应用服务器 | 2核4G | 4核8G | Spring Boot + JVM |
| 数据库服务器 | 2核4G | 4核8G | MySQL 8.0 |
| Redis | 1核2G | 2核4G | 缓存 |
| Nginx | 与应用同机 | 独立部署 | 低并发可合并 |
| 磁盘 | 100G SSD | 200G SSD | 含数据库、日志、附件 |

> **低并发场景**：单台 4核8G 服务器可同时部署 Nginx + Spring Boot + Redis，
> MySQL 建议独立部署。总计 2 台服务器即可满足需求。

### 6.3 Redis 使用规划

| 用途 | Key 前缀 | 过期策略 |
|------|---------|---------|
| 用户 Token | `{{artifactPrefix}}:token:` | 30分钟滑动 |
| 字典缓存 | `{{artifactPrefix}}:dict:` | 永不过期，变更时删除 |
| 验证码 | `{{artifactPrefix}}:captcha:` | 5分钟 |
| 接口限流 | `{{artifactPrefix}}:rate:` | 1分钟滑动窗口 |
| 分布式锁 | `{{artifactPrefix}}:lock:` | 30秒自动释放 |

## 七、安全设计

| 安全措施 | 实现方式 |
|---------|---------|
| 身份认证 | JWT + Redis Token 存储 |
| 权限控制 | RBAC 模型，Spring Security |
| 数据权限 | 部门级数据隔离 |
| 接口安全 | HTTPS、接口签名、防重放 |
| SQL 注入 | MyBatis Plus 参数化查询 |
| XSS 防护 | 输入过滤、输出编码 |
| 操作审计 | 全量操作日志记录 |
| 密码安全 | BCrypt 加密存储 |
| 验证码 | 登录图形验证码 |

## 八、开发环境与工具

| 工具 | 版本/说明 |
|------|---------|
| JDK | 1.8 (JDK 8) (推荐 JDK 8u381+) |
| Maven | 3.8+ |
| Node.js | 18+ (前端构建) |
| IDEA | IntelliJ IDEA 2023+ |
| VS Code | 前端开发备选 |
| Git | 版本管理 |
| Navicat/DBeaver | 数据库管理 |
| Postman/Apifox | 接口调试 |
| Redis Desktop Manager | Redis 可视化 |

## 九、开发计划（建议）

<!-- TODO: 按本项目排期调整 -->

| 阶段 | 周期 | 主要工作 |
|------|------|---------|
| 第一阶段：基础搭建 | 1周 | 项目初始化、环境搭建、数据库设计 |
| 第二阶段：核心开发 | 4-6周 | <!-- TODO: 核心模块 --> |
| 第三阶段：扩展开发 | 2-3周 | <!-- TODO: 扩展模块 --> |
| 第四阶段：测试优化 | 2周 | 集成测试、性能优化、Bug修复 |
| 第五阶段：部署上线 | 1周 | 服务器部署、数据迁移、用户培训 |

## 十、数据库设计规范

<!-- TODO: 按本项目业务调整表前缀 -->

| 规范 | 说明 |
|------|------|
| 表前缀 | 业务表前缀（如 `biz_`、`<!-- TODO 模块前缀 -->`） |
| 主键 | 自增 bigint，字段名 `id` |
| 通用字段 | `creator`、`create_time`、`updater`、`update_time`、`deleted`、`tenant_id` |
| 命名规则 | 小写 + 下划线，如 `purchase_order` |
| 字符集 | utf8mb4 |
| 引擎 | InnoDB |
| 索引 | 查询条件字段必须建索引，联合索引遵循最左匹配 |

## 十一、风险评估与应对

| 风险 | 影响 | 应对措施 |
|------|------|---------|
| 需求变更频繁 | 开发延期 | 迭代开发，MVP 优先核心功能 |
| 芋道框架升级 | 兼容性问题 | 锁定基础版本，谨慎升级 |
| 数据量增长 | 性能下降 | 分页查询、索引优化、归档历史数据 |
| 单点故障 | 服务中断 | 数据库主从、应用层无状态可水平扩展 |
| 安全漏洞 | 数据泄露 | 定期安全扫描、依赖升级 |

## 十二、交付物清单

- [ ] 项目源代码（Git 仓库）
- [ ] 数据库初始化脚本
- [ ] 接口文档（Knife4j 自动生成）
- [ ] 部署文档
- [ ] 用户操作手册
- [ ] 测试报告

---

**文档版本**: {{version}}  
**创建日期**: {{createdAt}}  
**状态**: 待审批
