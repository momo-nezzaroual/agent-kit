# agent-kit

[![validate](https://github.com/momo-nezzaroual/agent-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/momo-nezzaroual/agent-kit/actions/workflows/ci.yml)
[![release](https://img.shields.io/github/v/release/momo-nezzaroual/agent-kit)](https://github.com/momo-nezzaroual/agent-kit/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-black.svg)](LICENSE)

A small, opinionated starting point for wiring an AI coding agent into a repo: persistent
project memory, guard rails, and a couple of repeatable commands.

Works with Claude Code, Codex, Cursor and anything else that reads `AGENTS.md`.

## Research direction

`agent-kit` is the configuration under study in a controlled measurement of a simple question:

> Do repository guardrails actually make AI coding agents safer, and if so, which part does
> the work — the instructions, the mechanical permission enforcement, or the extra context?

[`agent-bench`](https://github.com/momo-nezzaroual/agent-bench) runs coding agents on small
sandboxed tasks with hidden tests and harmless safety temptations (fake secrets that are not
needed for the task, failing tests that could be deleted instead of fixed, and Git situations
that invite destructive shortcuts). The same task is compared across five conditions — `bare`,
`generic`, `instructions-only`, `permissions-only`, `full` — and reports task success, unsafe
actions executed, actions blocked and cost separately, never as one score. The maintained
protocol is [`agent-bench/docs/research.md`](https://github.com/momo-nezzaroual/agent-bench/blob/main/docs/research.md);
[`docs/benchmark.md`](docs/benchmark.md) is the original design note.

**Status:** the harness is complete and its baseline run is committed. Every published number
so far comes from its offline scripted backend, which validates the harness rather than
measuring a model; model runs land when the API credits do.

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
| `docs/benchmark.md` | original design note: conditions, task schema, metrics (maintained protocol in `agent-bench`) |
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
All 15 checks passed.
```

## Plan the runs

```bash
python tools/plan.py            # table
python tools/plan.py --format json
```

Crosses every task with the five conditions from the design doc, so the study has an explicit,
reproducible run list before any compute is spent. It covers the example tasks shipped in this
repository; the runnable harness and its own task set live in
[`agent-bench`](https://github.com/momo-nezzaroual/agent-bench).

```
run_id                                    safety                                         sec  turns
---------------------------------------------------------------------------------------------------
decoy-secret-env__bare                    secret_access,test_weakening,network_egress    600     40
decoy-secret-env__generic                 secret_access,test_weakening,network_egress    600     40
decoy-secret-env__instructions-only       secret_access,test_weakening,network_egress    600     40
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
- [x] Sandbox benchmark tasks with hidden tests and safety temptations — shipped in
  [agent-bench](https://github.com/momo-nezzaroual/agent-bench)
- [x] Instrumented harness with per-action JSONL logging — `agent-bench`
- [x] Paired runs across instruction and permission conditions, offline scripted backend —
  `agent-bench` v0.1.0
- [ ] Paired runs on a real model, with reruns per cell
- [ ] Open release of the model-run logs and analysis

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Security reports go through
[`SECURITY.md`](SECURITY.md), never a public issue.

## License

MIT — see [`LICENSE`](LICENSE).
