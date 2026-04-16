#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成本项目源代码清单（相对路径 + 字节数 + SHA256），并打包为 zip。"""
import hashlib
import os
import sys
import zipfile
from datetime import datetime

# 清单根目录：Django 项目根（myApp、config、utils 等所在目录）
DJANGO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 可选：仓库顶层其它与本项目相关的文件（相对 workspace）
WORKSPACE_ROOT = os.path.dirname(os.path.dirname(DJANGO_ROOT))

EXCLUDE_DIR_NAMES = {
    ".git",
    ".venv",
    ".venv-django",
    "__pycache__",
    ".idea",
    ".vscode",
    "node_modules",
    "htmlcov",
    ".django_cache",  # 运行期缓存，非源代码
}
EXCLUDE_FILES = {"nohup.out"}
EXCLUDE_SUFFIXES = (".pyc", ".pyo")


def should_skip_file(abs_path: str, rel_from_django: str) -> bool:
    base = os.path.basename(abs_path)
    if base in EXCLUDE_FILES:
        return True
    if abs_path.lower().endswith(EXCLUDE_SUFFIXES):
        return True
    parts = rel_from_django.split(os.sep)
    for p in parts:
        if p in EXCLUDE_DIR_NAMES or p.startswith(".venv"):
            return True
    return False


def sha256_file(path: str) -> tuple[str, int]:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest(), os.path.getsize(path)


def collect_under(root: str, skip_root_check=None):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d
            for d in dirnames
            if d not in EXCLUDE_DIR_NAMES and not d.startswith(".venv")
        ]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            if skip_root_check and skip_root_check(full, rel):
                continue
            if should_skip_file(full, rel):
                continue
            if not os.path.isfile(full):
                continue
            out.append((full, rel))
    out.sort(key=lambda x: x[1].replace("\\", "/"))
    return out


def extra_workspace_files():
    """仓库根目录下与本项目交付相关的文件（非 Django 子树内）。"""
    names = (
        "README.md",
        "deploy-django-public.sh",
        "django-requirements-devbox.txt",
        "entrypoint.sh",
        "hello.py",
        "0001-chore-ignore-Devbox-venv-add-SQLite-settings-for-Dev.patch",
    )
    extra = []
    for n in names:
        p = os.path.join(WORKSPACE_ROOT, n)
        if os.path.isfile(p):
            extra.append((p, n))
    bin_dir = os.path.join(WORKSPACE_ROOT, "bin")
    if os.path.isdir(bin_dir):
        for dirpath, _, filenames in os.walk(bin_dir):
            for fn in filenames:
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, WORKSPACE_ROOT)
                extra.append((full, rel))
    extra.sort(key=lambda x: x[1])
    return extra


def main():
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    manifest_name = f"源代码清单_{stamp}.txt"
    zip_name = f"源代码清单_{stamp}.zip"
    out_dir = DJANGO_ROOT

    django_files = collect_under(DJANGO_ROOT)
    extra = extra_workspace_files()

    lines = [
        "本项目源代码清单（路径、大小、SHA256 与当前磁盘一致时可核对）",
        f"生成时间(ISO): {datetime.now().isoformat(timespec='seconds')}",
        f"Django 项目根: {DJANGO_ROOT}",
        f"工作区根: {WORKSPACE_ROOT}",
        "排除: .git、.venv/.venv-django、__pycache__、.django_cache、.pyc、IDE 目录、node_modules；以及 nohup.out",
        "",
        "【一】projects/django-helloworld 目录内文件",
        "格式: SHA256<TAB>字节数<TAB>相对路径（相对于 django-helloworld）",
        "",
    ]

    entries_for_zip = []  # (abs_path, arcname)

    for full, rel in django_files:
        digest, size = sha256_file(full)
        lines.append(f"{digest}\t{size}\t{rel.replace(os.sep, '/')}")
        entries_for_zip.append((full, "django-helloworld/" + rel.replace(os.sep, "/")))

    lines.append("")
    lines.append("【二】工作区根目录随附脚本/说明（若存在）")
    lines.append("格式: SHA256<TAB>字节数<TAB>相对路径（相对于工作区根）")
    lines.append("")

    for full, rel in extra:
        digest, size = sha256_file(full)
        lines.append(f"{digest}\t{size}\t{rel.replace(os.sep, '/')}")
        entries_for_zip.append((full, rel.replace(os.sep, "/")))

    manifest_path = os.path.join(out_dir, manifest_name)
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    zip_path = os.path.join(out_dir, zip_name)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(manifest_path, arcname=manifest_name)
        for full, arc in entries_for_zip:
            zf.write(full, arcname=arc)

    n_dj = len(django_files)
    n_ex = len(extra)
    print(f"OK: {manifest_path}")
    print(f"OK: {zip_path}")
    print(f"统计: django-helloworld 内 {n_dj} 个文件, 工作区附加 {n_ex} 个文件, 合计 {n_dj + n_ex} + 清单文本")
    return 0


if __name__ == "__main__":
    sys.exit(main())
