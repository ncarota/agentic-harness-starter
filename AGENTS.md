# AGENTS.md — single source of truth for all coding agents

Every agent (Codex, Claude Code, anything else) reads this file. `CLAUDE.md` is a
pointer here, not a second rulebook. **Hard budget: this file stays under 150
lines.** Rules that apply to only one subsystem live in `docs/rules/<domain>.md`
and are read only when touching that subsystem. If you are about to append a new
paragraph here after a mistake, stop: either generalize an existing rule or turn
the mistake into a gate. Prose that nobody enforces is scar tissue, not safety.

## TL;DR

- Run the app: `<FILL IN: e.g. make dev / npm start>`
- Run the tests: `<FILL IN: e.g. pytest -q / npm test>`
- Run everything CI will run: `python3 scripts/gates/run_gates.py`
- Project stage: `[project].stage` in `harness.toml` — gates ratchet up with stage
  (`prototype` → `expansion` → `production`). Never change the stage in a feature change.
- Subsystem rules: `docs/rules/` — read the file matching the code you touch.

## Non-negotiables

Each rule names its enforcement. A rule that matters and has no gate is a bug in
this file — wire it into CI or delete it.

1. **CI is the source of truth.** Every gate advertised here runs in
   `.github/workflows/ci.yml`. Local runs are a convenience; CI is the contract.
2. **No live data or secrets inside the repo tree.** Real user data, tokens,
   `.env`, credentials live outside the directory agents edit. Enforced by the
   data gate in `run_gates.py` — it fails at **every** stage, including prototype.
3. **Tests assert behavior, not source text.** Never write a test that reads a
   source file and greps it for strings. If you want to freeze structure, add a
   gate check instead — gates are for structure, tests are for behavior.
4. **Size and complexity limits are exception-ledgered, not negotiable inline.**
   Oversize files need an entry in `scripts/gates/exceptions.json` with an
   `expires_on` date, a rationale, and a split target. **Only a human adds or
   extends an exception.** Never edit thresholds, refresh a baseline, or touch
   the ledger as part of a feature change.
5. **Verify before you report.** "Done" means the verification command from your
   plan was actually run and its output supports the claim. If verification
   fails or was skipped, say so plainly — a false "all tests pass" costs more
   than the failure itself.

## Working loop

1. For work spanning multiple files or sessions, write a plan to `docs/plans/`
   from `TEMPLATE.md`. Plans carry an `expires:` date and are garbage-collected
   by the plans gate — session output is disposable by default.
2. Implement in the smallest slice that leaves the repo green.
3. Run the narrowest test that exercises the change, then `run_gates.py`.
4. Report what was run, what passed, and what was **not** verified.

## Architecture ownership

<FILL IN at project start. Keep to ~10 lines. State which module owns each
concern and the allowed dependency direction. Example:>

- `domain/` owns business rules. `api/` and `ui/` may import `domain/`; never the
  reverse. One module owns each concern — if two modules both parse X, one is wrong.
- Encode each direction rule in `[gates.layers]` in `harness.toml` so it is
  machine-checked, then list it here in one line.

## Change hygiene

- Branch only from a fresh main: `git fetch origin && git merge --ff-only` (or
  confirm `main` matches `origin/main`) before you cut a working branch. Work
  branched off a stale local main lands broken or silently reverts remote work.
- Branches: `<agent>/<topic>` (e.g. `codex/import-dedupe`, `claude/receipt-ocr`).
  Delete after merge — the branch gate warns on fully-merged leftovers.
- Commits: imperative and scoped. No `WIP` / `checkpoint` commits on the main branch.
- Docs: durable decisions go in `docs/adr/` (one page, numbered). Plans go in
  `docs/plans/` with an expiry. Dated snapshot output (reviews, validation
  reports, findings dumps) is **not committed** — paste it in the PR or chat.

## Known failure modes (observed in real repos — do not repeat)

- **Goodhart splitting:** carving a file into `foo-01.js`…`foo-08.js` to duck the
  size gate. Split by responsibility or take a dated exception; the gate warns on
  files pinned just under the limit for exactly this reason.
- **Exempt monsters:** tests excluded from size rules growing to 9,000 lines.
  Tests here have their own (larger) ceiling — cohesion applies to them too.
- **Rule/CI drift:** advertising coverage floors or checks that CI never runs.
  If you add a rule here, add the CI step in the same change.
- **Baseline laundering:** "refresh baseline" commits that quietly raise limits.
  Ledger changes require a human and their own commit.
- **Doc archaeology:** dozens of `*_2026-03-04.md` files nobody reads. The plans
  gate expires them; let it.
