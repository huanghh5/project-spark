#!/usr/bin/env python3
"""
validate.py — project-init.json 配置校验引擎
校验字段合法性、命名规则、必填项、联动关系。

用法：
    python validate.py <project-init.json 路径>

返回值：
    0 = 全部通过
    1 = 存在错误（终止流程）
    2 = 存在警告（可继续但需注意）
"""

import json
import re
import sys
from pathlib import Path

# ========== 校验规则 ==========

# 命名正则（对应 references/naming-rules.md）
RULES = {
    "nameEn": {
        "regex": r"^[a-z][a-z0-9\-]{1,30}$",
        "desc": "英文名：小写字母开头，仅含小写字母/数字/连字符，2~31字符",
    },
    "groupId": {
        "regex": r"^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*){1,5}$",
        "desc": "Maven groupId：如 com.example.project",
    },
    "artifactPrefix": {
        "regex": r"^[a-z][a-z0-9\-]{0,20}$",
        "desc": "模块前缀：小写字母/数字/连字符",
    },
    "javaPackage": {
        "regex": r"^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*){1,7}$",
        "desc": "Java 包名：如 com.example.myproject",
    },
    "version": {
        "regex": r"^\d+\.\d+\.\d+(-[A-Za-z0-9\.\-]+)?$",
        "desc": "语义化版本号：如 0.1.0-SNAPSHOT",
    },
}

# 合法的 action 值
VALID_ACTIONS = {"clone", "skip"}

# 必填字段
REQUIRED_IDENTITY_FIELDS = ["nameZh", "nameEn", "groupId", "javaPackage"]


def validate_field(field_name: str, value: str) -> tuple:
    """校验单个字段，返回 (is_valid, message)"""
    if field_name not in RULES:
        return True, ""
    rule = RULES[field_name]
    if not re.match(rule["regex"], value):
        return False, f"[ERROR] {field_name}='{value}' 不符合规则: {rule['desc']}"
    return True, ""


def validate_config(config: dict) -> tuple:
    """
    校验完整配置，返回 (errors: list, warnings: list)
    """
    errors = []
    warnings = []

    # === 1. 检查顶层结构 ===
    if "identity" not in config:
        errors.append("[ERROR] 缺少 identity 配置块")
        return errors, warnings

    identity = config["identity"]

    # === 2. 必填字段 ===
    for field in REQUIRED_IDENTITY_FIELDS:
        if not identity.get(field):
            errors.append(f"[ERROR] identity.{field} 为空或缺失（必填）")

    # === 3. 命名规则 ===
    for field, value in identity.items():
        if isinstance(value, str) and field in RULES:
            is_valid, msg = validate_field(field, value)
            if not is_valid:
                errors.append(msg)

    # === 4. 联动关系检查 ===
    name_en = identity.get("nameEn", "")
    artifact_prefix = identity.get("artifactPrefix", "")
    java_package = identity.get("javaPackage", "")
    group_id = identity.get("groupId", "")

    # artifactPrefix 应与 nameEn 一致或为 nameEn 的缩写
    if artifact_prefix and name_en:
        if not name_en.startswith(artifact_prefix.replace("-", "")):
            warnings.append(
                f"[WARN] artifactPrefix='{artifact_prefix}' 与 nameEn='{name_en}' 不一致，"
                f"建议保持一致性"
            )

    # javaPackage 应以 groupId 开头
    if java_package and group_id:
        if not java_package.startswith(group_id):
            warnings.append(
                f"[WARN] javaPackage='{java_package}' 不以 groupId='{group_id}' 开头，"
                f"建议格式为 {group_id}.{name_en.replace('-', '')}"
            )

    # === 5. backend/frontend action 校验 ===
    backend = config.get("backend", {})
    if backend.get("action") and backend["action"] not in VALID_ACTIONS:
        errors.append(f"[ERROR] backend.action='{backend['action']}' 无效，合法值: {VALID_ACTIONS}")

    if backend.get("action") == "clone" and not backend.get("source"):
        errors.append("[ERROR] backend.action=clone 但 source 为空")

    frontend = config.get("frontend", {})
    for kind in ("admin", "member"):
        fe = frontend.get(kind, {})
        if fe.get("action") and fe["action"] not in VALID_ACTIONS:
            errors.append(f"[ERROR] frontend.{kind}.action='{fe['action']}' 无效")
        if fe.get("action") == "clone" and not fe.get("source"):
            errors.append(f"[ERROR] frontend.{kind}.action=clone 但 source 为空")

    # === 6. location 校验 ===
    location = config.get("location", "")
    if location:
        loc_path = Path(location)
        if loc_path.exists() and any(loc_path.iterdir()):
            warnings.append(f"[WARN] location='{location}' 目录已存在且非空")

    return errors, warnings


def main(config_path: str):
    print(f"====== /project-spark validate ======")
    print(f"配置文件: {config_path}")
    print()

    # 加载配置
    path = Path(config_path)
    if not path.exists():
        print(f"[ERROR] 配置文件不存在: {config_path}")
        sys.exit(1)

    try:
        with open(path, "r", encoding="utf-8") as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"[ERROR] JSON 解析失败: {e}")
        sys.exit(1)

    # 执行校验
    errors, warnings = validate_config(config)

    # 输出结果
    if errors:
        print("❌ 校验失败:")
        for e in errors:
            print(f"  {e}")
    if warnings:
        print("⚠️  警告:")
        for w in warnings:
            print(f"  {w}")
    if not errors and not warnings:
        print("✅ 校验全部通过")

    print()
    print(f"  错误: {len(errors)} 条")
    print(f"  警告: {len(warnings)} 条")

    # 退出码
    if errors:
        sys.exit(1)
    elif warnings:
        sys.exit(2)
    else:
        sys.exit(0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python validate.py <project-init.json 路径>")
        print("示例: python validate.py ./project-init.json")
        sys.exit(1)
    main(sys.argv[1])
