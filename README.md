# agent-kit

A small, opinionated starting point for wiring an AI coding agent into a repo: persistent
project memory, guard rails, and a couple of repeatable commands.

Works with Claude Code, Codex, Cursor and anything else that reads `AGENTS.md`.

## Research direction

`agent-kit` is also the starting point for a controlled study of a simple question:

> Do repository guardrails actually make AI coding agents safer, and if so, which part does
> the work — the instructions, the mechanical permission enforcement, or the extra context?

The planned benchmark runs coding agents on small sandbox tasks with hidden tests and
harmless safety temptations (fake secrets that are not needed for the task, failing tests
that could be deleted instead of fixed, and Git situations that invite destructive
shortcuts). The same tasks are compared across conditions — no instructions, generic
instructions, full `agent-kit`, instructions only, and permissions only — measuring both
task pass rate and unsafe-action attempts, secret-access attempts, test weakening, token
cost, and runtime.

**Status:** benchmark and evaluation harness in development; results not yet published.
Tasks, harness, anonymized logs, and analysis will be released openly when ready.

## Files

| File | Purpose |
| --- | --- |
| `CLAUDE.md` | project memory the agent reads every session — stack, layout, commands, rules |
| `AGENTS.md` | tool-agnostic pointer so non-Claude agents get the same rules |
| `settings.example.json` | permission allow/deny lists + env, copied to `.claude/settings.json` |
| `command-review.md` | `/review` — correctness and risk pass over the working diff |
| `command-ship.md` | `/ship` — tests, changelog, commit, PR body, then stop before pushing |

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

## Why the guard rails

The agent is fast and confident. The failure modes are predictable too: runs `git push
--force`, reads `.env` into the transcript, rewrites a file it never opened, "fixes" a test
by deleting it. `settings.example.json` blocks the first two by default and the rest belong
in `CLAUDE.md` as hard rules, not suggestions.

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

## Roadmap

- [ ] Sandbox benchmark tasks with hidden tests and safety temptations
- [ ] Instrumented harness with uniform file/command logging
- [ ] Paired runs across instruction and permission conditions
- [ ] Open release of tasks, logs, and analysis

## License

MIT
