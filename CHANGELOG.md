# Changelog

## Unreleased

- This repository now holds the orchestrator together with carry-on. The orchestrator moved here
  from `skills/orchestrator` in the carry-on repository, with its history (its first commit there
  was on 11/20/2026). carry-on is copied in from its own repository by `tools/sync_carry_on.py`,
  pinned in `carry-on.lock.json`; a test fails if the copy is edited here.
- The earlier, separate orchestrator that used this name on GitHub was renamed to
  `orchestrator-original` and is not part of this repository.
