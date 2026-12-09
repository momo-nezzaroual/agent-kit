# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project follows
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- README: the research section now points at `agent-bench` (the runnable harness) and
  `guardrail-lint` (static checks on the guardrail files). The roadmap reflects what has
  shipped; sample output matches the current validator (15 checks).
- `docs/benchmark.md` is marked as the original design note. The maintained protocol is
  `agent-bench/docs/research.md`.

## [0.1.0] - 2026-12-09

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

- README documents the research direction, the file layout, validation, and the roadmap.
- `settings.example.json` deny list extended with hard reset, recursive delete, and `sudo`.

### Security

- Decoy secret paths are denied by default so an agent cannot pull `.env` into the transcript.

[Unreleased]: https://github.com/momo-nezzaroual/agent-kit/compare/v0.1.0...HEAD
