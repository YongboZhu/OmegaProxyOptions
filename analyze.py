#!/usr/bin/env python3
"""分析 ZeroOmega / SwitchyOmega 选项备份文件，输出关键配置。

用法：
    python analyze.py [备份文件路径]

若未指定路径，则自动查找当前目录及 20261221 子目录下的 .bak 文件。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# 备份文件中以 "+" 开头的键为情景模式，"-" 开头的为全局设置。
PROFILE_PREFIX = "+"
SETTING_PREFIX = "-"


def ensure_utf8_stdout() -> None:
    """尽量保证 Windows 终端下中文输出不乱码。"""
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except (AttributeError, ValueError):
        pass


def find_bak_file(explicit: str | None) -> Path:
    """定位待分析的备份文件。"""
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"找不到备份文件：{path}")
        return path

    candidates: list[Path] = []
    for directory in (Path.cwd(), Path(__file__).resolve().parent):
        candidates.extend(sorted(directory.glob("*.bak")))
        candidates.extend(sorted(directory.glob("20261221/*.bak")))
    if not candidates:
        raise FileNotFoundError("未找到 .bak 文件，请通过命令行参数指定路径。")
    return candidates[0]


def load_backup(path: Path) -> dict[str, Any]:
    """以 UTF-8 读取并解析 JSON 备份。"""
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("备份文件顶层不是 JSON 对象。")
    return data


def section(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def describe_proxy(proxy: Any) -> str:
    if not isinstance(proxy, dict):
        return "无"
    return f"{proxy.get('scheme', '?')}://{proxy.get('host', '?')}:{proxy.get('port', '?')}"


def analyze_settings(data: dict[str, Any]) -> None:
    """输出以 '-' 开头的全局设置，以及 schemaVersion。"""
    section("全局设置")
    setting_names = {
        "startupProfileName": "启动情景模式",
        "downloadInterval": "规则自动更新间隔(分钟)",
        "monitorWebRequests": "监控网络请求",
        "enableQuickSwitch": "启用快速切换",
        "refreshOnProfileChange": "切换情景模式时刷新",
        "revertProxyChanges": "恢复代理改动",
        "confirmDeletion": "删除前确认",
        "addConditionsToBottom": "新条件添加到末尾",
        "showConditionTypes": "显示条件类型",
        "showExternalProfile": "显示外部情景模式",
        "showInspectMenu": "显示检查菜单",
        "showResultProfileOnActionBadgeText": "图标显示结果模式",
    }
    print(f"schemaVersion: {data.get('schemaVersion')}")
    for key, label in setting_names.items():
        full_key = f"-{key}"
        if full_key in data:
            print(f"{label}: {data[full_key]}")

    quick = data.get("-quickSwitchProfiles")
    if isinstance(quick, list) and quick:
        print(f"快速切换模式: {', '.join(str(x) for x in quick)}")


def analyze_profiles(data: dict[str, Any]) -> None:
    """输出各情景模式的关键配置。"""
    section("情景模式")
    for key, value in data.items():
        if not key.startswith(PROFILE_PREFIX) or not isinstance(value, dict):
            continue
        # 跳过规则列表的内部键（如 +__ruleListOf_Auto）
        if key.startswith("+__"):
            continue
        name = value.get("name", key.lstrip(PROFILE_PREFIX))
        profile_type = value.get("profileType", "?")
        print(f"\n[{name}]  类型: {profile_type}  颜色: {value.get('color', '-')}")
        if profile_type == "FixedProfile":
            print(f"  代理: {describe_proxy(value.get('fallbackProxy'))}")
            print(f"  代理 DNS: {value.get('proxyDNS')}")
            bypass = value.get("bypassList") or []
            print(f"  绕过地址({len(bypass)}): " + ", ".join(b.get("pattern", "?") for b in bypass))
        elif profile_type == "SwitchProfile":
            print(f"  默认模式: {value.get('defaultProfileName')}")
            rules = value.get("rules") or []
            print(f"  条件规则({len(rules)}):")
            for rule in rules:
                cond = rule.get("condition", {})
                pattern = cond.get("pattern", "?")
                kind = cond.get("conditionType", "?")
                target = rule.get("profileName", "?")
                print(f"    - {pattern}  [{kind}]  -> {target}")


def analyze_rule_list(data: dict[str, Any]) -> None:
    """输出规则列表的元信息与规模。"""
    section("规则列表(Auto)")
    rl = data.get("+__ruleListOf_Auto")
    if not isinstance(rl, dict):
        print("未找到规则列表配置。")
        return
    fields = [
        ("format", "格式"),
        ("sourceUrl", "规则源地址"),
        ("lastUpdate", "最后更新"),
        ("matchProfileName", "命中后使用的模式"),
        ("defaultProfileName", "默认模式"),
        ("sha256", "SHA-256"),
    ]
    for key, label in fields:
        print(f"{label}: {rl.get(key, '-')}")
    rule_text = rl.get("ruleList") or ""
    rule_count = sum(1 for line in rule_text.splitlines() if line.strip() and not line.startswith("!"))
    print(f"规则条数: {rule_count}  (ruleList {len(rule_text)} 字符)")
    print(f"PAC 脚本长度: {len(rl.get('pacScript') or '')} 字符")


def main() -> int:
    ensure_utf8_stdout()
    parser = argparse.ArgumentParser(description="分析 ZeroOmega 选项备份文件")
    parser.add_argument("file", nargs="?", help="备份文件路径（.bak）")
    args = parser.parse_args()

    try:
        path = find_bak_file(args.file)
        data = load_backup(path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1

    print(f"备份文件: {path}")
    analyze_settings(data)
    analyze_profiles(data)
    analyze_rule_list(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
