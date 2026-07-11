# ADR 0001: Record architecture decisions as ADRs

Status: accepted
Date: <FILL IN>

## Context
Agent sessions produce lots of transient reasoning. Without a durable record,
decisions get re-litigated every session and drift silently.

## Decision
Durable, hard-to-reverse decisions (layering, storage, protocols, public
contracts) get a one-page numbered ADR in this directory. Everything else —
reviews, findings, validation snapshots — is session output and is not committed.

## Consequences
ADRs are the only markdown in this repo without an expiry. Keep them to one
page; an ADR that needs ten pages is a design doc pretending to be a decision.
