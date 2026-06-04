#!/usr/bin/env python3
"""
clone_and_rename.py — 芋道骨架拉取 + 批量改名引擎
从 project-init.json 读取后端 / 前端配置，执行 git clone 并批量替换包名 / 模块名。

用法：
    python clone_and_rename.py <project-init.json 路径>

流程：
    1. 解析 backend / frontend 配置
    2. 按 action=clone 的模块执行 git clone --depth 1
    3. 执行批量改名（目录名 + 文件内容 + 包路径）
    4. 清理 .git 目录（可选保留）
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def load_config(config_path: str) -> dict:
    path = Path(config_path)
    if not path.exists():
        print(f"[ERROR] 配置文件不存在: {config_path}")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_git_clone(source: str, branch: str, target_dir: Path) -> bool:
    """执行 git clone --depth 1"""
    cmd = ["git", "clone", "--depth", "1", "--branch", branch, source, str(target_dir)]
    print(f"  $ {' '.join(cmd)}")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result.returncode != 0:
            print(f"  [ERROR] git clone 失败: {result.stderr}")
            return False
        print(f"  [OK] clone 完成 → {target_dir}")
        return True
    except subprocess.TimeoutExpired:
        print(f"  [ERROR] git clone 超时(5分钟)")
        return False
    except FileNotFoundError:
        print(f"  [ERROR] 未找到 git 命令，请确认 git 已安装并在 PATH 中")
        return False


def rename_in_file(file_path: Path, replacements: dict):
    """替换单个文件内容中的关键字"""
    try:
        content = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, PermissionError):
        return  # 跳过二进制文件或无权限文件

    original = content
    for old, new in replacements.items():
        content = content.replace(old, new)

    if content != original:
        file_path.write_text(content, encoding="utf-8")


def rename_directories(root_dir: Path, replacements: dict):
    """从深到浅重命名目录（避免路径失效）"""
    # 收集所有目录，按路径深度倒序
    all_dirs = sorted(root_dir.rglob("*"), key=lambda p: len(p.parts), reverse=True)
    for d in all_dirs:
        if not d.is_dir():
            continue
        new_name = d.name
        for old, new in replacements.items():
            new_name = new_name.replace(old, new)
        if new_name != d.name:
            new_path = d.parent / new_name
            d.rename(new_path)


def batch_rename(target_dir: Path, rename_config: dict):
    """对整个目录进行批量改名"""
    if not rename_config:
        return

    # 构建替换表
    replacements = {}
    for old, new in rename_config.items():
        replacements[old] = new
        # Java 包路径风格转换（点号 → 斜杠）
        if "." in old:
            replacements[old.replace(".", "/")] = new.replace(".", "/")
            replacements[old.replace(".", "\\")] = new.replace(".", "\\")

    print(f"  改名规则: {len(replacements)} 条")
    for old, new in replacements.items():
        print(f"    {old} → {new}")

    # 1. 先替换文件内容
    print(f"  替换文件内容中...")
    file_count = 0
    for f in target_dir.rglob("*"):
        if f.is_file() and f.suffix in (
            ".java", ".xml", ".yml", ".yaml", ".properties",
            ".json", ".md", ".txt", ".vue", ".js", ".ts",
            ".html", ".css", ".scss", ".gradle", ".kts",
        ):
            rename_in_file(f, replacements)
            file_count += 1
    print(f"  [OK] 扫描了 {file_count} 个文件")

    # 2. 再重命名目录
    print(f"  重命名目录中...")
    rename_directories(target_dir, replacements)
    print(f"  [OK] 目录改名完成")


def remove_git_dir(target_dir: Path):
    """删除 .git 目录，脱离上游仓库"""
    git_dir = target_dir / ".git"
    if git_dir.exists():
        shutil.rmtree(git_dir)
        print(f"  [OK] 已删除 .git（脱离上游仓库）")


def process_backend(config: dict, project_dir: Path):
    """处理后端骨架"""
    backend = config.get("backend", {})
    if backend.get("action") != "clone":
        print("[SKIP] 后端: action != clone")
        return

    identity = config.get("identity", {})
    name_en = identity.get("nameEn", "project")
    target_dir = project_dir / f"{name_en}-service"

    print(f"\n------ 后端骨架 ------")
    print(f"  来源: {backend['source']}")
    print(f"  分支: {backend.get('branch', 'master')}")
    print(f"  目标: {target_dir}")

    if target_dir.exists():
        print(f"  [WARN] 目标目录已存在，跳过 clone")
    else:
        success = run_git_clone(backend["source"], backend.get("branch", "master"), target_dir)
        if not success:
            return

    # 批量改名
    rename_map = backend.get("rename", {})
    if not rename_map:
        # 默认改名规则
        java_package = identity.get("javaPackage", "")
        artifact_prefix = identity.get("artifactPrefix", "")
        if java_package:
            rename_map["cn.iocoder.yudao"] = java_package
        if artifact_prefix:
            rename_map["yudao"] = artifact_prefix

    if rename_map:
        print(f"\n  ------ 批量改名 ------")
        batch_rename(target_dir, rename_map)

    remove_git_dir(target_dir)


def process_frontend(config: dict, project_dir: Path, kind: str):
    """处理前端骨架 (admin / member)"""
    frontend = config.get("frontend", {}).get(kind, {})
    if frontend.get("action") != "clone":
        print(f"[SKIP] 前端 {kind}: action != clone")
        return

    identity = config.get("identity", {})
    name_en = identity.get("nameEn", "project")
    suffix = "ui-admin" if kind == "admin" else "ui-member"
    target_dir = project_dir / f"{name_en}-{suffix}"

    print(f"\n------ 前端 {kind} ------")
    print(f"  来源: {frontend['source']}")
    print(f"  分支: {frontend.get('branch', 'master')}")
    print(f"  目标: {target_dir}")

    if target_dir.exists():
        print(f"  [WARN] 目标目录已存在，跳过 clone")
    else:
        success = run_git_clone(frontend["source"], frontend.get("branch", "master"), target_dir)
        if not success:
            return

    remove_git_dir(target_dir)


def main(config_path: str):
    print(f"====== /project-spark clone_and_rename ======")
    print(f"配置文件: {config_path}")

    config = load_config(config_path)
    project_dir = Path(config.get("location", "./")).resolve()

    print(f"项目目录: {project_dir}")

    # 后端
    process_backend(config, project_dir)

    # 前端 admin
    process_frontend(config, project_dir, "admin")

    # 前端 member
    process_frontend(config, project_dir, "member")

    print(f"\n====== clone_and_rename 完成 ======")
    print(f"  项目目录: {project_dir}")
    print(f"  接下来: cd {project_dir} && 检查目录结构")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python clone_and_rename.py <project-init.json 路径>")
        print("示例: python clone_and_rename.py ./project-init.json")
        sys.exit(1)
    main(sys.argv[1])
