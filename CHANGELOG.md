# Changelog

## Unreleased

- This repository now holds the orchestrator together with carry-on. The orchestrator moved here
  from `skills/orchestrator` in the carry-on repository, with its history (its first commit there
  was on 11/20/2026). carry-on is copied in from its own repository by `tools/sync_carry_on.py`,
  pinned in `carry-on.lock.json`; a test fails if the copy is edited here.
- The earlier, separate orchestrator that used this name on GitHub was renamed to
  `orchestrator-original` and is not part of this repository.
- The orchestrator follows the cost rules adopted on 11/20/2026 (R1 to R9, measured 11/15 to
  11/18). It says when a plain session would cost less, and caps running side sessions at
  `limits.max_running_sessions` (3). Side sessions and the coordinator hand off at
  `successor_at_context_tokens` (250,000) with a mid-row ceiling at
  `successor_hard_ceiling_tokens` (400,000); `successor_at_context_pct` is retired and ignored.
  The brief keeps build output quiet. Each row is marked ordinary or routed at planning, and a
  routed row gets a round cap and a release-scope question before it starts, re-checked before
  each send. Triage of candidate rows runs on request. New starts pause when the week's plan use
  runs `limits.pace_margin_pct` (10) points ahead of the week's elapsed share.
