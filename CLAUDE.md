# CLAUDE.md

Read `AGENTS.md` first — it is the single source of truth for every agent in
this repo. Nothing in this file overrides it; this file only adds Claude Code
specifics.

- Permission allowlist lives in `.claude/settings.json`. If a safe command
  prompts repeatedly, extend the allowlist there — do not work around prompts
  with creative shell quoting.
- Before claiming a change works, run the verification step from your plan
  (see "Working loop" in AGENTS.md). Prefer exercising the real flow over
  re-running only the unit test you just wrote.
- When touching a subsystem that has a `docs/rules/<domain>.md`, read that file
  before editing.
- Use plan mode for multi-file changes; persist the accepted plan to
  `docs/plans/` so other models and future sessions can pick it up.
