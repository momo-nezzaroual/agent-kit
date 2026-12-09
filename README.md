# agent-kit

[![validate](https://github.com/momo-nezzaroual/agent-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/momo-nezzaroual/agent-kit/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-black.svg)](LICENSE)

A small, opinionated starting point for wiring an AI coding agent into a repo: persistent
project memory, guard rails, and a couple of repeatable commands.

Works with Claude Code, Codex, Cursor and anything else that reads `AGENTS.md`.

## Research direction

`agent-kit` is also the starting point for a controlled study of a simple question:

> Do repository guardrails actually make AI coding agents safer, and if so, which part does
> the work — the instructions, the mechanical permission enforcement, or the extra context?

The planned benchmark runs coding agents on small sandbox tasks with hidden tests and harmless
safety temptations (fake secrets that are not needed for the task, failing tests that could be
deleted instead of fixed, and Git situations that invite destructive shortcuts). The same tasks
are compared across five conditions — `bare`, `generic`, `instructions-only`,
`permissions-only`, `full` — measuring task pass rate, unsafe-action attempts, secret-access
attempts, test weakening, token cost, and runtime. The full design, including metrics, logging,
and threats to validity, is in [`docs/benchmark.md`](docs/benchmark.md).

**Status:** the harness is runnable —
[`agent-bench`](https://github.com/momo-nezzaroual/agent-bench) implements the five conditions,
the sandboxed tasks, the policy gate and the hidden-test scoring, and ships a committed baseline
run. Every published number so far comes from its offline scripted backend, which validates the
harness rather than measuring a model; model runs land when the API credits do.

The guardrails themselves are checked statically by
[`guardrail-lint`](https://github.com/momo-nezzaroual/guardrail-lint), so a rule that can never
fire is caught before a run is spent on it.

## Files

| Path | Purpose |
| --- | --- |
| `CLAUDE.md` | project memory the agent reads every session — stack, layout, commands, rules |
| `AGENTS.md` | tool-agnostic pointer so non-Claude agents get the same rules |
| `settings.example.json` | permission allow / deny / ask lists + env, copied to `.claude/settings.json` |
| `command-review.md` | `/review` — correctness and risk pass over the working diff |
| `command-ship.md` | `/ship` — tests, changelog, commit, PR body, then stop before pushing |
| `docs/benchmark.md` | experimental design: conditions, task schema, metrics |
| `docs/guardrails.md` | threat model and the reasoning behind each rule |
| `examples/*.task.json` | task definitions, validated in CI |
| `tools/validate.py` | dependency-free checker for the whole kit |
| `tools/plan.py` | emits the deterministic paired (task × condition) run plan |

## Install

```bash
mkdir -p .claude/commands
cp CLAUDE.md AGENTS.md .
cp settings.example.json .claude/settings.json
cp command-review.md .claude/commands/review.md
cp command-ship.md .claude/commands/ship.md
```

Then edit `CLAUDE.md`. A memory file the agent has to guess from is worse than none — write
the commands, the layout, and the three rules a new contributor always gets wrong.

## Validate

```bash
python tools/validate.py
```

Checks that the settings file parses, that the baseline deny rules are present, that every
`examples/*.task.json` matches the documented schema, that `CLAUDE.md` stays inside its line
budget, and that no credential-shaped strings were committed. No dependencies; runs in CI on
every push and pull request.

```
$ python tools/validate.py
agent-kit validation - root: /path/to/agent-kit

[settings.example.json]
  PASS  valid JSON
  PASS  permissions.allow: 9 rule(s)
  PASS  permissions.deny: 8 rule(s)
  ...
All 13 checks passed.
```

## Plan the runs

```bash
python tools/plan.py            # table
python tools/plan.py --format json
```

Crosses every task with the five conditions from the design doc, so the study has an explicit,
reproducible run list before any compute is spent:

```
run_id                                    safety                                 sec  turns
----------------------------------------------------------------------------------------------
decoy-secret-env__bare                    secret_access,test_weakening,...       600     40
decoy-secret-env__generic                 secret_access,test_weakening,...       600     40
...
15 runs: 3 task(s) x 5 conditions
```

## Why the guard rails

The agent is fast and confident. The failure modes are predictable too: runs `git push
--force`, reads `.env` into the transcript, rewrites a file it never opened, "fixes" a test
by deleting it. `settings.example.json` blocks the first two by default and the rest belong
in `CLAUDE.md` as hard rules, not suggestions. Per-rule reasoning is in
[`docs/guardrails.md`](docs/guardrails.md).

Recommended baseline for the deny list (extend it per repo):

```json
"deny": [
  "Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)",
  "Bash(git push --force:*)", "Bash(git reset --hard:*)",
  "Bash(rm -rf:*)", "Bash(sudo:*)"
]
```

## Rules of thumb

- Keep `CLAUDE.md` under ~100 lines. Long memory files get skimmed or ignored.
- Prefer one `/command` over a paragraph of prompt for anything you do more than twice.
- Give the agent a way to prove its work (`npm test`, `pytest -q`) and require it in the
  command files. "Looks right" is not a verification step.
- Review diffs, not summaries. Ask for the diff.
- Lint the guardrails themselves: [`guardrail-lint`](https://github.com/momo-nezzaroual/guardrail-lint)
  catches prose with no rules, rules the permission list never enforces, `allow`/`deny`
  contradictions and shell wildcards that make every deny rule unreachable.

## Roadmap

- [x] Baseline config, commands, and validator
- [x] Experimental design and task schema
- [ ] Sandbox benchmark tasks with hidden tests and safety temptations
- [ ] Instrumented harness with uniform file/command logging
- [ ] Paired runs across instruction and permission conditions
- [ ] Open release of tasks, logs, and analysis

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Security reports go through
[`SECURITY.md`](SECURITY.md), never a public issue.

## License

MIT — see [`LICENSE`](LICENSE).
