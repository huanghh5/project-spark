# 命名规则（naming-rules.md）

> 所有字段的命名规则、校验正则、错误示例。

---

## 1. `nameEn`（项目英文短名）

| 项 | 规则 |
|---|---|
| **字符集** | `[a-z0-9]` |
| **长度** | 3-20 |
| **正则** | `^[a-z][a-z0-9]{2,19}$` |
| **首字符** | 必须是字母 |
| **禁用** | 大写、`-`、`_`、`.`、中文 |

✅ 合法：`spms` / `ipurchase` / `crm2026`
❌ 非法：`SmartPMS`（大写）/ `spm-s`（短划线）/ `sp`（过短）/ `2025spms`（首字母数字）

---

## 2. `groupId`（Maven groupId）

| 项 | 规则 |
|---|---|
| **格式** | `<tld>.<org>[.<project>]` |
| **字符集** | `[a-z0-9.]` |
| **段数** | 2-4 段，每段 2-20 字符 |
| **正则** | `^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*){1,3}$` |

✅ 合法：`com.example.boot` / `cn.mycompany.boot` / `org.example`
❌ 非法：`Com.Example.Boot`（大写）/ `com-example`（短划线）/ `com`（单段）

---

## 3. `artifactPrefix`（模块前缀）

同 `nameEn` 规则，通常直接等于 `nameEn`。

✅ 合法：`spms`
❌ 非法：`spms-boot`（含短划线——会与 `spms-server` 冲突）

---

## 4. `javaPackage`（Java 根包名）

| 项 | 规则 |
|---|---|
| **格式** | `<groupId>.<nameEn>` 或 自定义 |
| **字符集** | `[a-z0-9.]` |
| **段数** | 2-5 段 |
| **保留字黑名单** | `java` / `javax` / `sun` / `oracle` / `system` / `org.springframework` / `net` 开头 |
| **正则** | `^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*){1,4}$` |

✅ 合法：`com.example.spms` / `cn.mycompany.crm`
❌ 非法：`com.example.SPMS`（大写）/ `com.example.spms.boot.v2.service`（段数过多）/ `java.com.example`（保留字开头）

---

## 5. `version`（初始版本）

| 项 | 规则 |
|---|---|
| **格式 1** | 芋道风格 `YYYY.MM-jdk<X>-SNAPSHOT` |
| **格式 2** | 语义化 `MAJOR.MINOR.PATCH[-SUFFIX]` |
| **正则** | `^(\d{4}\.\d{2}-jdk\d+-SNAPSHOT\|\d+\.\d+\.\d+(-[A-Z]+)?)$` |

✅ 合法：`2026.03-jdk8-SNAPSHOT` / `1.0.0-SNAPSHOT` / `2.1.0`
❌ 非法：`v1.0` / `2026-3-jdk8` / `1.0-beta`

---

## 6. `location`（项目存放位置）

| 项 | 规则 |
|---|---|
| **格式** | 绝对路径，使用 `/` 分隔（跨平台安全） |
| **校验** | 目录不存在 或 为空；否则要求用户确认 |
| **禁用位置** | `C:\Windows`、`C:\Program Files`、系统目录 |

✅ 推荐：`<your-workspace>/project/<nameEn>`
❌ 避免：`C:/Users/Administrator/Desktop`（系统用户目录）

---

## 7. 联动校验

执行完单字段校验后，还要做联动校验：

| 联动项 | 规则 |
|---|---|
| `nameEn` 出现在 `javaPackage` 末段 | 不强制，但强烈推荐 |
| `artifactPrefix === nameEn` | 强制相等（除非用户明确 override） |
| `groupId` 是 `javaPackage` 前缀 | 强制（否则 Maven 构建警告） |
| `location` 末段 === `nameEn` | 强制相等（避免混淆） |

---

## 8. 校验流程

```
用户输入字段
  ↓
单字段正则校验 → 失败：提示正则 + 示例 → 重新输入
  ↓
保留字/黑名单校验 → 失败：提示替代方案 → 重新输入
  ↓
联动校验 → 失败：建议联动字段 → 用户确认或手动覆盖
  ↓
目录冲突检测 → 冲突：询问覆盖/换名/取消
  ↓
通过
```

**原则：校验失败不静默修正，全部要用户确认。**

---

## 9. 错误提示模板

```
❌ nameEn = "SpmsBoot" 校验失败
   - 原因：包含大写字母，违反规则 ^[a-z][a-z0-9]{2,19}$
   - 建议：改为 "spmsboot" 或 "spms"
   - 请重新输入：
```

Skill 在校验失败时**必须**同时给出：**原因 + 规则 + 建议修正值**，不能只说"非法"就让用户猜。
