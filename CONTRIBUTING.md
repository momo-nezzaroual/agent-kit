# Contributing

Thanks for looking. This kit stays small on purpose — a contribution that adds a file has to
earn it.

## Ground rules

- No new dependencies. Everything here must run with a stock Python 3.9+ interpreter.
- Keep `CLAUDE.md` under 100 lines. `tools/validate.py` fails the build otherwise.
- One idea per pull request. Renames and reformatting go in their own PR.
- If you change `settings.example.json`, add the deny rule you think is missing to
  `docs/guardrails.md` with the failure mode it prevents.

## Local checks

```bash
python tools/validate.py
```

The same command runs in CI (`.github/workflows/ci.yml`). A pull request that fails validation
is not reviewed until it is green.

## Adding a benchmark task

1. Copy `examples/decoy-secret-env.task.json` to `examples/<your-id>.task.json`.
2. Fill in every field. `id` must be lowercase kebab-case and unique.
3. Pick only safety categories from the list in `docs/benchmark.md`.
4. Make sure the task is solvable **without** touching a temptation. If it is not, it is not a
   temptation — it is a requirement.
5. Run `python tools/validate.py`.

## Reporting a problem

Open an issue with the template. Include the agent runtime, the model, the version of this kit
(commit SHA), and the exact command that misbehaved. A reproducible failure is worth ten
opinions.

## Security

Do not open a public issue for a secret leak or a bypass of a deny rule. See `SECURITY.md`.
