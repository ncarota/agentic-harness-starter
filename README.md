# Agentic Harness Starter

A starting baseline for repos built primarily with coding agents (Codex, Claude
Code, or both), designed to survive the full arc: startup → prototyping →
codebase expansion → contributor onboarding → multi-year production — without
the cleanup pass that usually follows single-developer agent-built prototypes.

## What this is not

This is not a "make model X behave like model Y" playbook. Prompt and persona
transplants move surface behavior (tone, output framing, comment discipline);
they do not move reasoning depth, and the honest projects in that genre measure
themselves and say so. The reliable levers for better agent coding outcomes are
structural, and they are model-agnostic:

1. **Machine-checked feedback loops** (gates, tests, CI) that agents can run
   against themselves mid-task.
2. **Small, tiered instruction files** so every turn isn't taxed re-reading a
   30KB constitution to find the test command.
3. **Task-appropriate model and effort routing** — spend frontier reasoning on
   design and review, not on mechanical edits.
4. **Garbage collection built into the loop** — plans expire, branches get
   pruned, session output is disposable.

## Layout

```
AGENTS.md                     # single source of truth, <150 lines, tiered
CLAUDE.md                     # thin pointer + Claude Code specifics
harness.toml                  # project stage + gate thresholds
scripts/gates/run_gates.py    # one entry point for all repo gates
scripts/gates/exceptions.json # dated, expiring, human-approved debt ledger
.github/workflows/ci.yml      # the gate wall — CI is the source of truth
.claude/settings.json         # permission allowlist + secret-read denials
docs/plans/                   # expiring work plans (TEMPLATE.md)
docs/adr/                     # durable one-page decisions (only docs w/o expiry)
docs/rules/                   # lazily-loaded per-subsystem rulebooks, ≤100 lines
scratch/                      # the one blessed, gitignored scratch dir
```

## Adopting it

1. Copy everything into a new repo (or overlay onto an existing one).
2. Fill every `<FILL IN>` in `AGENTS.md` (run/test commands, architecture
   ownership) and wire your real toolchain into `ci.yml`.
3. Set `[project].stage` in `harness.toml` honestly (`prototype` to start).
4. `python3 scripts/gates/run_gates.py` must pass before the first agent session.

## The stage ratchet

Rigor should track the cost of being wrong, which grows with the project.

| Stage | Trigger to enter | Gate behavior |
|---|---|---|
| `prototype` | day zero | Only the data gate fails. Size/layer/plan issues warn. Move fast; the warnings are a running debt report, not a blocker. |
| `expansion` | first real user, first contributor, or first module you're afraid to touch | Size, layering, and ledger-expiry gates fail. Add coverage floor to CI at whatever today's number is — it only ratchets up. |
| `production` | anything you'd apologize for breaking | Everything fails, including expired plans. Exceptions require human sign-off and expire for real. |

Changing the stage is a human decision in its own commit. This is the honest
alternative to both extremes: full rigor on day one (agents fight the gates
instead of exploring) and no rigor until "later" (later never comes).

## Model and effort routing

Route by task shape, not loyalty. Rough guide for a Codex + Claude setup:

| Task | Model tier | Reasoning effort |
|---|---|---|
| Architecture decisions, ADRs, gnarly debugging | Frontier (Fable-class when available) | high/xhigh |
| Cross-model review of a finished change | The model that *didn't* write it | high |
| Mainline feature implementation | Opus-class / Codex default | default |
| Mechanical edits, fixture generation, doc updates, test scaffolding | Cheapest capable tier | low |

Credit levers that actually work, in descending order of impact:

1. **Don't pay for rework.** A verification loop (AGENTS.md rule 5) is the
   biggest credit saver there is — a false "done" costs a full diagnose-and-redo
   session at frontier prices.
2. **Keep the always-loaded context small.** Every KB in AGENTS.md is paid on
   every turn by every agent. Tiered rulebooks exist for exactly this.
3. **Cross-model review instead of self-review.** Cheaper and more effective
   than asking one model to "be self-correcting": the second model has no
   attachment to the first one's choices.
4. **Cache-friendly session shape.** Long-running sessions with stable prefixes
   beat many fresh sessions re-reading the repo.

## Design notes (why these specific rules)

Drawn from auditing two real, multi-hundred-commit agent-built repos:

- **Gates work.** The audited repos were strict-typed, lint-clean, densely
  tested, and TODO-free — because rules named runnable scripts. Agents respect
  checks far more than prose.
- **Gates get Goodharted.** A hard 450-LOC ceiling produced 15 files pinned at
  440–450 and mechanical `foo-01.js…foo-08.js` splits. Hence: generous ceiling,
  pinned-file warnings, and split-by-responsibility language.
- **Exempt categories grow monsters.** A test-file exemption produced a
  9,208-line test asserting on source *strings*. Hence: tests get their own
  ceiling, and source-grep tests are banned outright (rule 3).
- **Unenforced rules drift.** One repo advertised coverage floors CI never ran.
  Hence rule 1: a rule without a CI step is a bug in AGENTS.md.
- **Self-adjustable baselines become escape hatches.** "Refresh baseline"
  commits quietly raised limits. Hence: ledger changes are human-only, in
  dedicated commits, with expiry dates.
- **Docs and branches accumulate without GC.** 66 dated snapshot docs, 50+
  stale branches. Hence: expiring plans, no committed session output, and a
  merged-branch warning in the gate run.

## License

Apache-2.0 — see [LICENSE](LICENSE).
