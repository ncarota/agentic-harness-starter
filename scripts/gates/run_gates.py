#!/usr/bin/env python3
"""Single entry point for repo gates. Reads harness.toml at the repo root.

Stage policy:
  prototype  — structural findings WARN; only the data gate fails.
  expansion  — structural findings FAIL (size, layers, expired exceptions).
  production — everything fails, including expired plan docs.

The data gate (tracked secrets / live data) fails at every stage.

Exit code 0 = all gates pass (warnings allowed), 1 = at least one failure.
Requires Python 3.11+ (tomllib) and git.
"""
from __future__ import annotations

import datetime
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = Path(__file__).resolve().parent / "exceptions.json"
STAGES = ("prototype", "expansion", "production")


class Report:
    def __init__(self, stage: str) -> None:
        self.stage = stage
        self.failures: list[str] = []
        self.warnings: list[str] = []

    def fail(self, gate: str, msg: str) -> None:
        self.failures.append(f"[{gate}] {msg}")

    def warn(self, gate: str, msg: str) -> None:
        self.warnings.append(f"[{gate}] {msg}")

    def structural(self, gate: str, msg: str) -> None:
        """Warn in prototype, fail from expansion on."""
        if self.stage == "prototype":
            self.warn(gate, msg)
        else:
            self.fail(gate, msg)

    def strict(self, gate: str, msg: str) -> None:
        """Warn below production, fail in production."""
        if self.stage == "production":
            self.fail(gate, msg)
        else:
            self.warn(gate, msg)


def tracked_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return out.stdout.splitlines()


def load_ledger() -> dict[str, dict]:
    if not LEDGER.exists():
        return {}
    data = json.loads(LEDGER.read_text())
    return {e["path"]: e for e in data.get("exceptions", [])}


def line_count(path: Path) -> int:
    try:
        return path.read_text(errors="ignore").count("\n") + 1
    except OSError:
        return 0


def parse_date(value: str) -> datetime.date:
    return datetime.date.fromisoformat(value)


def gate_data(cfg: dict, files: list[str], rep: Report) -> None:
    patterns = [re.compile(p) for p in cfg.get("forbidden_tracked", [])]
    for f in files:
        for pat in patterns:
            if pat.search(f):
                rep.fail("data", f"tracked file matches forbidden pattern {pat.pattern!r}: {f}")
                break


def gate_size(cfg: dict, files: list[str], rep: Report, ledger: dict[str, dict]) -> None:
    today = datetime.date.today()
    include = tuple(cfg.get("include", []))
    exts = tuple(cfg.get("extensions", []))
    hard = int(cfg.get("hard_limit", 600))
    test_hard = int(cfg.get("test_hard_limit", 1200))
    warn_within = int(cfg.get("warn_within", 50))

    for f in files:
        if include and not f.startswith(tuple(d.rstrip("/") + "/" for d in include)):
            continue
        if not f.endswith(exts):
            continue
        n = line_count(ROOT / f)
        is_test = "test" in Path(f).name.lower() or f.startswith(("tests/", "test/"))
        limit = test_hard if is_test else hard

        exc = ledger.get(f)
        if exc is not None:
            if parse_date(exc["expires_on"]) < today:
                rep.structural(
                    "size",
                    f"exception for {f} expired {exc['expires_on']} "
                    f"(split target: {exc.get('split_target', 'unspecified')})",
                )
            elif n > int(exc["max_lines"]):
                rep.structural(
                    "size", f"{f} is {n} lines, above its exception cap {exc['max_lines']}"
                )
            continue

        if n > limit:
            rep.structural(
                "size",
                f"{f} is {n} lines (limit {limit}). Split by responsibility or "
                f"have a human add a dated exception to {LEDGER.name}.",
            )
        elif not is_test and n > limit - warn_within:
            rep.warn(
                "size",
                f"{f} is pinned at {n} lines, just under the {limit} limit — if this "
                "was split to duck the gate, split by responsibility instead.",
            )


def gate_ledger(files: list[str], rep: Report, ledger: dict[str, dict]) -> None:
    tracked = set(files)
    for path, exc in ledger.items():
        for field in ("expires_on", "max_lines", "rationale"):
            if field not in exc:
                rep.structural("ledger", f"exception for {path} missing required field {field!r}")
        if path not in tracked:
            rep.warn("ledger", f"exception references untracked/deleted file {path} — prune it")


def gate_plans(cfg: dict, rep: Report) -> None:
    plans_dir = ROOT / cfg.get("dir", "docs/plans")
    if not plans_dir.is_dir():
        return
    today = datetime.date.today()
    for plan in sorted(plans_dir.glob("*.md")):
        if plan.name.upper().startswith("TEMPLATE"):
            continue
        text = plan.read_text(errors="ignore")
        status = re.search(r"^status:\s*(\w+)", text, re.M)
        expires = re.search(r"^expires:\s*([0-9-]+)", text, re.M)
        if status and status.group(1) in ("done", "abandoned"):
            rep.warn("plans", f"{plan.name} is {status.group(1)} — delete it (history lives in git)")
            continue
        if not expires:
            rep.structural("plans", f"{plan.name} has no 'expires:' front-matter date")
        elif parse_date(expires.group(1)) < today:
            rep.strict(
                "plans",
                f"{plan.name} expired {expires.group(1)} — finish it, re-date it "
                "deliberately, or delete it",
            )


def gate_layers(layer_rules: list[dict], files: list[str], rep: Report) -> None:
    for rule in layer_rules:
        prefix = rule["path_prefix"]
        pat = re.compile(rule["forbidden_pattern"])
        for f in files:
            if not f.startswith(prefix):
                continue
            text = (ROOT / f).read_text(errors="ignore")
            if pat.search(text):
                rep.structural(
                    "layers", f"{f} violates dependency rule ({rule.get('reason', pat.pattern)})"
                )


def gate_branches(rep: Report) -> None:
    head = subprocess.run(
        ["git", "symbolic-ref", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True
    )
    default = head.stdout.strip() or "main"
    merged = subprocess.run(
        ["git", "branch", "--merged", default, "--format=%(refname:short)"],
        cwd=ROOT, capture_output=True, text=True,
    )
    stale = [
        b for b in merged.stdout.splitlines()
        if b and b not in (default, "main", "master")
    ]
    if stale:
        rep.warn("branches", f"fully-merged branches to delete: {', '.join(stale)}")


def main() -> int:
    cfg = tomllib.loads((ROOT / "harness.toml").read_text())
    stage = cfg.get("project", {}).get("stage", "prototype")
    if stage not in STAGES:
        print(f"harness.toml: unknown stage {stage!r} (expected one of {STAGES})")
        return 1

    rep = Report(stage)
    files = tracked_files()
    ledger = load_ledger()
    gates = cfg.get("gates", {})

    gate_data(gates.get("data", {}), files, rep)
    gate_size(gates.get("size", {}), files, rep, ledger)
    gate_ledger(files, rep, ledger)
    gate_plans(gates.get("plans", {}), rep)
    gate_layers(gates.get("layers", []), files, rep)
    gate_branches(rep)

    print(f"harness gates — stage: {stage}")
    for w in rep.warnings:
        print(f"  WARN {w}")
    for f in rep.failures:
        print(f"  FAIL {f}")
    if rep.failures:
        print(f"\n{len(rep.failures)} failure(s), {len(rep.warnings)} warning(s).")
        return 1
    print(f"\nAll gates pass ({len(rep.warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
