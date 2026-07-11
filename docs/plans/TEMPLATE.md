---
status: draft        # draft | active | done | abandoned
expires: 2026-08-01  # gate flags this plan past this date — plans are disposable
owner: <human or agent/topic branch>
---

# <Plan title>

## Goal
One paragraph. What observable behavior exists when this is done that doesn't now?

## Slices
Smallest increments that each leave the repo green. One line each.

1.
2.

## Verification
The exact command(s) that prove each slice works — these are what "done" means.
Behavioral checks only; never source-string assertions.

## Out of scope
What this plan deliberately does not touch (agents: do not "improve" these in passing).
