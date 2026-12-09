# Security policy

## Scope

This repository ships configuration and documentation, not a service. In scope:

- a deny rule that does not actually deny the command it claims to block
- a documented safeguard that the provided config does not implement
- any credential accidentally committed here

Out of scope:

- the behaviour of a specific agent runtime or model vendor
- damage caused by copying this config without reading it
- prompt-injection scenarios in third-party content the agent is pointed at

## Reporting

Open a private security advisory on this repository (Security → Report a vulnerability), or
email `momo1252lh@gmail.com` with `agent-kit security` in the subject. Expect an
acknowledgement within a few days.

Include the config file, the exact command or read that got through, and the runtime version.

## Handling

- Credentials: rotate first, then report. A rule covering a leaked key is worthless; a revoked
  key is not.
- Confirmed bypasses are fixed in the example config and called out in `CHANGELOG.md`.
- This project has no bug bounty.

## Supported versions

Only `main` is supported. There are no releases yet.
