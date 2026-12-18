#!/usr/bin/env python3
"""SkillCompass: map agent skills and spot trigger overlap.

Original TechAura tool, stdlib only. When many skills are installed, the
agent picks by description. Two skills describing the same trigger in the
same words cause wrong picks. SkillCompass inventories every SKILL.md,
extracts name and description keywords, and reports duplicate names,
missing triggers, and pairs whose descriptions overlap too much.
"""
import argparse
import json
import re
import sys
from itertools import combinations
from pathlib import Path

STOP = set("the a an and or to of for when use using used user asks ask with in on into from this that it is are be".split())
TRIGGER_WORDS = ("use when", "use for", "when the user", "when asked", "trigger")


def parse_frontmatter(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    fields = {}
    for line in text[3:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            key, value = line.split(":", 1)
            fields[key.strip().lower()] = value.strip().strip("\"'")
    return fields


def keywords(text):
    words = re.findall(r"[a-z][a-z0-9-]{2,}", text.lower())
    return {w for w in words if w not in STOP}


def scan(path):
    root = Path(path)
    files = [root] if root.is_file() else sorted(root.rglob("SKILL.md"))
    skills = []
    findings = []
    for p in files:
        text = p.read_text(encoding="utf-8", errors="ignore")
        fm = parse_frontmatter(text)
        name = fm.get("name") or p.parent.name
        desc = fm.get("description", "")
        skills.append({"name": name, "path": str(p), "description": desc,
                       "keywords": sorted(keywords(desc))})
        if not fm.get("name"):
            findings.append({"code": "missing-name", "detail": f"{p} has no name in frontmatter"})
        if len(desc) < 40:
            findings.append({"code": "weak-description", "detail": f"{name}: description missing or under 40 characters"})
        elif not any(w in desc.lower() for w in TRIGGER_WORDS):
            findings.append({"code": "no-trigger", "detail": f"{name}: description does not say when to use it"})
    names = [s["name"] for s in skills]
    for name in sorted({n for n in names if names.count(n) > 1}):
        findings.append({"code": "duplicate-name", "detail": f"Skill name used more than once: {name}"})
    overlaps = []
    for a, b in combinations(skills, 2):
        ka, kb = set(a["keywords"]), set(b["keywords"])
        if not ka or not kb:
            continue
        shared = ka & kb
        ratio = len(shared) / min(len(ka), len(kb))
        if ratio >= 0.5 and len(shared) >= 3:
            overlaps.append({"a": a["name"], "b": b["name"],
                             "overlap": round(ratio, 2), "shared": sorted(shared)})
            findings.append({"code": "trigger-overlap",
                             "detail": f"{a['name']} and {b['name']} share {len(shared)} trigger keywords: {', '.join(sorted(shared))}"})
    return {"skills": skills, "overlaps": overlaps, "findings": findings}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Map agent skills and spot trigger overlap")
    ap.add_argument("path", help="Folder containing skill folders, or one SKILL.md")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--lang", choices=["en", "ur-roman"], default="en")
    ap.add_argument("--fail-on-overlap", action="store_true", help="Exit 1 if any overlap or duplicate is found")
    args = ap.parse_args(argv)
    result = scan(args.path)
    if args.json:
        print(json.dumps(result, indent=2))
    elif args.lang == "ur-roman":
        print(f"SkillCompass: {len(result['skills'])} skills mili, {len(result['findings'])} findings.")
        for s in result["skills"]:
            print(f"- {s['name']}: {s['description'][:90]}")
        for f in result["findings"]:
            print(f"[{f['code']}] {f['detail']}")
    else:
        print(f"SkillCompass: {len(result['skills'])} skills, {len(result['findings'])} findings")
        for s in result["skills"]:
            print(f"- {s['name']}: {s['description'][:90]}")
        for f in result["findings"]:
            print(f"[{f['code']}] {f['detail']}")
        if not result["findings"]:
            print("No overlap or trigger problems found.")
    if args.fail_on_overlap and any(f["code"] in ("trigger-overlap", "duplicate-name") for f in result["findings"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
