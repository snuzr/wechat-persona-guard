#!/usr/bin/env python3
"""安全清理微信视觉防漏核验产生的临时截图（media_*.png）。

用法：
  python scripts/cleanup_screenshots.py --path <dir> --dry-run
  python scripts/cleanup_screenshots.py --path <dir> --recursive
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def find_screenshots(root: Path, pattern: str, recursive: bool) -> list[Path]:
    iterator = root.rglob(pattern) if recursive else root.glob(pattern)
    return sorted(p for p in iterator if p.is_file())


def main() -> int:
    parser = argparse.ArgumentParser(description="清理临时截图文件（默认只匹配 media_*.png）")
    parser.add_argument("--path", required=True, help="待扫描目录")
    parser.add_argument("--pattern", default="media_*.png", help="文件名通配符，默认 media_*.png")
    parser.add_argument("--recursive", action="store_true", help="是否递归扫描子目录")
    parser.add_argument("--dry-run", action="store_true", help="仅列出待删除文件，不实际删除")
    args = parser.parse_args()

    target = Path(args.path)
    if not target.exists() or not target.is_dir():
        print(f"错误: 目录不存在或不是文件夹: {target}", file=sys.stderr)
        return 1

    files = find_screenshots(target, args.pattern, args.recursive)
    if not files:
        print(f"[OK] 未发现匹配的临时截图 ({args.pattern}): {target}")
        return 0

    total_bytes = 0
    for f in files:
        size = f.stat().st_size
        total_bytes += size
        if args.dry_run:
            print(f"[DRY-RUN] 将删除: {f} ({size} bytes)")
        else:
            f.unlink(missing_ok=True)
            print(f"[DELETED] {f} ({size} bytes)")

    action = "预计释放" if args.dry_run else "已释放"
    print(f"[OK] 共处理 {len(files)} 个文件，{action} {total_bytes / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
