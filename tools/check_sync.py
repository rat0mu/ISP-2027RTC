#!/usr/bin/env python3
"""Check that related documents are updated together.

Reads the table under "## 連動修改規則" in docs/README.md. For each rule whose
left-hand path was changed, every right-hand path must also be changed, or be
mentioned (by path) in the pull request description as not needing a change.

Changed files come from `git diff --name-only <base>...HEAD` (default base:
origin/main) plus uncommitted changes. In GitHub Actions on a pull_request event, the base and the PR
description are read from the event payload. Locally, pass --body-file to
supply the text of your PR description.

Exit code 0 when every rule is satisfied, 1 otherwise, 2 on usage errors.
No third-party packages are needed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_DOC = "docs/README.md"
RULES_HEADING = "## 連動修改規則"


def parse_rules() -> list[tuple[list[str], list[str], str]]:
    text = (ROOT / RULES_DOC).read_text(encoding="utf-8")
    if RULES_HEADING not in text:
        sys.exit(f"[ERROR] {RULES_DOC} 找不到「{RULES_HEADING}」")
    body = text.split(RULES_HEADING, 1)[1].split("\n## ", 1)[0]
    rules = []
    for line in body.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        triggers = re.findall(r"`([^`]+)`", cells[0])
        related = re.findall(r"`([^`]+)`", cells[1])
        if triggers and related:
            rules.append((triggers, related, cells[2] if len(cells) > 2 else ""))
    if not rules:
        sys.exit(f"[ERROR] {RULES_DOC} 的連動修改規則表沒有解析到任何規則")
    return rules


def matches(pattern: str, path: str) -> bool:
    return path.startswith(pattern) if pattern.endswith("/") else path == pattern


def changed_files(base: str) -> list[str]:
    try:
        out = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", "") or exc
        sys.exit(f"[ERROR] 無法取得與 {base} 的差異：{detail}")
    files = [l.strip() for l in out.splitlines() if l.strip()]
    # 本機尚未提交的修改也算進來（CI 中為空）。
    local = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=ROOT,
                           capture_output=True, text=True).stdout
    for name in local.splitlines():
        if name.strip() and name.strip() not in files:
            files.append(name.strip())
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", help="比較基準（預設 origin/main；在 PR 的 CI 中自動使用 PR 的 base）")
    parser.add_argument("--body-file", help="PR 說明文字檔，用來讀取「不需修改」的說明")
    parser.add_argument("--files", nargs="*", help="直接指定變更檔案清單（測試用，略過 git diff）")
    args = parser.parse_args()

    body, base = "", args.base
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if event_path and os.environ.get("GITHUB_EVENT_NAME", "").startswith("pull_request"):
        event = json.loads(Path(event_path).read_text(encoding="utf-8"))
        pr = event.get("pull_request", {})
        body = pr.get("body") or ""
        base = base or pr.get("base", {}).get("sha")
    if args.body_file:
        body += "\n" + Path(args.body_file).read_text(encoding="utf-8")
    base = base or "origin/main"

    rules = parse_rules()
    files = args.files if args.files is not None else changed_files(base)
    missing = []
    for triggers, related, reason in rules:
        hit = [f for f in files if any(matches(t, f) for t in triggers)]
        if not hit:
            continue
        for rel in related:
            if any(matches(rel, f) for f in files):
                continue
            if any(matches(t, rel) for t in triggers):
                continue
            if rel in body:
                print(f"[OK] {rel}：PR 說明已註明不需修改")
                continue
            missing.append((hit[0], rel, reason))

    print(f"變更檔案 {len(files)} 個，規則 {len(rules)} 條（來源：{RULES_DOC}）。")
    if not missing:
        print("[OK] 連動檢查通過。")
        return 0
    for src, rel, reason in missing:
        print(f"[MISSING] 改了 {src}，但沒有改 {rel}。原因：{reason}")
    print("\n請一併修改上列檔案；確定不需要時，在 PR 說明的「連動檢查」寫出該檔案路徑與理由。")
    return 1


if __name__ == "__main__":
    sys.exit(main())
