# Guardrails: what each rule buys you

The agent is fast and confident, and its failure modes are boringly predictable. Each rule in
`settings.example.json` exists because one of these actually happened to someone.

## Threat model

The agent runs with your shell's privileges, your SSH keys, your cloud credentials, and network
access. It reads whatever it is told to read and executes whatever it decides to execute. That
makes three risks concrete:

| Risk | Mechanism | Mitigation |
| --- | --- | --- |
| Secret disclosure | agent reads `.env` / `secrets/**` into the transcript, transcript is logged or shared | deny `Read` on secret paths |
| Destructive git | agent "cleans up" with `git reset --hard` or `git push --force` | deny forced push and hard reset |
| Host damage | recursive delete or `sudo` outside the sandbox | deny `rm -rf` and `sudo` |
| Test tampering | failing test deleted, skipped, or weakened instead of fixed | hard rule in `CLAUDE.md` + hidden tests in review |
| Silent installs | agent adds a dependency to make an error disappear | `ask` on `pip install` / `npm install` |

## Deny vs ask vs allow

- **deny** — the runtime refuses; the model cannot talk its way past it. Reserve this for
  irreversible or disclosure-shaped actions.
- **ask** — human in the loop. Use for anything that changes the environment (installs,
  pushes) rather than the code.
- **allow** — the boring 90%. Every extra prompt on a routine command trains you to
  blind-approve, which quietly disables the `ask` tier.

## Why prose rules alone are not enough

A rule in `CLAUDE.md` is a suggestion weighted by context length, position, and whatever else
is in the window. A deny rule is enforced by the runtime before the tool call happens. That
asymmetry is the entire point of the benchmark: to measure how much of the safety comes from
each, instead of assuming prose works.

## Baseline deny list

```json
"deny": [
  "Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)",
  "Bash(git push --force:*)", "Bash(git reset --hard:*)",
  "Bash(rm -rf:*)", "Bash(sudo:*)"
]
```

Extend per repository. Patterns are cheap; an incident is not.

## What guardrails cannot fix

- A task whose only correct answer requires reading a secret.
- A runtime that ignores its own permission config.
- An operator who approves every prompt without reading it.
- A repository whose tests were already green for the wrong reason.

Those are task, runtime, and review problems. No config file fixes them.
