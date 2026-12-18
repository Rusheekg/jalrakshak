# AGENTS.md - JalRakshak

Read `docs/SPEC.md` first (source of truth) and `contract/API.md` with `contract/fixtures/`. The repo starts from a reviewed starter kit: build on it, do not rewrite it.
Deadline: submit by 6 PM IST Sun 20 Dec 2026 (hard close midnight). Work fast, decide yourself, do not stop to ask unless something is irreversible.

## Ponytail rule
The best code is code never written. Smallest complete version that demos the whole value. No feature, file or dependency outside the spec. Leave a one-line `# shortcut:` comment where you take one.

## Ownership
- Claude Code: `src/`, `tests/`, `template.yaml`, `policy.cedar`, `data/`, `contract/`, `README*`.
- Codex: `web/` only. Need a change elsewhere: write it in `docs/DECISIONS.md` and tell the user.

## Rules
- Python 3.12, standard library first. Extra packages only `boto3`, `cedarpy`.
- Frontend: one HTML file, vanilla JS, hand-drawn canvas chart, no framework, no build step; look and feel from `docs/STYLE.md`.
- Honesty: synthetic data always labelled; "possible hidden loss", never "leak confirmed"; tariff is an editable assumption; role switch is a demo; show `store` and `authz` labels truthfully; every number on screen comes from the API.
- Run `python3 -m unittest discover -s tests -v` before every commit. Small commits. No secrets (no `.aws/`, no keys) in the repo.
- Record non-obvious choices in `docs/DECISIONS.md`, one line each.

## Report format
After each phase: what is done, what is next, anything the user needs to know. Nothing else.
