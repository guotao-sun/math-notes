#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成 README.md 目录（TOC）

功能：
1. 递归扫描仓库中的 Markdown 文件，按目录层级组织（支持阶段目录 / 专题子目录）
2. 目录按名称排序（00-, 01-, 02-, ...），文件按文件名排序
3. 生成 Markdown 链接格式的目录，层级用不同标题级别表示
4. 只替换 README.md 中 <!-- TOC START --> 和 <!-- TOC END --> 之间的内容
5. 不修改 README.md 其他内容

用法：
    python3 scripts/generate_toc.py
"""

import os
import re
import sys

# 仓库根目录（脚本所在目录的上一级）
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# README.md 路径
README_PATH = os.path.join(REPO_ROOT, "README.md")

# TOC 标记
TOC_START = "<!-- TOC START -->"
TOC_END = "<!-- TOC END -->"

# 忽略的目录（任意层级）
IGNORE_DIRS = {".git", "scripts", "images", ".github", "node_modules"}

# 忽略的文件
IGNORE_FILES = {"README.md"}

# 目录标题级别：一级分类用 ###，二级用 ####，三级及更深用 #####
HEADING_LEVELS = {0: "###", 1: "####", 2: "#####"}


def list_markdown_files(dir_path):
    """Return sorted markdown filenames directly inside dir_path."""
    names = []
    for filename in os.listdir(dir_path):
        full = os.path.join(dir_path, filename)
        if not os.path.isfile(full):
            continue
        if not filename.endswith(".md"):
            continue
        if filename in IGNORE_FILES:
            continue
        names.append(filename)
    return sorted(names)


def list_subdirs(dir_path):
    """Return sorted subdirectory names, skipping ignored directories."""
    names = []
    for name in os.listdir(dir_path):
        full = os.path.join(dir_path, name)
        if not os.path.isdir(full):
            continue
        if name in IGNORE_DIRS or name.startswith("."):
            continue
        names.append(name)
    return sorted(names)


def get_title_from_file(rel_path):
    """Read the first Markdown heading; fall back to the filename."""
    full_path = os.path.join(REPO_ROOT, rel_path)
    try:
        with open(full_path, "r", encoding="utf-8") as f:
            for line in f:
                match = re.match(r"^#+\s*(.+?)\s*$", line.strip())
                if match:
                    return match.group(1)
    except Exception as exc:
        print("Warning: failed to read %s: %s" % (rel_path, exc), file=sys.stderr)

    filename = os.path.basename(rel_path)
    return filename[:-3] if filename.endswith(".md") else filename


def walk_directory(dir_path, rel_path, depth, lines):
    """Append TOC entries for this directory and its subdirectories."""
    level = HEADING_LEVELS.get(depth, "#####")
    lines.append("%s %s" % (level, os.path.basename(dir_path)))
    lines.append("")

    for filename in list_markdown_files(dir_path):
        file_rel = os.path.join(rel_path, filename).replace(os.sep, "/")
        title = get_title_from_file(file_rel)
        lines.append("- [%s](./%s)" % (title, file_rel))
    lines.append("")

    for subdir in list_subdirs(dir_path):
        walk_directory(
            os.path.join(dir_path, subdir),
            os.path.join(rel_path, subdir),
            depth + 1,
            lines,
        )


def generate_toc():
    """Generate the full TOC body."""
    lines = []
    for category in list_subdirs(REPO_ROOT):
        walk_directory(
            os.path.join(REPO_ROOT, category),
            category,
            0,
            lines,
        )

    while lines and lines[-1] == "":
        lines.pop()

    # 折叠连续空行，避免目录标题之间出现多余空行
    compact = []
    for line in lines:
        if line == "" and compact and compact[-1] == "":
            continue
        compact.append(line)

    return "\n".join(compact)


def update_readme_toc(readme_path, toc_content):
    """Replace only the block between TOC_START and TOC_END."""
    try:
        with open(readme_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as exc:
        print("Error: failed to read README.md: %s" % exc, file=sys.stderr)
        return False

    if TOC_START not in content or TOC_END not in content:
        print("Error: TOC markers not found in README.md", file=sys.stderr)
        return False

    new_block = "%s\n%s\n%s" % (TOC_START, toc_content, TOC_END)
    pattern = re.escape(TOC_START) + r".*?" + re.escape(TOC_END)
    new_content = re.sub(pattern, new_block, content, flags=re.DOTALL)

    if new_content == content:
        print("TOC unchanged.")
        return False

    try:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(new_content)
    except Exception as exc:
        print("Error: failed to write README.md: %s" % exc, file=sys.stderr)
        return False

    print("README.md TOC updated.")
    return True


def main():
    print("Repository root: %s" % REPO_ROOT)
    toc_content = generate_toc()
    update_readme_toc(README_PATH, toc_content)


if __name__ == "__main__":
    main()
