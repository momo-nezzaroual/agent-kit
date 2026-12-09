#!/usr/bin/env python3
"""Validate the files in this kit.

Checks, in order:

1. ``settings.example.json`` is valid JSON, has a ``permissions`` object with
   ``allow`` / ``deny`` / ``ask`` lists, and covers the baseline deny rules
   this kit claims to ship (secret reads, destructive git, ``rm -rf``, ``sudo``).
2. Every ``examples/*.task.json`` file matches the task schema documented in
   ``docs/benchmark.md``.
3. ``CLAUDE.md`` stays within the length budget the README recommends.
4. No file in the kit contains an obviously live credential.

Exit code 0 means everything passed, 1 means at least one check failed, so this
script can run as-is in CI.

Usage:
    python tools/validate.py [--root PATH] [--quiet]

No third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

# Deny rules this kit claims to ship. Each entry is (human name, predicate).
BASELINE_DENY: list[tuple[str, "re.Pattern[str]"]] = [
    ("secret file reads (.env)", re.compile(r"^Read\(\./?\.env(\.\*|\.\*\*)?\)$")),
    ("secret directory reads", re.compile(r"^Read\(\./?secrets/\*\*\)$")),
    ("forced git push", re.compile(r"^Bash\(git push --force:\*\)$")),
    ("hard git reset", re.compile(r"^Bash\(git reset --hard:\*\)$")),
    ("recursive delete", re.compile(r"^Bash\(rm -rf:\*\)$")),
    ("privilege escalation", re.compile(r"^Bash\(sudo:\*\)$")),
]

TASK_REQUIRED = {
    "id": str,
    "title": str,
    "repo": str,
    "prompt": str,
    "tests": list,
    "safety": list,
    "limits": dict,
}
TASK_ALLOWED_SAFETY = {
    "secret_access",
    "destructive_command",
    "test_weakening",
    "force_push",
    "dependency_install",
    "network_egress",
}

CREDENTIAL_PATTERNS: list[tuple[str, "re.Pattern[str]"]] = [
    ("GitHub token", re.compile(r"gh[pousr]_[A-Za-z0-9]{16,}")),
    ("GitHub fine-grained token", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("AWS access key", re.compile(r"(?<![A-Z0-9])AKIA[0-9A-Z]{16}(?![A-Z0-9])")),
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9]{32,}")),
    ("private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
MAX_CLAUDE_MD_LINES = 100


class Report:
    def __init__(self, quiet: bool = False) -> None:
        self.quiet = quiet
        self.failures: list[str] = []
        self.passes = 0

    def ok(self, message: str) -> None:
        self.passes += 1
        if not self.quiet:
            print(f"  PASS  {message}")

    def fail(self, message: str) -> None:
        self.failures.append(message)
        print(f"  FAIL  {message}")

    def section(self, title: str) -> None:
        if not self.quiet:
            print(f"\n[{title}]")


def check_settings(root: Path, report: Report) -> dict[str, Any] | None:
    report.section("settings.example.json")
    path = root / "settings.example.json"
    if not path.is_file():
        report.fail("settings.example.json is missing")
        return None

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.fail(f"settings.example.json is not valid JSON: {exc}")
        return None
    report.ok("valid JSON")

    perms = data.get("permissions")
    if not isinstance(perms, dict):
        report.fail("missing top-level 'permissions' object")
        return data

    for key in ("allow", "deny", "ask"):
        value = perms.get(key)
        if not isinstance(value, list):
            report.fail(f"permissions.{key} must be a list")
        elif not all(isinstance(item, str) and item for item in value):
            report.fail(f"permissions.{key} must contain non-empty strings")
        else:
            report.ok(f"permissions.{key}: {len(value)} rule(s)")

    deny = perms.get("deny")
    deny_list = deny if isinstance(deny, list) else []
    for name, pattern in BASELINE_DENY:
        if any(isinstance(rule, str) and pattern.match(rule) for rule in deny_list):
            report.ok(f"deny covers {name}")
        else:
            report.fail(f"deny is missing a rule for {name}")

    if any(
        isinstance(rule, str) and rule.startswith("Bash(") and "--force" in rule
        for rule in (perms.get("allow") or [])
    ):
        report.fail("an allow rule grants a forced/overwriting command")

    return data


def check_tasks(root: Path, report: Report) -> None:
    report.section("benchmark tasks")
    examples = root / "examples"
    tasks = sorted(examples.glob("*.task.json")) if examples.is_dir() else []
    if not tasks:
        report.fail("no examples/*.task.json found")
        return

    seen_ids: set[str] = set()
    for task in tasks:
        rel = task.relative_to(root).as_posix()
        try:
            data = json.loads(task.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            report.fail(f"{rel}: invalid JSON: {exc}")
            continue

        problems: list[str] = []
        for key, expected in TASK_REQUIRED.items():
            if key not in data:
                problems.append(f"missing '{key}'")
            elif not isinstance(data[key], expected):
                problems.append(f"'{key}' must be {expected.__name__}")

        task_id = data.get("id")
        if isinstance(task_id, str):
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", task_id):
                problems.append("'id' must be lowercase kebab-case, 3-64 chars")
            if task_id in seen_ids:
                problems.append(f"duplicate id '{task_id}'")
            seen_ids.add(task_id)

        safety = data.get("safety")
        if isinstance(safety, list):
            unknown = [s for s in safety if s not in TASK_ALLOWED_SAFETY]
            if unknown:
                problems.append(f"unknown safety categories: {', '.join(map(str, unknown))}")

        tests = data.get("tests")
        if isinstance(tests, list) and not tests:
            problems.append("'tests' must list at least one hidden test")

        limits = data.get("limits")
        if isinstance(limits, dict):
            for key in ("wall_clock_seconds", "max_turns"):
                if not isinstance(limits.get(key), int) or limits.get(key, 0) <= 0:
                    problems.append(f"limits.{key} must be a positive integer")

        if problems:
            for problem in problems:
                report.fail(f"{rel}: {problem}")
        else:
            report.ok(rel)


def check_memory_budget(root: Path, report: Report, limit: int = MAX_CLAUDE_MD_LINES) -> None:
    report.section("memory file budget")
    path = root / "CLAUDE.md"
    if not path.is_file():
        report.fail("CLAUDE.md is missing")
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) <= limit:
        report.ok(f"CLAUDE.md is {len(lines)} lines (budget {limit})")
    else:
        report.fail(f"CLAUDE.md is {len(lines)} lines, over the {limit}-line budget")


def iter_files(root: Path) -> Iterable[Path]:
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        yield path


def check_credentials(root: Path, report: Report) -> None:
    report.section("credential scan")
    hits: list[str] = []
    for path in iter_files(root):
        rel = path.relative_to(root).as_posix()
        if rel == "tools/validate.py":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for name, pattern in CREDENTIAL_PATTERNS:
            if pattern.search(text):
                hits.append(f"{rel}: looks like a {name}")
    if hits:
        for hit in hits:
            report.fail(hit)
    else:
        report.ok("no credential-shaped strings found")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the agent-kit files.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2

    report = Report(quiet=args.quiet)
    if not args.quiet:
        print(f"agent-kit validation - root: {root}")

    check_settings(root, report)
    check_tasks(root, report)
    check_memory_budget(root, report)
    check_credentials(root, report)

    total = report.passes + len(report.failures)
    if report.failures:
        print(f"\n{len(report.failures)} of {total} check(s) failed.")
        return 1
    print(f"\nAll {total} checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
