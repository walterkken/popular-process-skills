#!/usr/bin/env python3
"""Audit adoption signals for GitHub skill repositories."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


DEFAULT_REPOS = [
    "popular-process-skills",
    "nobel-process-skills",
    "doc-driven-engineering-software-skills",
    "matlab-simulink-agent-skill",
    "engineering-operator-agents",
]


@dataclass
class RepoAudit:
    repo: str
    url: str | None
    stars: int | None
    forks: int | None
    watchers: int | None
    issues: int | None
    prs: int | None
    pushed_at: str | None
    views_count: int | None
    views_uniques: int | None
    clones_count: int | None
    clones_uniques: int | None
    referrers: list[dict[str, Any]]
    popular_paths: list[dict[str, Any]]
    errors: list[str]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", default="walterkken")
    parser.add_argument("--repos", nargs="*", default=DEFAULT_REPOS)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def run_json(command: list[str]) -> tuple[Any | None, str | None]:
    proc = subprocess.run(command, text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        return None, (proc.stderr or proc.stdout).strip()
    try:
        return json.loads(proc.stdout), None
    except json.JSONDecodeError as exc:
        return None, f"Could not parse JSON from {' '.join(command)}: {exc}"


def gh_repo_view(full_name: str) -> tuple[dict[str, Any], list[str]]:
    fields = "nameWithOwner,url,stargazerCount,forkCount,watchers,issues,pullRequests,pushedAt"
    data, err = run_json(["gh", "repo", "view", full_name, "--json", fields])
    if err:
        return {}, [err]
    return data, []


def gh_api(path: str) -> tuple[dict[str, Any] | list[dict[str, Any]] | None, str | None]:
    return run_json(["gh", "api", path])


def audit_repo(owner: str, repo: str) -> RepoAudit:
    full_name = repo if "/" in repo else f"{owner}/{repo}"
    metadata, errors = gh_repo_view(full_name)

    views, err = gh_api(f"repos/{full_name}/traffic/views")
    if err:
        errors.append(f"views: {err}")
        views = {}

    clones, err = gh_api(f"repos/{full_name}/traffic/clones")
    if err:
        errors.append(f"clones: {err}")
        clones = {}

    referrers, err = gh_api(f"repos/{full_name}/traffic/popular/referrers")
    if err:
        errors.append(f"referrers: {err}")
        referrers = []

    paths, err = gh_api(f"repos/{full_name}/traffic/popular/paths")
    if err:
        errors.append(f"paths: {err}")
        paths = []

    return RepoAudit(
        repo=full_name,
        url=metadata.get("url"),
        stars=metadata.get("stargazerCount"),
        forks=metadata.get("forkCount"),
        watchers=(metadata.get("watchers") or {}).get("totalCount"),
        issues=(metadata.get("issues") or {}).get("totalCount"),
        prs=(metadata.get("pullRequests") or {}).get("totalCount"),
        pushed_at=metadata.get("pushedAt"),
        views_count=(views or {}).get("count") if isinstance(views, dict) else None,
        views_uniques=(views or {}).get("uniques") if isinstance(views, dict) else None,
        clones_count=(clones or {}).get("count") if isinstance(clones, dict) else None,
        clones_uniques=(clones or {}).get("uniques") if isinstance(clones, dict) else None,
        referrers=referrers if isinstance(referrers, list) else [],
        popular_paths=paths if isinstance(paths, list) else [],
        errors=errors,
    )


def write_markdown(output: Path, audits: list[RepoAudit]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# GitHub Skill Adoption Audit",
        "",
        f"- Generated: {now}",
        f"- Repositories: {len(audits)}",
        "",
        "| Repo | Stars | Forks | Views | Unique views | Clones | Unique clones |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for audit in audits:
        url = audit.url or f"https://github.com/{audit.repo}"
        lines.append(
            f"| [{audit.repo}]({url}) | {fmt(audit.stars)} | {fmt(audit.forks)} | "
            f"{fmt(audit.views_count)} | {fmt(audit.views_uniques)} | "
            f"{fmt(audit.clones_count)} | {fmt(audit.clones_uniques)} |"
        )

    lines.extend(["", "## Details", ""])
    for audit in audits:
        lines.append(f"### {audit.repo}")
        lines.append("")
        lines.append(f"- Pushed at: `{audit.pushed_at or 'unknown'}`")
        if audit.referrers:
            lines.append("- Referrers:")
            for item in audit.referrers[:8]:
                lines.append(
                    f"  - {item.get('referrer', 'unknown')}: "
                    f"{item.get('count', 0)} views, {item.get('uniques', 0)} uniques"
                )
        if audit.popular_paths:
            lines.append("- Popular paths:")
            for item in audit.popular_paths[:8]:
                lines.append(
                    f"  - `{item.get('path', '')}`: "
                    f"{item.get('count', 0)} views, {item.get('uniques', 0)} uniques"
                )
        if audit.errors:
            lines.append("- Errors:")
            for error in audit.errors:
                lines.append(f"  - {error}")
        lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8")


def fmt(value: int | None) -> str:
    return "n/a" if value is None else str(value)


def main() -> int:
    args = parse_args()
    audits = [audit_repo(args.owner, repo) for repo in args.repos]
    write_markdown(args.output, audits)
    json_output = args.output.with_suffix(".json")
    json_output.write_text(
        json.dumps([asdict(audit) for audit in audits], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {args.output}")
    print(f"Wrote {json_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
