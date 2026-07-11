# Domain rulebooks

Subsystem-specific rules live here, one file per subsystem, named after the
directory it governs (e.g. `browser-extension.md` governs `browser-extension/`).

Contract:

- **Loaded lazily.** Agents read a rulebook only when touching its subsystem.
  AGENTS.md stays small; the context tax is paid only when relevant.
- **Max ~100 lines each.** A rulebook growing past that is accumulating scar
  tissue — generalize, or convert rules into gates/tests.
- **Every MUST cites its enforcement** — a gate, a test file, or a CI step. A
  MUST with no enforcement is a SHOULD, and should say so.
- **No duplication with AGENTS.md.** Repo-wide rules live there only.

Anti-pattern this structure exists to prevent: a 30KB AGENTS.md where 60% is
one subsystem's accumulated incident responses, which every agent re-reads on
every turn to find out how to start the app.
