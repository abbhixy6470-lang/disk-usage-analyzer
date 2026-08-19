#!/usr/bin/env python3
"""Disk Usage Analyzer - report which files and file types take the most space."""

import argparse
import os
import sys
from collections import defaultdict


CODE_EXTENSIONS = {".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".html",
                   ".css", ".json", ".xml", ".txt", ".md", ".csv", ".yml", ".yaml"}
ARCHIVE_EXTENSIONS = {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso"}


def human_size(num: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if num < 1024 or unit == "TB":
            return f"{num:.1f} {unit}" if unit != "B" else f"{int(num)} B"
        num /= 1024
    return f"{num:.1f} B"


def group_for(ext: str) -> str:
    if ext in CODE_EXTENSIONS:
        return "code"
    if ext in ARCHIVE_EXTENSIONS:
        return "archives"
    if ext in {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".heic"}:
        return "images"
    if ext in {".mp4", ".mkv", ".avi", ".mov", ".wmv"}:
        return "videos"
    if ext in {".mp3", ".wav", ".ogg", ".flac", ".m4a"}:
        return "audio"
    if ext in {".dist-info", ".info"}:
        return "other"
    if not ext:
        return "no-extension"
    return "other"


def scan(root: str, limit: int) -> None:
    total = 0
    files = []
    by_ext: dict[str, tuple[int, int]] = defaultdict(lambda: (0, 0))  # ext -> (count, bytes)
    errors = 0

    for dirpath, dirnames, filenames in os.walk(root):
        for name in filenames:
            path = os.path.join(dirpath, name)
            try:
                size = os.path.getsize(path)
            except OSError:
                errors += 1
                continue
            total += size
            files.append((size, path))
            ext = os.path.splitext(name)[1].lower()
            count, bytes_so_far = by_ext[ext]
            by_ext[ext] = (count + 1, bytes_so_far + size)

    print(f"\nScanned: {root}")
    print(f"Total size: {human_size(total)} in {len(files)} file(s)"
          + (f" ({errors} unreadable)" if errors else "") + "\n")

    print("Largest files:")
    for size, path in sorted(files, reverse=True)[:limit]:
        rel = os.path.relpath(path, root)
        print(f"  {human_size(size):>10}  {rel}")

    print("\nBy file type:")
    group_sizes: dict[str, int] = defaultdict(int)
    group_counts: dict[str, int] = defaultdict(int)
    for ext, (count, size) in by_ext.items():
        g = group_for(ext)
        group_sizes[g] += size
        group_counts[g] += count
    for group in sorted(group_sizes, key=group_sizes.get, reverse=True):
        print(f"  {group:<12} {human_size(group_sizes[group]):>10}  {group_counts[group]:>6} file(s)")

    print("\nTop extensions:")
    for ext, (count, size) in sorted(by_ext.items(), key=lambda x: x[1][1], reverse=True)[:12]:
        print(f"  {ext or '(none)':<12} {human_size(size):>10}  {count:>6} file(s)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze disk usage of a folder.")
    parser.add_argument("dir", nargs="?", default=".",
                        help="folder to scan (default: current directory)")
    parser.add_argument("--limit", type=int, default=10, help="how many largest files to show (default: 10)")
    args = parser.parse_args()

    root = os.path.abspath(args.dir)
    if not os.path.isdir(root):
        parser.error(f"directory not found: {args.dir}")

    print("Scanning... this may take a moment on large folders.")
    scan(root, args.limit)


if __name__ == "__main__":
    main()