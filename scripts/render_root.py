#!/usr/bin/env python3
"""
render_root.py — 项目根目录渲染引擎
读取 project-init.json，将 templates/ 下的模板渲染到目标项目目录。

用法：
    python render_root.py <project-init.json 路径>

流程：
    1. 读取并校验 project-init.json（委托 validate.py）
    2. 拼装 AGENTS.md（3 层结构 = 全局继承 + 条款片段 + 项目专属）
    3. 渲染根目录 6 大文件（AGENTS.md / CLAUDE.md / README.md / .gitignore / .claude/settings.local.json）
    4. 创建 docs-scaffold/ SDD 6+1 阶段目录
    5. 输出完成摘要
"""

import json
import os
import re
import shutil
import sys
from pathlib import Path

# ========== 配置 ==========
SCRIPT_DIR = Path(__file__).parent.resolve()
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = SKILL_ROOT / "templates"
SNIPPETS_DIR = SKILL_ROOT / "references" / "agents-md-snippets"
DOCS_SCAFFOLD_DIR = TEMPLATES_DIR / "docs-scaffold"

# 占位符 → 片段文件映射
SNIPPET_MAP = {
    "{{SNIPPET_CORE_SDD}}": "core-sdd.md",
    "{{SNIPPET_PROGRESSIVE_DISCLOSURE}}": "progressive-disclosure.md",
    "{{SNIPPET_MEMORY_BOOTSTRAP}}": "memory-bootstrap.md",
    "{{SNIPPET_GITNEXUS_WORKFLOW}}": "gitnexus-workflow.md",
    "{{SNIPPET_LLM_WIKI}}": "llm-wiki.md",
    "{{SNIPPET_TESTING_GUARDRAIL}}": "testing-guardrail.md",
}

# 必注入片段（与条件无关，永远启用）
MANDATORY_SNIPPETS = {
    "core-sdd",
    "progressive-disclosure",
    "memory-bootstrap",
}

# 需要渲染的根目录模板文件（源 → 目标相对路径）
ROOT_TEMPLATES = {
    "AGENTS.md.tpl": "AGENTS.md",
    "CLAUDE.md.tpl": "CLAUDE.md",
    "README.md.tpl": "README.md",
    ".gitignore.tpl": ".gitignore",
    "claude-settings.json.tpl": ".claude/settings.local.json",
}


def load_config(config_path: str) -> dict:
    """加载并返回 project-init.json 配置"""
    path = Path(config_path)
    if not path.exists():
        print(f"[ERROR] 配置文件不存在: {config_path}")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_variables(config: dict) -> dict:
    """从 config 中提取模板变量，拍平为一级 dict"""
    identity = config.get("identity", {})
    backend = config.get("backend", {})
    frontend = config.get("frontend", {})
    ai_collab = config.get("aiCollab", {})
    docs = config.get("docs", {})

    variables = {
        # identity
        "nameZh": identity.get("nameZh", "未命名项目"),
        "nameEn": identity.get("nameEn", "unnamed-project"),
        "groupId": identity.get("groupId", "com.example"),
        "artifactPrefix": identity.get("artifactPrefix", "unnamed"),
        "javaPackage": identity.get("javaPackage", "com.example.unnamed"),
        "version": identity.get("version", "0.1.0-SNAPSHOT"),
        # backend
        "backend.action": backend.get("action", "skip"),
        "backend.source": backend.get("source", ""),
        "backend.branch": backend.get("branch", "master"),
        "backend.keepModules": json.dumps(backend.get("keepModules", []), ensure_ascii=False),
        # frontend
        "frontend.admin.action": frontend.get("admin", {}).get("action", "skip"),
        "frontend.admin.source": frontend.get("admin", {}).get("source", ""),
        "frontend.member.action": frontend.get("member", {}).get("action", "skip"),
        "frontend.member.source": frontend.get("member", {}).get("source", ""),
        # aiCollab
        "aiCollab.rulesSource": ai_collab.get("rulesSource", ""),
        "aiCollab.snippets": json.dumps(ai_collab.get("agents", []), ensure_ascii=False),
        "aiCollab.presetSkills": json.dumps(ai_collab.get("presetSkills", []), ensure_ascii=False),
        "aiCollab.presetMcp": json.dumps(ai_collab.get("presetMcp", []), ensure_ascii=False),
        # docs
        "docs.sddScaffold": str(docs.get("sddScaffold", True)),
        "docs.meetingRecord": str(docs.get("meetingRecord", True)),
        "docs.llmWiki": str(docs.get("llmWiki", True)),
        # location
        "location": config.get("location", "./"),
        # 时间戳
        "createdAt": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M"),
        "oneLiner": config.get("oneLiner", ""),
    }

    # ========== 派生变量（供模板占位符使用，解决 README/AGENTS/CLAUDE 占位符原样落盘的 bug）==========
    name_en = variables["nameEn"]
    name_zh = variables["nameZh"]
    backend_action = backend.get("action", "skip")
    admin_action = frontend.get("admin", {}).get("action", "skip")
    member_action = frontend.get("member", {}).get("action", "skip")

    def _status(action: str) -> str:
        return "✅ 已 clone" if action == "clone" else "⏭ 已跳过（占位目录已建）"

    preset_skills = ai_collab.get("presetSkills", []) or []
    preset_mcp = ai_collab.get("presetMcp", []) or []

    def _build_table(items: list, kind: str) -> str:
        if not items:
            return f"_（本项目未预设 {kind}，可后续按需添加）_"
        lines = ["| 名称 | 类型 |", "|---|---|"]
        for it in items:
            lines.append(f"| `{it}` | {kind} |")
        return "\n".join(lines)

    # 目录命名（与 SKILL.md 第五节产出物清单保持一致）
    variables["docsDir"] = f"{name_en}-docs"
    variables["serviceDir"] = f"{name_en}-service"
    variables["adminDir"] = f"{name_en}-ui-admin"
    variables["memberDir"] = f"{name_en}-ui-member"

    # 状态文案
    variables["backend_status"] = _status(backend_action)
    variables["admin_status"] = _status(admin_action)
    variables["member_status"] = _status(member_action)

    # description（兼容 README.md.tpl 的笔误；同义于 oneLiner）
    variables["description"] = variables["oneLiner"] or f"{name_zh} 项目初始化"

    # admin_stack：默认 Element Plus，未来可从 config 读
    variables["admin_stack"] = "Element Plus"

    # 预设表格
    variables["PRESET_SKILLS_TABLE"] = _build_table(preset_skills, "Skill")
    variables["PRESET_MCP_TABLE"] = _build_table(preset_mcp, "MCP")

    # README 目录树枝（始终展示——跳过 clone 时占位目录也存在）
    variables["serviceTree"] = f"├── {variables['serviceDir']}/              ← 后端（{variables['backend_status']}）"
    variables["adminTree"] = f"├── {variables['adminDir']}/             ← 管理端（{variables['admin_status']}）"
    variables["memberTree"] = f"└── {variables['memberDir']}/            ← 会员端（{variables['member_status']}）"

    return variables


def render_template(template_content: str, variables: dict) -> str:
    """将 {{key}} 占位符替换为 variables 中的值"""
    result = template_content
    for key, value in variables.items():
        placeholder = "{{" + key + "}}"
        result = result.replace(placeholder, str(value))
    return result


def resolve_enabled_snippets(config: dict) -> set:
    """根据 config 解析本次应启用的片段集合（filename 去掉 .md 的 key）

    规则：
    - MANDATORY_SNIPPETS 永远启用
    - gitnexus-workflow：presetMcp 含 "gitnexus" 时启用
    - llm-wiki：docs.llmWiki=true 时启用（默认 true）
    - testing-guardrail：presetSkills 含 "api-auto-test" 时启用
    """
    enabled = set(MANDATORY_SNIPPETS)
    ai_collab = config.get("aiCollab", {})
    docs = config.get("docs", {})
    preset_mcp = ai_collab.get("presetMcp", []) or []
    preset_skills = ai_collab.get("presetSkills", []) or []

    if "gitnexus" in preset_mcp:
        enabled.add("gitnexus-workflow")
    if docs.get("llmWiki", True):
        enabled.add("llm-wiki")
    if "api-auto-test" in preset_skills:
        enabled.add("testing-guardrail")
    return enabled


def inject_snippets(content: str, enabled_snippets: set) -> str:
    """将 AGENTS.md 中的 {{SNIPPET_*}} 占位符替换为实际条款内容"""
    for placeholder, filename in SNIPPET_MAP.items():
        if placeholder not in content:
            continue
        snippet_key = filename.replace(".md", "")
        if snippet_key not in enabled_snippets:
            content = content.replace(placeholder, f"<!-- {snippet_key} 已跳过 -->")
            continue
        snippet_path = SNIPPETS_DIR / filename
        if snippet_path.exists():
            snippet_content = snippet_path.read_text(encoding="utf-8")
            content = content.replace(placeholder, snippet_content)
        else:
            content = content.replace(placeholder, f"<!-- {filename} 未找到 -->")
    return content


def create_docs_scaffold(target_dir: Path, variables: dict, enable_llm_wiki: bool = True):
    """递归复制 docs-scaffold → docs/，对路径与 .tpl 文件做变量渲染。

    - 路径部件中的 {{key}} 会被渲染（例如 {{nameZh}}-立项书.md.tpl）
    - .tpl 文件：渲染内容后写入同路径（去掉 .tpl 扩展名）
    - .gitkeep：跳过（只是占位，不出现在用户侧）
    - 其它文件：原样复制
    - enable_llm_wiki=False 时：跳过 LLM-Wiki/ 子树
    """
    docs_dirname = variables.get("docsDir") or f"{variables.get('nameEn', 'unnamed')}-docs"
    target_docs = target_dir / docs_dirname
    if not DOCS_SCAFFOLD_DIR.exists():
        print(f"  [WARN] docs-scaffold 模板目录不存在，跳过")
        return

    target_docs.mkdir(parents=True, exist_ok=True)
    wiki_dirname = "LLM-Wiki"

    for src_path in DOCS_SCAFFOLD_DIR.rglob("*"):
        rel = src_path.relative_to(DOCS_SCAFFOLD_DIR)
        parts = rel.parts

        # 按开关跳过 LLM-Wiki 子树（用原始名判断，不受占位符影响）
        if (not enable_llm_wiki) and parts and parts[0] == wiki_dirname:
            continue

        # 对路径部件做占位符渲染（让 {{nameZh}}-立项书.md.tpl → 智能集采平台-立项书.md.tpl）
        rendered_parts = tuple(render_template(p, variables) for p in parts)
        dst_path = target_docs.joinpath(*rendered_parts) if rendered_parts else target_docs

        if src_path.is_dir():
            dst_path.mkdir(parents=True, exist_ok=True)
            continue

        # .gitkeep 仅用于占位，不落地到用户侧
        if src_path.name == ".gitkeep":
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            continue

        dst_path.parent.mkdir(parents=True, exist_ok=True)

        # .tpl 文件 → 渲染变量 + 去扩展名
        if src_path.suffix == ".tpl":
            content = src_path.read_text(encoding="utf-8")
            content = render_template(content, variables)
            final_dst = dst_path.with_suffix("")  # 去掉 .tpl
            final_dst.write_text(content, encoding="utf-8")
        else:
            shutil.copy2(src_path, dst_path)

    print(f"  [OK] {docs_dirname}/ SDD 六阶段目录已创建")
    if enable_llm_wiki:
        print(f"  [OK] {docs_dirname}/LLM-Wiki/ 知识库编译器已就位（仅对项目文档生效）")
    else:
        print(f"  [SKIP] docs.llmWiki=false，已跳过 LLM-Wiki/")


def create_code_placeholders(target_dir: Path, variables: dict, config: dict):
    """为后端/前端三个模块创建根目录占位（含 .gitkeep + README.md）。

    即使 action=skip，也在项目根目录建出 <nameEn>-service/ui-admin/ui-member/
    三个占位目录，内含：
    - .gitkeep：保证目录能被 Git 追踪
    - README.md：说明该目录用途、当前状态、后续 clone 命令

    这样设计的理由：
    1. 保证 README.md 里的目录树与磁盘实际结构一致（避免"跳过 clone 后目录不存在"的割裂感）
    2. 方便用户未来手动 clone 时直接 `git clone <repo> .` 进入该目录
    3. clone_and_rename.py 执行时，这三个目录已经存在，clone 会把实际内容填充进去
    """
    backend = config.get("backend", {})
    frontend = config.get("frontend", {})
    backend_action = backend.get("action", "skip")
    admin_cfg = frontend.get("admin", {})
    member_cfg = frontend.get("member", {})
    admin_action = admin_cfg.get("action", "skip")
    member_action = member_cfg.get("action", "skip")

    items = [
        (variables["serviceDir"], "后端（Spring Boot 多模块）", backend_action,
         backend.get("source", ""), "Spring Boot 2.7.x / Java 1.8 / MyBatis Plus / Redis"),
        (variables["adminDir"], "管理端（Vue 3）", admin_action,
         admin_cfg.get("source", ""), "Vue 3 / Element Plus / Vite"),
        (variables["memberDir"], "会员端", member_action,
         member_cfg.get("source", ""), "Vue 3 / uni-app / Vite"),
    ]

    print("------ 创建代码占位目录 ------")
    for dirname, title, action, source, stack in items:
        d = target_dir / dirname
        d.mkdir(exist_ok=True)
        gitkeep = d / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.touch()

        if action == "clone":
            status_note = "✅ 已标记为 clone（实际 clone 由 clone_and_rename.py 执行，本目录为落地目标）"
            if source:
                clone_block = f"```powershell\ncd {dirname}\ngit clone {source} .\n```"
            else:
                clone_block = "_（待补充仓库地址）_"
        else:
            status_note = "⏭ 本次初始化已跳过 clone，目录保留为占位"
            clone_block = (
                f"```powershell\ncd {dirname}\n# git clone <your-repo> .\n```\n\n"
                "如需改为自动化 clone，把 `project-init.json` 里对应 `action` 改回 `clone` 并补齐 `source`，然后重跑：\n\n"
                "```powershell\npython path/to/project-spark/scripts/render_root.py project-init.json\n"
                "python path/to/project-spark/scripts/clone_and_rename.py project-init.json\n```"
            )

        readme_path = d / "README.md"
        # 若已被 clone 填充（子目录/文件较多），不覆盖已有 README
        already_has_content = any(
            child.name not in (".gitkeep", "README.md") for child in d.iterdir()
        )
        if already_has_content and readme_path.exists():
            print(f"  [SKIP] {dirname}/README.md（已有实际内容，不覆盖）")
            continue

        readme_content = (
            f"# {dirname} · {title}\n\n"
            f"> 占位目录：{title}。当前状态：{status_note}\n\n"
            "## 技术栈\n\n"
            f"{stack}\n\n"
            "## 后续操作\n\n"
            f"{clone_block}\n\n"
            "---\n\n"
            "> 本目录由 `/project-spark` Skill v0.4 创建为占位。若已 clone，本 README 会在真实仓库进入后被其 README 覆盖（或保留作为追溯说明）。\n"
        )
        readme_path.write_text(readme_content, encoding="utf-8")
        print(f"  [OK] {dirname}/  ({status_note})")


def render_root(config_path: str):
    """主渲染流程"""
    print(f"====== /project-spark render_root ======")
    print(f"配置文件: {config_path}")

    # 1. 加载配置
    config = load_config(config_path)
    variables = build_variables(config)
    target_dir = Path(config.get("location", "./")).resolve()

    print(f"目标目录: {target_dir}")
    print(f"项目名称: {variables['nameZh']}（{variables['nameEn']}）")
    print()

    # 2. 创建目标目录
    target_dir.mkdir(parents=True, exist_ok=True)

    # 3. 渲染根目录模板
    print("------ 渲染根目录文件 ------")
    for tpl_name, target_rel in ROOT_TEMPLATES.items():
        tpl_path = TEMPLATES_DIR / tpl_name
        if not tpl_path.exists():
            print(f"  [SKIP] 模板 {tpl_name} 不存在")
            continue

        content = tpl_path.read_text(encoding="utf-8")
        content = render_template(content, variables)

        # AGENTS.md 特殊处理：注入条款片段
        if tpl_name == "AGENTS.md.tpl":
            enabled = resolve_enabled_snippets(config)
            content = inject_snippets(content, enabled)

        # 写入目标文件
        target_path = target_dir / target_rel
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(content, encoding="utf-8")
        print(f"  [OK] {target_rel}")

    # 4. 创建 docs scaffold
    print()
    print("------ 创建 docs/ SDD 六阶段目录 ------")
    if config.get("docs", {}).get("sddScaffold", True):
        enable_llm_wiki = config.get("docs", {}).get("llmWiki", True)
        create_docs_scaffold(target_dir, variables, enable_llm_wiki=enable_llm_wiki)
    else:
        print("  [SKIP] sddScaffold=false，跳过")

    # 4.5 创建代码占位目录（后端/前端三个模块，action=skip 也建占位）
    print()
    create_code_placeholders(target_dir, variables, config)

    # 5. 创建 project-init.json 副本到目标目录（方便追溯）
    config_backup = target_dir / ".project-init.json"
    with open(config_backup, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f"  [OK] .project-init.json（配置快照）")

    # 6. 完成摘要
    print()
    print("====== 渲染完成 ======")
    print(f"  项目目录:  {target_dir}")
    print(f"  生成文件:  {len(ROOT_TEMPLATES)} 个根文件 + {variables.get('docsDir', 'docs')}/ 目录 + 3 个代码占位目录")
    print()
    print("接下来的可选步骤:")
    print(f"  1. python clone_and_rename.py {config_path}   # 拉取芋道后端/前端骨架")
    print(f"  2. 打开 {target_dir / 'AGENTS.md'} 检查是否符合预期")
    print(f"  3. cd {target_dir} && git init")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python render_root.py <project-init.json 路径> [--force]")
        print("示例: python render_root.py ./project-init.json")
        sys.exit(1)

    args = sys.argv[1:]
    force = "--force" in args
    config_arg = next((a for a in args if not a.startswith("--")), None)
    if config_arg is None:
        print("[ERROR] 未提供配置文件路径")
        sys.exit(1)

    # 入口硬门禁：强制配置单命名为 project-init.json。
    # 这是 /project-spark Skill 第六节红线 8 的最后一道防线，
    # 防止智能体用 .xxx-init.json 等自制文件名绕过第 4 步的用户确认门。
    config_name = Path(config_arg).name
    if config_name != "project-init.json" and not force:
        print(f"[ERROR] 配置文件名必须为 'project-init.json'，当前为: '{config_name}'")
        print("        这违反 /project-spark SKILL.md 第六节红线 8（问答纪律）。")
        print("        智能体不应用自制文件名偷跑 render_root.py——请回到第 4 步")
        print("        让用户对标准命名的 project-init.json 显式确认后再执行。")
        print("        如确需使用非标准文件名（例如本地调试），请追加 --force 参数。")
        sys.exit(2)
    if force and config_name != "project-init.json":
        print(f"[WARN] --force 启用，跳过文件名硬门禁（当前：{config_name}）")

    render_root(config_arg)
