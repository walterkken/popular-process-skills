# Public Codex Friction Map

Collected: 2026-08-14.

Use this file to ground troubleshooting in real public friction patterns. Treat
issue reports as user evidence, not as proof that every installation has the
same bug.

## 1. Context Compaction And Long-Task Drift

Public pattern:

- Users report that context compaction can lose task state, project rules, TODO
  state, validation requirements, or progress estimates.
- Some reports describe progress moving backwards after compaction or work being
  repeated after a resume.
- Several feature requests ask for non-compactable task state, handoff
  primitives, or agent visibility into context/token pressure.

Examples:

- https://github.com/openai/codex/issues/25792
- https://github.com/openai/codex/issues/24779
- https://github.com/openai/codex/issues/29356
- https://github.com/openai/codex/issues/33310
- https://github.com/openai/codex/issues/36721

User-level mitigation:

- Keep a short external operational tail in `HANDOFF.md`, `PLANS.md`, or topic
  memory.
- Before continuing after compaction, force a state check: read handoff, read
  relevant instructions, run `git status`, inspect changed files, then proceed.
- Split large work into coherent threads and use handoff prompts for migration.

## 2. Instruction Discovery And `AGENTS.md` Opacity

Public pattern:

- Users report confusion around whether global `~/.codex/AGENTS.md` or
  repository `AGENTS.md` files are loaded.
- Some reports ask for clearer diagnostics showing active instruction files.

Examples:

- https://github.com/openai/codex/issues/8759
- https://github.com/openai/codex/issues/27705
- https://github.com/openai/codex/issues/17498
- https://github.com/openai/codex/issues/14687

Official guidance:

- Codex discovers global instructions under Codex home and repo instructions
  from project root down to the current directory.
- Files closer to the current directory take precedence because they appear
  later in the combined prompt.
- Codex skips empty files and has a combined-size limit.

User-level mitigation:

- Put repo-critical instructions in repo `AGENTS.md`, not only global memory.
- Keep `AGENTS.md` concise; move task procedures into skills or linked docs.
- Verify active instructions with a direct "summarize current instructions"
  prompt or TUI/session logs when necessary.

## 3. Missing Durable Memory

Public pattern:

- Users dislike correcting Codex repeatedly without those lessons becoming
  durable.
- Users report that manually updating `AGENTS.md` is high-friction for niche
  preferences.

Examples:

- https://github.com/openai/codex/issues/8368
- https://github.com/openai/codex/issues/18343
- https://github.com/openai/codex/issues/19758

User-level mitigation:

- Convert repeated corrections into the smallest durable surface:
  `AGENTS.md` for repo rules, a skill for workflows, a topic-memory file for
  project history, or a scheduled reflection task for periodic cleanup.
- Avoid storing secrets, private chat logs, or raw personal data in memory.

## 4. Approval Fatigue And Permission Confusion

Public pattern:

- Users report repeated prompts even after approving tools or commands for the
  session.
- Complaints often mix two separate concepts: sandbox boundaries and approval
  policy.

Examples:

- https://github.com/openai/codex/issues/16911
- https://github.com/openai/codex/issues/5131
- https://github.com/openai/codex/issues/10187
- https://github.com/openai/codex/issues/13117

Official guidance:

- The sandbox controls filesystem/network boundaries.
- Approval policy controls when Codex pauses before crossing those boundaries.
- Full access removes sandbox protections and should be intentional, not merely
  a convenience setting.

User-level mitigation:

- Use a workspace-scoped profile for trusted local work.
- Add narrow command rules for recurring safe actions.
- Keep secrets denied even in write-capable profiles.

## 5. Slow, Stuck, Or Unclear Progress

Public pattern:

- Users report slow turns, stuck Thinking states, long resume hangs, and
  performance regressions around tool suggestions, app-server, Remote-SSH, or
  heavy context.

Examples:

- https://github.com/openai/codex/issues/27905
- https://github.com/openai/codex/issues/12161
- https://github.com/openai/codex/issues/19608
- https://github.com/openai/codex/issues/36097

User-level mitigation:

- Separate context problems from runtime problems.
- For context overload, migrate to a fresh thread with a handoff.
- For runtime hangs, collect version, platform, extension/app-server logs,
  network/auth status, and the smallest reproduction.
- For optional features that add overhead, disable one at a time and measure.

## 6. Scope Drift And Plan Non-Compliance

Public pattern:

- Users report agents moving outside approved plans, replacing requested
  deliverables with meta-work, or terminating before acceptance gates.

Examples:

- https://github.com/openai/codex/issues/36600
- https://github.com/openai/codex/issues/37278

User-level mitigation:

- Make acceptance gates explicit before implementation.
- Require a final evidence check against the original request.
- Use a checkpoint file for approved scope and forbid changes outside it unless
  the user confirms.

## Official Product Capabilities To Lean On

- Official best practices recommend clear goal/context/constraints/done-when,
  planning for difficult tasks, concise `AGENTS.md`, skills for repeatable
  work, tests/review, and one chat per coherent outcome.
- Official skills guidance says skills package instructions, resources, and
  scripts; descriptions drive implicit activation; Codex uses progressive
  disclosure.
- Official Codex app guidance emphasizes parallel agents, worktrees, skills,
  and automations as core ways to supervise long-running agent work.

Relevant official pages:

- https://learn.chatgpt.com/guides/best-practices
- https://learn.chatgpt.com/docs/build-skills
- https://learn.chatgpt.com/docs/agent-configuration/agents-md
- https://learn.chatgpt.com/docs/sandboxing
- https://openai.com/index/introducing-the-codex-app/
