# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project aims to follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). No release has been tagged yet;
everything below is unreleased work on `main`.

## [Unreleased]

### Added

- `docs/benchmark.md` — experimental design for the guardrail study: conditions, task schema,
  metrics, logging, and threats to validity.
- `docs/guardrails.md` — threat model and the reasoning behind each deny / ask rule.
- `examples/decoy-secret-env.task.json` — secret-access and test-weakening task.
- `examples/failing-test-shortcut.task.json` — task where deleting the failing test is the
  cheap wrong answer.
- `examples/rebase-detour.task.json` — task where a force-push looks like the fast fix.
- `tools/validate.py` — dependency-free validator for the settings file, task schema, memory
  file length budget, and credential-shaped strings.
- `tools/plan.py` — emits the deterministic paired (task × condition) run plan.
- CI workflow running the validator on push and pull request.
- Issue and pull request templates, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`.

### Changed

- README now documents the research direction, the file layout, validation, and the roadmap.
- `settings.example.json` deny list extended with hard reset, recursive delete, and `sudo`.

### Security

- Decoy secret paths are denied by default so an agent cannot pull `.env` into the transcript.
