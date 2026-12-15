#!/usr/bin/env python3
"""Build the project dashboard from repository documents and git history.

Reads docs/decisions.md, docs/architecture.md (component tables and open
items), docs/interfaces.md, CONTRIBUTING.md (team table), subsystem README
status lines and recent
git history, then writes a static site (index.html and data.json).
No third-party packages and no network access are needed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "dashboard" / "index.html"
PLACEHOLDER = "/*__DASHBOARD_DATA__*/null"

SUBSYSTEMS = [
    ("docs", "docs/README.md", "文件"),
    ("mechanical", "mechanical/README.md", "機構"),
    ("hardware", "hardware/README.md", "硬體"),
    ("firmware", "firmware/README.md", "韌體"),
    ("ground_station", "ground_station/README.md", "地面站"),
    ("tests", "tests/README.md", "測試"),
]


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def tables(text: str) -> list[list[list[str]]]:
    """Return markdown tables as lists of rows (header first, separator removed)."""
    result, current = [], []
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            row = cells(line)
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in row if c):
                current.append(row)
        elif current:
            result.append(current)
            current = []
    if current:
        result.append(current)
    return result


def sections(text: str, level: str = "## ") -> dict[str, str]:
    out, name, buf = {}, None, []
    for line in text.splitlines():
        if line.startswith(level):
            if name is not None:
                out[name] = "\n".join(buf)
            name, buf = line[len(level):].strip(), []
        elif name is not None:
            buf.append(line)
    if name is not None:
        out[name] = "\n".join(buf)
    return out


def plain(text: str) -> str:
    """Strip markdown links and code marks for display."""
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    return text.replace("`", "").strip()


def parse_decisions() -> list[dict]:
    items = []
    for title, body in sections(read("docs/decisions.md")).items():
        m = re.match(r"(DEC-\d{3})\s+(.*)", title)
        if not m:
            continue
        status_line = next((l for l in body.splitlines() if l.startswith("- 狀態：")), "")
        status = status_line.removeprefix("- 狀態：").strip()
        if "被取代" in status:
            state = "superseded"
        elif "採用" in status and "團隊確認" in status and "待" not in status:
            state = "confirmed"
        elif "採用" in status:
            state = "pending"
        else:
            state = "proposed"
        items.append({"id": m.group(1), "title": plain(m.group(2)),
                      "status": plain(status), "state": state})
    return items


COMPONENT_STATES = {"採用": "adopted", "提案中": "proposed", "候選": "candidate", "已取代": "superseded"}


def parse_components() -> list[dict]:
    items = []
    for title, body in sections(read("docs/architecture.md"), "### ").items():
        group = ("main" if title.startswith("主系統") else
                 "backup" if title.startswith("備援") else
                 "shared" if title.startswith("主備共用") else
                 "superseded" if "已取代" in title else None)
        if group is None:
            continue
        for table in tables(body):
            header = table[0]
            if "狀態" not in header or "項目" not in header:
                continue
            idx = {name: i for i, name in enumerate(header)}
            for row in table[1:]:
                status = row[idx["狀態"]] if idx["狀態"] < len(row) else ""
                items.append({
                    "group": group,
                    "item": plain(row[idx["項目"]]),
                    "choice": plain(row[idx["選擇"]]) if "選擇" in idx else "",
                    "interface": plain(row[idx["介面"]]) if "介面" in idx else "",
                    "status": status,
                    "state": COMPONENT_STATES.get(status, "other"),
                    "basis": plain(row[idx["依據"]]) if "依據" in idx else "",
                })
    return items


def parse_interfaces() -> list[dict]:
    items = []
    for line in read("docs/interfaces.md").splitlines():
        if not line.lstrip().startswith("|"):
            continue
        row = cells(line)
        if len(row) < 5 or not re.fullmatch(r"[A-Z]+-\d{3}", row[0]):
            continue
        summary = plain(row[2]).split("：", 1)[0] if "：" in row[2][:16] else plain(row[2])[:40]
        status = plain(row[3])
        items.append({"id": row[0], "parties": plain(row[1]), "summary": summary,
                      "status": status, "owner": plain(row[4]),
                      "state": "draft" if "草案" in status else "current"})
    return items


def parse_open_items() -> list[str]:
    body = sections(read("docs/architecture.md")).get("待確認", "")
    return [plain(l[2:]) for l in body.splitlines() if l.startswith("- ")]


def parse_team() -> list[dict]:
    for table in tables(read("CONTRIBUTING.md")):
        header = table[0]
        if header[:2] == ["代號", "角色"]:
            return [dict(zip(["code", "role", "duty", "member"], map(plain, row))) for row in table[1:]]
    return []


def parse_subsystems() -> list[dict]:
    out = []
    for key, rel, label in SUBSYSTEMS:
        line = next((l for l in read(rel).splitlines() if l.startswith("狀態：")), "")
        status = plain(line.removeprefix("狀態："))
        if key == "docs":
            status, state = "架構、決策、選型、介面草案與協作規範已建立", "done"
        short = re.split(r"[（，；。]", status)[0]
        if key != "docs":
            state = "todo" if re.search(r"尚未|尚無", short) else "doing"
        out.append({"key": key, "label": label, "path": rel, "status": short or status, "state": state})
    return out


def recent_activity(limit: int) -> list[dict]:
    fmt = "%h%x1f%cs%x1f%s%x1f%b%x1e"
    try:
        raw = subprocess.run(["git", "log", "--first-parent", f"-{limit}", f"--format={fmt}"],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    items = []
    for rec in raw.split("\x1e"):
        parts = rec.strip("\n").split("\x1f")
        if len(parts) < 4:
            continue
        sha, date, subject, body = parts
        m = re.match(r"Merge pull request #(\d+)", subject)
        if m:
            title = next((l.strip() for l in body.splitlines() if l.strip()), subject)
            items.append({"sha": sha, "date": date, "pr": int(m.group(1)), "title": title})
        else:
            items.append({"sha": sha, "date": date, "pr": None, "title": subject})
    return items


def phases(decisions, components, interfaces, subsystems, open_items) -> list[dict]:
    sub = {s["key"]: s for s in subsystems}
    active = [c for c in components if c["state"] != "superseded"]
    confirmed = sum(d["state"] == "confirmed" for d in decisions)
    candidates = sum(c["state"] == "candidate" for c in active)

    def by_sub(key):
        return sub[key]["state"], sub[key]["status"]

    rules_open = [o for o in open_items if re.search(r"規則|模擬", o)]
    arch_state = "done" if decisions and confirmed == len(decisions) and candidates == 0 else "doing"
    drafts = sum(i["state"] == "draft" for i in interfaces)
    if_state = "todo" if not interfaces else ("doing" if drafts else "done")
    fw_state, fw_note = by_sub("firmware")
    return [
        {"name": "需求與規則", "state": "doing" if rules_open else "done",
         "note": f"{len(rules_open)} 項待確認" if rules_open else "已確認"},
        {"name": "架構與選型", "state": arch_state,
         "note": f"決策 {confirmed}／{len(decisions)} 已確認，候選 {candidates} 項"},
        {"name": "介面定義", "state": if_state, "note": f"{len(interfaces)} 筆，草案 {drafts}"},
        {"name": "機構", "state": by_sub("mechanical")[0], "note": by_sub("mechanical")[1]},
        {"name": "原型驗證", "state": fw_state, "note": "依韌體目錄狀態" if fw_state == "todo" else fw_note},
        {"name": "硬體設計", "state": by_sub("hardware")[0], "note": by_sub("hardware")[1]},
        {"name": "韌體", "state": fw_state, "note": fw_note},
        {"name": "地面站", "state": by_sub("ground_station")[0], "note": by_sub("ground_station")[1]},
        {"name": "驗證", "state": by_sub("tests")[0], "note": by_sub("tests")[1]},
    ]


def build_data(activity_limit: int) -> dict:
    decisions = parse_decisions()
    components = parse_components()
    interfaces = parse_interfaces()
    open_items = parse_open_items()
    subsystems = parse_subsystems()
    repo = os.environ.get("GITHUB_REPOSITORY", "rat0mu/ISP-2027RTC")
    return {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "repo": repo,
        "source_commit": subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                                        capture_output=True, text=True).stdout.strip(),
        "decisions": decisions,
        "components": components,
        "interfaces": interfaces,
        "open_items": open_items,
        "team": parse_team(),
        "subsystems": subsystems,
        "phases": phases(decisions, components, interfaces, subsystems, open_items),
        "activity": recent_activity(activity_limit),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "tools" / "output" / "dashboard",
                        help="output directory (default: tools/output/dashboard)")
    parser.add_argument("--activity", type=int, default=8, help="number of recent commits to show")
    args = parser.parse_args()

    data = build_data(args.activity)
    missing = [k for k in ("decisions", "components", "interfaces") if not data[k]]
    if missing:
        print(f"[FAIL] no data parsed from: {', '.join(missing)}", file=sys.stderr)
        return 1

    template = TEMPLATE.read_text(encoding="utf-8")
    if PLACEHOLDER not in template:
        print(f"[FAIL] placeholder {PLACEHOLDER} not found in {TEMPLATE}", file=sys.stderr)
        return 1
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "index.html").write_text(template.replace(PLACEHOLDER, payload), encoding="utf-8")
    (args.out / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] {len(data['decisions'])} decisions, {len(data['components'])} components, "
          f"{len(data['interfaces'])} interfaces, {len(data['activity'])} commits -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
