#!/usr/bin/env python3
"""将最新日期目录下的 .bak / .sorl 文件同步到 latest/ 目录。

逻辑：
1. 识别 YYYYMMDD 格式的日期目录，取日期最大的一个作为来源
2. 将来源目录下的 .bak 复制为 latest/ZeroOmegaOptions.bak
3. 将来源目录下的 .sorl 复制为 latest/OmegaRules.sorl
4. 覆盖已有文件，保证 latest/ 始终保存最新配置

注意：只复制到 latest 并改名，不修改原始日期目录中的文件。
"""

from __future__ import annotations

import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

DATE_DIR_RE = re.compile(r"^\d{8}$")
LATEST_DIR_NAME = "latest"
TARGETS = {
    ".bak": "ZeroOmegaOptions.bak",
    ".sorl": "OmegaRules.sorl",
}


def ensure_utf8_stdout() -> None:
    """尽量保证 Windows 终端下中文输出不乱码。"""
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except (AttributeError, ValueError):
        pass


def find_date_dirs(root: Path) -> list[Path]:
    """找出根目录下所有合法的 YYYYMMDD 日期目录。"""
    dirs: list[Path] = []
    for child in root.iterdir():
        if not child.is_dir() or not DATE_DIR_RE.fullmatch(child.name):
            continue
        try:
            datetime.strptime(child.name, "%Y%m%d")
        except ValueError:
            continue
        dirs.append(child)
    return dirs


def latest_source_dir(root: Path) -> Path:
    """返回日期最新的目录（目录名即日期，字符串比较等价于日期比较）。"""
    dirs = find_date_dirs(root)
    if not dirs:
        raise RuntimeError("未找到 YYYYMMDD 格式的日期目录。")
    return max(dirs, key=lambda p: p.name)


def pick_file(source_dir: Path, suffix: str) -> Path:
    """在来源目录中挑选指定后缀的文件；多个时取修改时间最新的。"""
    candidates = sorted(
        (p for p in source_dir.iterdir() if p.is_file() and p.suffix.lower() == suffix),
        key=lambda p: p.stat().st_mtime,
    )
    if not candidates:
        raise RuntimeError(f"{source_dir.name} 下未找到 {suffix} 文件。")
    return candidates[-1]


def main() -> int:
    ensure_utf8_stdout()
    root = Path(__file__).resolve().parent
    try:
        source_dir = latest_source_dir(root)
        latest_dir = root / LATEST_DIR_NAME
        latest_dir.mkdir(parents=True, exist_ok=True)

        print(f"来源目录: {source_dir.name}")
        for suffix, target_name in TARGETS.items():
            src = pick_file(source_dir, suffix)
            dst = latest_dir / target_name
            shutil.copy2(src, dst)
            print(f"  已同步: {src.name} -> {LATEST_DIR_NAME}/{target_name}")
        print("完成，latest/ 已更新为最新配置。")
    except (OSError, RuntimeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
