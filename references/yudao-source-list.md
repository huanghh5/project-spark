# 芋道源清单（yudao-source-list.md）

> 可选的后端 / 前端 / 移动端 git 源清单。Skill 在第 6/7 步拉取骨架时按用户选择调用。

---

## 一、后端

### 芋道 ruoyi-vue-pro（JDK8 单体版，推荐）

| 字段 | 值 |
|---|---|
| 仓库 | `https://gitee.com/zhijiantianya/ruoyi-vue-pro.git` |
| 主分支 | `master` |
| JDK | 1.8 |
| Spring Boot | 2.7.x |
| 架构 | 多模块 Maven 单体 |
| 包名前缀 | `cn.iocoder.yudao` |
| 模块前缀 | `yudao-` |
| **适用** | 企业内部中后台，招投标/订单/会员等典型业务 |

**改名映射：**
```
cn.iocoder.yudao     → <javaPackage>
cn.iocoder.boot      → <groupId>
yudao-               → <nameEn>-
yudao (配置 key)     → 保留（避免改崩配置）
```

---

### 芋道 yudao-cloud（JDK17 微服务版）

| 字段 | 值 |
|---|---|
| 仓库 | `https://gitee.com/zhijiantianya/yudao-cloud.git` |
| 主分支 | `master` |
| JDK | 17 |
| Spring Cloud | 2022.x |
| 架构 | Spring Cloud + Nacos + Seata |
| **适用** | 大型项目、需分布式部署 |

---

### 自定义源（用户手动提供）

允许用户在 `project-init.json` 直接填 `backend.source`，Skill 只负责 clone，不保证改名成功。

---

## 二、前端 · 管理端（admin）

### 芋道 yudao-ui-admin-vue3（推荐）

| 字段 | 值 |
|---|---|
| 仓库 | `https://gitee.com/zhijiantianya/yudao-ui-admin-vue3.git` |
| 分支 | `master` |
| 技术栈 | Vue 3 + Element Plus + TypeScript + Vite |
| 包名 | `yudao-ui-admin-vue3` |

**改名项：**
- `package.json` 的 `name` → `<nameEn>-ui-admin`
- `.env.*` 中的 API baseURL → 项目新端口

---

### TDesign 风格前端（Vue3 + TDesign）

| 字段 | 值 |
|---|---|
| 技术栈 | Vue 3 + TDesign + Vite |
| **适用** | 希望用国产 UI 组件库的项目 |

模板拷贝方式：自行准备 TDesign 模板后 `cp -r <your-template> <location>/<nameEn>-ui-admin` → 改 `package.json.name`。

---

## 三、前端 · 会员端（member，选装）

### 芋道 yudao-mall-uniapp

| 字段 | 值 |
|---|---|
| 仓库 | `https://gitee.com/zhijiantianya/yudao-mall-uniapp.git` |
| 技术栈 | uni-app + Vue 3 |
| **适用** | 需要 H5 + 小程序 + App 多端 |

---

## 四、Clone 命令模板

```powershell
# PowerShell（注意分号不是 &&）
cd "<location>/<nameEn>"; git clone --depth=1 -b <branch> <source> <tempDir>

# 克隆成功后删除 .git
Remove-Item -Recurse -Force "<tempDir>/.git"

# 改名脚本
python <SKILL_DIR>/scripts/clone_and_rename.py --config project-init.json --target <tempDir>

# 重命名到最终位置
Rename-Item "<tempDir>" "<nameEn>-service"
```

---

## 五、失败兜底

| 场景 | 处理 |
|---|---|
| 网络失败 | 不回滚，保留临时目录，在 README 打印手动命令 |
| 改名失败 | 回滚到 clone 后状态，在 `project-init.json` 标记 `backend.rename=false` |
| 目标目录已存在 | 询问覆盖 / 换名 / 跳过 |
| git 未安装 | 报错并提示安装指引，`backend.action` 改为 `skip` |

---

## 六、源清单维护

新增源时，更新以下 3 处：
1. 本文件加一节
2. `references/field-dict.md` 的 `backend.source` 默认值描述
3. `scripts/clone_and_rename.py` 的 `RENAME_RULES` 映射表
