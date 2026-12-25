#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把上游仓库快照同步进本项目。

规则：
  * 上游有的文件，按上游内容覆盖 / 新增（「只同步，不修改」）；
  * 上游已经删掉的文件，这边也删掉；
  * ryxiang 自维护的文件永远不动：cfg/ryxiang_*.ini、ryxiang/ 目录、
    以及本同步工作流自己（.github/workflows/sync-upstream-ryxiang.yml）；
  * 子模块（gitlink，比如 overwrite/OpenClash_Overwrite）不处理，由上游的
    子模块同步工作流负责。

用法：
  python3 ryxiang/sync_upstream.py /path/to/upstream-snapshot
"""

from __future__ import annotations

import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# 同步时永远不覆盖、不删除的路径
PROTECTED_FILES = {
    "cfg/ryxiang_Clash.ini",
    "cfg/ryxiang_Clash_Fallback.ini",
    ".github/workflows/sync-upstream-ryxiang.yml",
}
PROTECTED_DIRS = {
    "ryxiang",
}


def is_protected(rel: str) -> bool:
    if rel in PROTECTED_FILES:
        return True
    top = rel.split("/", 1)[0]
    if top in PROTECTED_DIRS:
        return True
    return any(rel == d or rel.startswith(d + "/") for d in PROTECTED_DIRS)


def git(*args: str) -> bytes:
    res = subprocess.run(
        ["git", "-C", str(ROOT), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if res.returncode != 0:
        raise SystemExit("git %s 失败：%s" % (" ".join(args), res.stderr.decode("utf-8", "replace")))
    return res.stdout


def load_gitlinks() -> list:
    links = []
    for rec in git("ls-files", "--stage", "-z").decode("utf-8").split("\0"):
        if rec.startswith("160000 "):
            links.append(rec.split("\t", 1)[1])
    return links


def load_tracked() -> list:
    return [p for p in git("ls-files", "-z").decode("utf-8").split("\0") if p]


def walk_files(root: pathlib.Path) -> list:
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in filenames:
            full = pathlib.Path(dirpath) / fn
            files.append(full.relative_to(root).as_posix())
    return sorted(files)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    upstream = pathlib.Path(sys.argv[1]).resolve()
    if not upstream.is_dir():
        raise SystemExit("上游快照目录不存在：%s" % upstream)

    upstream_files = walk_files(upstream)
    upstream_set = set(upstream_files)
    gitlinks = set(load_gitlinks())
    link_prefixes = [g + "/" for g in gitlinks]

    def is_gitlink_path(rel: str) -> bool:
        return rel in gitlinks or any(rel.startswith(p) for p in link_prefixes)

    tracked = set(load_tracked())

    added, updated, deleted = [], [], []

    for rel in upstream_files:
        if is_protected(rel) or is_gitlink_path(rel):
            continue
        src = upstream / rel
        dst = ROOT / rel
        data = src.read_bytes()
        existed = dst.exists()
        if existed:
            if dst.read_bytes() == data:
                continue
            updated.append(rel)
        else:
            added.append(rel)
            dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)

    for rel in sorted(tracked):
        if rel in upstream_set or is_protected(rel) or is_gitlink_path(rel):
            continue
        p = ROOT / rel
        if p.exists():
            p.unlink()
        deleted.append(rel)
        print("  删除 %s（上游已移除）" % rel)

    for rel in added:
        print("  新增 %s" % rel)
    for rel in updated:
        print("  覆盖 %s" % rel)

    print(
        "同步完成：上游 %d 个文件；新增 %d、覆盖 %d、删除 %d"
        % (len(upstream_files), len(added), len(updated), len(deleted))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
