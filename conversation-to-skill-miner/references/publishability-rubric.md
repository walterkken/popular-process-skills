# Publishability Rubric

Use this rubric before turning conversation material into a public skill.

## Publish Now

Publish a skill candidate when all are true:

- It is a repeated workflow, not a one-off answer.
- It can be useful without private conversation context.
- It contains no secrets, credentials, private contact data, or raw chat logs.
- It does not depend on unsafe behavior, impersonation, piracy, stalking, or
  unconsented profiling.
- It has a clear trigger description and at least one realistic use case.
- It can be validated with `quick_validate.py` and, when needed, a runnable
  script or example.

## Review First

Keep a candidate in review when any are true:

- It involves personal finances, jobs, admissions, health, dating, private
  messaging, OSINT, or public-sector opportunities.
- It has good workflow shape but still contains personal details.
- It needs current laws, prices, APIs, or platform rules.
- It lacks a clear audience or repeatable task boundary.
- It may overlap with an existing skill and should be merged instead.

## Keep Private

Do not publish when any are true:

- It includes raw private messages, private profiles, secrets, tokens, API keys,
  activation codes, or non-public documents.
- It enables harassment, stalking, impersonation, piracy, fake engagement, spam,
  evasion of platform rules, or unconsented profiling.
- The useful part is mainly a user's personal context rather than a general
  method.

## Packaging Checklist

- Replace personal examples with generic examples.
- Keep source pointers local when they reference private archives.
- Put long rationale into a single `references/` file.
- Add scripts only for deterministic tasks.
- Validate every new skill folder.
- Upload only the skill, public references, examples, and safe scripts.
