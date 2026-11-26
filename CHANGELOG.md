# Changelog

## Unreleased

- orchestrator: `measure_ready.py check` now reads a READY note whose `Worktree fingerprint:` line
  holds `worktree-hash`'s whole output (`worktree-hash <sha> files=<n> head=<commit>`), not only the
  bare hash. Before, that line was reported as SKIP ("no fingerprint line"), so the worktree check
  silently did not run; on 11/25/2026 two of three READY notes (7s, 7u) were skipped this way and the
  coordinator measured them by hand. `references/ready-note.md` now asks for the hash alone and says
  the whole line is also accepted. Two tests cover it, and both fail against the old pattern.

- orchestrator: hand-off limits are counted from each session's **takeover baseline** (the user's
  decision, 11/25/2026): its first `get_usage` reading after it has read what its brief or run-state
  file says to read first, and before its first change. A side session records it in its READY note
  and hands off past baseline + `successor_after_takeover_tokens` (250,000), or mid-row past the
  absolute `successor_hard_ceiling_tokens` (now 650,000, was 400,000), whichever comes first. The
  coordinator records it in its run-state file and has its own keys,
  `coordinator_successor_after_takeover_tokens` (500,000) and
  `coordinator_successor_hard_ceiling_tokens` (850,000), which never fall back to the side-session
  keys. The brief's Context line and the READY note's Context line carry the baseline; step 0 names a
  deprecated `successor_at_context_tokens`, still read as the after-takeover figure. A coordinator,
  fresh or resuming, reads `references/` files only when a step first needs them. Revisit asks whether
  the coordinator thresholds held and what a coordinator reply cost above 250,000 tokens. Before,
  fresh coordinators spent 184,000 to 208,000 tokens taking over, so the 250,000 trigger left 40,000 to
  65,000 tokens of work each, and one review round needed seven coordinator sessions. Both READMEs
  have a new section, "When sessions hand off", with the limits and keys.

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
