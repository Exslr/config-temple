#!/usr/bin/env python3
"""
扫描 surge、singbox 两个文件夹(每个底下是 mobile/desktop/tv
这套按平台分类的子目录),生成前端目录树组件需要的 manifest.json。

用于 Config 仓库(config_temple.exslr.io),和 Ruleset 仓库用的
generate_manifest.py 是同一套核心逻辑,只是顶层要扫描的文件夹名不同:
Ruleset 仓库扫的是 surge/singbox/mihomo(规则文件),
Config 仓库扫的是 surge/singbox(配置文件,每个客户端底下再按平台分)。

数据结构:
{
  "surge":   { "name": "surge",   "type": "folder", "children": [...] },
  "singbox": { "name": "singbox", "type": "folder", "children": [...] }
}

sing-box 教程页只读取 data.singbox,Surge 教程页只读取 data.surge,
两边互不影响。递归扫描逻辑本身不关心具体嵌套几层,
mobile/ios、desktop/mac、tv/tvos 这些子层级会被自动扫描进去。
"""

import json
import os

PUBLIC_DIR = "public"
TARGET_FOLDERS = ["surge", "singbox"]

IGNORE_FILES = {".DS_Store", ".gitkeep"}


def build_tree(abs_path: str, rel_path: str) -> dict:
    name = os.path.basename(rel_path)
    children = []

    entries = sorted(os.listdir(abs_path))
    dirs = [e for e in entries if os.path.isdir(os.path.join(abs_path, e))]
    files = [e for e in entries if os.path.isfile(os.path.join(abs_path, e))]

    for d in dirs:
        child_abs = os.path.join(abs_path, d)
        child_rel = f"{rel_path}/{d}"
        children.append(build_tree(child_abs, child_rel))

    for f in files:
        if f in IGNORE_FILES:
            continue
        file_rel = f"{rel_path}/{f}"
        children.append({
            "name": f,
            "type": "file",
            "path": file_rel,
        })

    return {
        "name": name,
        "type": "folder",
        "children": children,
    }


def main():
    manifest = {}

    for folder in TARGET_FOLDERS:
        abs_folder = os.path.join(PUBLIC_DIR, folder)
        if not os.path.isdir(abs_folder):
            print(f"[警告] 找不到目录: {abs_folder},该分类将写入空 children")
            manifest[folder] = {"name": folder, "type": "folder", "children": []}
            continue
        manifest[folder] = build_tree(abs_folder, folder)

    output_path = os.path.join(PUBLIC_DIR, "manifest.json")
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)

    print(f"已生成 {output_path}")


if __name__ == "__main__":
    main()
