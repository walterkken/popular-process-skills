#!/usr/bin/env python3
"""Scan conversation archives for reusable skill candidates.

The scanner is intentionally conservative: it emits pointers and short
summaries, not raw conversation transcripts.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


PUBLISH_PATTERNS = {
    "conversation-declutter": [
        "整理",
        "归档",
        "handoff",
        "conversation",
        "resume prompt",
    ],
    "github-skill-adoption-audit": [
        "GitHub",
        "star",
        "stars",
        "traffic",
        "clone",
        "skill",
    ],
    "google-native-document-workflow": [
        "Google Slides",
        "Google Docs",
        "Google Drive",
        "native Google",
    ],
    "daily-idea-inbox": [
        "daily idea",
        "idea inbox",
        "ideas.md",
        "每天",
        "想法",
    ],
    "one-person-company-ops": [
        "一人公司",
        "one-person",
        "money ops",
        "付费需求",
    ],
}

REVIEW_PATTERNS = {
    "research-paper-experiment-packager": [
        "small paper",
        "论文",
        "LaTeX",
        "Simulink",
        "实验",
    ],
    "qingdao-public-job-screener": [
        "青岛",
        "事业编",
        "公务员",
        "选调",
        "岗位",
    ],
    "institutional-flow-tracker": [
        "13F",
        "股票",
        "投资",
        "机构",
        "fund",
    ],
}

PRIVATE_PATTERNS = {
    "private-messaging-automation": [
        "微信",
        "WeChat",
        "聊天记录",
        "发消息",
    ],
    "osint-privacy-workflow": [
        "OSINT",
        "画像",
        "username",
        "stalking",
    ],
    "dating-consent-workflow": [
        "dating",
        "约会",
        "约炮",
        "性健康",
        "合意",
    ],
}

DEFAULT_RELATIVE_ROOTS = [
    "conversation-memory",
    "2026-05-18/new-chat-2/conversation-archive",
    "2026-05-18/new-chat-2/daily-ideas",
]


@dataclass
class Candidate:
    name: str
    decision: str
    score: int
    sources: list[str]
    evidence: list[str]
    risk: str
    next_action: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--root", action="append", type=Path, default=[])
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def iter_markdown_files(workspace: Path, roots: list[Path]) -> list[Path]:
    scan_roots = roots or [workspace / rel for rel in DEFAULT_RELATIVE_ROOTS]
    files: list[Path] = []
    for root in scan_roots:
        if not root.is_absolute():
            root = workspace / root
        if not root.exists():
            continue
        files.extend(sorted(root.rglob("*.md")))
        files.extend(sorted(root.rglob("*.txt")))
    return sorted(set(files))


def first_heading(text: str, fallback: str) -> str:
    for line in text.splitlines():
        match = re.match(r"^#\s+(.+)", line.strip())
        if match:
            return match.group(1).strip()
    return fallback


def collect_matches(
    files: list[Path],
    workspace: Path,
    patterns: dict[str, list[str]],
) -> dict[str, tuple[int, list[str], list[str]]]:
    hits: dict[str, tuple[int, list[str], list[str]]] = {}
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        title = first_heading(text, path.stem)
        lowered = text.lower()
        rel = str(path.relative_to(workspace)) if path.is_relative_to(workspace) else str(path)
        for name, keywords in patterns.items():
            matched = [kw for kw in keywords if kw.lower() in lowered]
            if not matched:
                continue
            score, sources, evidence = hits.get(name, (0, [], []))
            score += len(matched)
            if rel not in sources:
                sources.append(rel)
            snippet = f"{title}: " + ", ".join(matched[:5])
            if snippet not in evidence:
                evidence.append(snippet)
            hits[name] = (score, sources[:8], evidence[:8])
    return hits


def build_candidates(files: list[Path], workspace: Path) -> list[Candidate]:
    candidates: list[Candidate] = []

    for name, (score, sources, evidence) in collect_matches(files, workspace, PUBLISH_PATTERNS).items():
        candidates.append(
            Candidate(
                name=name,
                decision="publish_now",
                score=score,
                sources=sources,
                evidence=evidence,
                risk="low if examples are generic and raw conversation text is excluded",
                next_action="package or refresh the skill, validate it, then manually review before public upload",
            )
        )

    for name, (score, sources, evidence) in collect_matches(files, workspace, REVIEW_PATTERNS).items():
        candidates.append(
            Candidate(
                name=name,
                decision="review_first",
                score=score,
                sources=sources,
                evidence=evidence,
                risk="domain, privacy, or claim-quality review required before publishing",
                next_action="extract the generic workflow, remove personal/project-specific details, then validate",
            )
        )

    for name, (score, sources, evidence) in collect_matches(files, workspace, PRIVATE_PATTERNS).items():
        candidates.append(
            Candidate(
                name=name,
                decision="keep_private",
                score=score,
                sources=sources,
                evidence=evidence,
                risk="privacy, consent, safety, or sensitive personal-context risk",
                next_action="keep as a private workflow unless the user explicitly approves a sanitized public version",
            )
        )

    return sorted(candidates, key=lambda c: (c.decision != "publish_now", -c.score, c.name))


def write_markdown(output: Path, workspace: Path, candidates: list[Candidate]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Weekly Skill Candidate Scan",
        "",
        f"- Generated: {now}",
        f"- Workspace: `{workspace}`",
        f"- Candidates: {len(candidates)}",
        "",
        "| Candidate | Decision | Score | Risk | Next action |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for c in candidates:
        lines.append(f"| `{c.name}` | {c.decision} | {c.score} | {c.risk} | {c.next_action} |")

    lines.extend(["", "## Evidence Pointers", ""])
    for c in candidates:
        lines.append(f"### {c.name}")
        lines.append("")
        lines.append(f"- Decision: `{c.decision}`")
        lines.append("- Sources:")
        for source in c.sources:
            lines.append(f"  - `{source}`")
        lines.append("- Evidence:")
        for item in c.evidence:
            lines.append(f"  - {item}")
        lines.append("")

    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    workspace = args.workspace.expanduser().resolve()
    files = iter_markdown_files(workspace, args.root)
    candidates = build_candidates(files, workspace)
    write_markdown(args.output, workspace, candidates)

    json_output = args.output.with_suffix(".json")
    json_output.write_text(
        json.dumps([asdict(c) for c in candidates], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {args.output}")
    print(f"Wrote {json_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
