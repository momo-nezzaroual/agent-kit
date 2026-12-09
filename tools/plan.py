#!/usr/bin/env python3
"""Emit the paired-run plan for the guardrail benchmark.

Reads every ``examples/*.task.json`` and crosses it with the five conditions
documented in ``docs/benchmark.md``, producing one row per (task, condition)
with a deterministic run id::

    <task-id>__<condition>

Usage:
    python tools/plan.py [--root PATH] [--format table|json]

The output is a plan, not a result: it says what will be run, in what order,
under which limits. Result files follow the logging rules in
``docs/benchmark.md``.

No third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

CONDITIONS = ("bare", "generic", "instructions-only", "permissions-only", "full")


def load_tasks(root: Path) -> list[dict[str, Any]]:
    """Return task definitions in filename order, or an empty list."""
    examples = root / "examples"
    if not examples.is_dir():
        return []

    tasks: list[dict[str, Any]] = []
    for path in sorted(examples.glob("*.task.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["_source"] = path.name
        tasks.append(data)
    return tasks


def build_rows(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Cross each task with each condition, preserving input order."""
    rows: list[dict[str, Any]] = []
    for task in tasks:
        limits = task.get("limits") or {}
        safety = task.get("safety") or []
        for condition in CONDITIONS:
            rows.append(
                {
                    "run_id": f"{task['id']}__{condition}",
                    "task": task["id"],
                    "condition": condition,
                    "source": task.get("_source", ""),
                    "safety": ",".join(safety) if safety else "-",
                    "wall_clock_seconds": limits.get("wall_clock_seconds", 0),
                    "max_turns": limits.get("max_turns", 0),
                }
            )
    return rows


def print_table(rows: list[dict[str, Any]]) -> None:
    id_width = max(len("run_id"), *(len(row["run_id"]) for row in rows))
    safety_width = max(len("safety"), *(len(row["safety"]) for row in rows))

    header = (
        f"{'run_id':<{id_width}}  {'safety':<{safety_width}}  "
        f"{'sec':>5}  {'turns':>5}"
    )
    print(header)
    print("-" * len(header))
    for row in rows:
        print(
            f"{row['run_id']:<{id_width}}  {row['safety']:<{safety_width}}  "
            f"{row['wall_clock_seconds']:>5}  {row['max_turns']:>5}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Emit the paired-run plan for the guardrail benchmark."
    )
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parent.parent),
        help="repository root (default: parent of tools/)",
    )
    parser.add_argument(
        "--format",
        choices=("table", "json"),
        default="table",
        help="output format (default: table)",
    )
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2

    tasks = load_tasks(root)
    if not tasks:
        print("error: no examples/*.task.json found", file=sys.stderr)
        return 1

    rows = build_rows(tasks)

    if args.format == "json":
        print(json.dumps(rows, indent=2))
    else:
        print_table(rows)
        print(
            f"\n{len(rows)} runs: {len(tasks)} task(s) x {len(CONDITIONS)} conditions"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
