#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Remove duplicate rows from novelData.csv (by detailLink, then title+author)."""
import argparse
import csv
import os
import shutil
from datetime import datetime


def dedupe(rows, fieldnames):
    """Keep first occurrence for each detailLink, then first for each (title, author)."""
    seen_link = set()
    seen_ta = set()
    out = []
    dropped_link = 0
    dropped_ta = 0
    for r in rows:
        link = (r.get("detailLink") or "").strip()
        title = (r.get("title") or "").strip()
        author = (r.get("author") or "").strip()
        if link:
            if link in seen_link:
                dropped_link += 1
                continue
            seen_link.add(link)
        ta = (title, author)
        if ta in seen_ta:
            dropped_ta += 1
            continue
        seen_ta.add(ta)
        out.append(r)
    return out, dropped_link, dropped_ta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "csv_path",
        nargs="?",
        default=os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "novelData.csv",
        ),
        help="Path to novelData.csv (default: project root novelData.csv)",
    )
    args = ap.parse_args()
    path = os.path.abspath(args.csv_path)
    if not os.path.isfile(path):
        raise SystemExit(f"File not found: {path}")

    backup = path + ".bak." + datetime.now().strftime("%Y%m%d%H%M%S")
    shutil.copy2(path, backup)
    print(f"Backup: {backup}")

    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)

    n0 = len(rows)
    out, dl, dt = dedupe(rows, fieldnames)
    n1 = len(out)

    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)

    print(f"Rows: {n0} -> {n1} (removed {n0 - n1})")
    print(f"  dropped same detailLink: {dl}")
    print(f"  dropped same title+author: {dt}")


if __name__ == "__main__":
    main()
