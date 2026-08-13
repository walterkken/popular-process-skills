#!/usr/bin/env python3
"""Generate a local Codex reliability preflight report."""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path


SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    ".next",
    ".turbo",
}

TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".rst",
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".json",
    ".toml",
    ".yaml",
    ".yml",
    ".rs",
    ".go",
    ".java",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
    ".sh",
}


def run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=8,
            check=False,
        )
        return proc.returncode, proc.stdout.strip()
    except FileNotFoundError:
        return 127, f"{cmd[0]} not found"
    except subprocess.TimeoutExpired:
        return 124, "command timed out"


def find_git_root(workspace: Path) -> Path | None:
    code, out = run(["git", "rev-parse", "--show-toplevel"], workspace)
    if code == 0 and out:
        return Path(out).resolve()
    return None


def instruction_candidates(workspace: Path, git_root: Path | None) -> list[Path]:
    candidates: list[Path] = []
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()
    for name in ("AGENTS.override.md", "AGENTS.md"):
        candidates.append(codex_home / name)

    start = git_root or workspace
    try:
        rel = workspace.resolve().relative_to(start.resolve())
        parts = rel.parts
    except ValueError:
        parts = ()

    current = start.resolve()
    for name in ("AGENTS.override.md", "AGENTS.md"):
        candidates.append(current / name)
    for part in parts:
        current = current / part
        for name in ("AGENTS.override.md", "AGENTS.md"):
            candidates.append(current / name)

    seen: set[Path] = set()
    result: list[Path] = []
    for path in candidates:
        resolved = path.expanduser()
        if resolved not in seen:
            seen.add(resolved)
            result.append(resolved)
    return result


def file_summary(path: Path) -> str:
    if not path.exists():
        return "missing"
    if path.is_dir():
        return "directory"
    size = path.stat().st_size
    if size == 0:
        return "empty"
    if size > 32768:
        return f"exists, {size} bytes, large"
    return f"exists, {size} bytes"


def config_paths(workspace: Path, git_root: Path | None) -> list[Path]:
    paths = [
        Path.home() / ".codex" / "config.toml",
    ]
    if git_root:
        paths.append(git_root / ".codex" / "config.toml")
    paths.append(workspace / ".codex" / "config.toml")
    result: list[Path] = []
    seen: set[Path] = set()
    for path in paths:
        resolved = path.expanduser().resolve()
        if resolved not in seen:
            seen.add(resolved)
            result.append(resolved)
    return result


def extract_config_signals(path: Path) -> list[str]:
    if not path.exists() or not path.is_file():
        return []
    text = path.read_text(errors="replace")
    keys = [
        "sandbox_mode",
        "approval_policy",
        "approvals_reviewer",
        "default_permissions",
        "tool_suggest",
        "project_doc_max_bytes",
        "project_doc_fallback_filenames",
    ]
    found = []
    for key in keys:
        if key in text:
            found.append(key)
    return found


def count_skills(root: Path) -> int:
    if not root.exists():
        return 0
    return sum(1 for _ in root.glob("*/SKILL.md"))


def should_skip(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)


def large_context_files(workspace: Path, limit: int = 12) -> list[tuple[int, Path]]:
    rows: list[tuple[int, Path]] = []
    for path in workspace.rglob("*"):
        if should_skip(path.relative_to(workspace)):
            continue
        if not path.is_file():
            continue
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size >= 512_000 or (path.suffix.lower() in TEXT_SUFFIXES and size >= 200_000):
            rows.append((size, path))
    return sorted(rows, reverse=True)[:limit]


def markdown_report(workspace: Path) -> str:
    workspace = workspace.resolve()
    git_root = find_git_root(workspace)
    codex_code, codex_out = run(["codex", "--version"], workspace)
    git_code, git_status = run(["git", "status", "--short"], workspace)

    lines = [
        "# Codex Reliability Preflight",
        "",
        f"- Workspace: `{workspace}`",
        f"- Git root: `{git_root or 'not detected'}`",
        f"- Codex version: `{codex_out if codex_code == 0 else 'not detected'}`",
        "",
        "## Instruction Files",
        "",
    ]

    for path in instruction_candidates(workspace, git_root):
        lines.append(f"- `{path}`: {file_summary(path)}")

    lines.extend(["", "## Config Signals", ""])
    for path in config_paths(workspace, git_root):
        signals = extract_config_signals(path)
        detail = ", ".join(signals) if signals else file_summary(path)
        lines.append(f"- `{path}`: {detail}")

    lines.extend(["", "## Skill Counts", ""])
    skill_roots = [
        workspace / ".agents" / "skills",
        (git_root / ".agents" / "skills") if git_root else workspace / ".agents" / "skills",
        Path.home() / ".agents" / "skills",
        Path.home() / ".codex" / "skills",
    ]
    seen_roots: set[Path] = set()
    for root in skill_roots:
        resolved = root.expanduser().resolve()
        if resolved in seen_roots:
            continue
        seen_roots.add(resolved)
        lines.append(f"- `{resolved}`: {count_skills(resolved)} skills")

    lines.extend(["", "## Git State", ""])
    if git_code == 0:
        changed = [line for line in git_status.splitlines() if line.strip()]
        lines.append(f"- Changed files: {len(changed)}")
        for line in changed[:20]:
            lines.append(f"  - `{line}`")
        if len(changed) > 20:
            lines.append(f"  - ... {len(changed) - 20} more")
    else:
        lines.append("- Git status unavailable")

    lines.extend(["", "## Context Risk Files", ""])
    big_files = large_context_files(workspace)
    if not big_files:
        lines.append("- No large context-risk files found with default thresholds.")
    else:
        for size, path in big_files:
            try:
                rel = path.relative_to(workspace)
            except ValueError:
                rel = path
            lines.append(f"- `{rel}`: {size} bytes")

    lines.extend(
        [
            "",
            "## Suggested Next Checks",
            "",
            "- If a long task is starting, create or refresh a `HANDOFF.md` before implementation.",
            "- If instructions are missing or large, verify active `AGENTS.md` files and split reusable workflows into skills.",
            "- If approvals are noisy, inspect permission mode and config; prefer scoped workspace access over full access.",
            "- If turns are slow, reduce context first, then isolate optional tool/skill/plugin overhead.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", default=".", help="Workspace or repo path")
    parser.add_argument("--output", help="Markdown report path")
    args = parser.parse_args()

    workspace = Path(args.workspace).expanduser()
    report = markdown_report(workspace)
    if args.output:
        output = Path(args.output).expanduser()
        output.write_text(report)
        print(f"Wrote {output}")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
