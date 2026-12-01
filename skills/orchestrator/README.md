# orchestrator

A Claude Code skill for coordinating a batch of ledger rows across fresh side sessions. The session
you run it in becomes the coordinator: it picks rows, starts one side session per row, waits, checks
what each one reports, records the result, and brings you every decision that is yours. It does no
product work itself.

> **Provisional.** Built from the runs that coordinated one app's 1.0 release blockers (11/19 to
> 11/23/2026). [references/revisit.md](references/revisit.md) lists what to check after the next few runs before it
> is promoted, changed or retired.

## Why it exists

Several side sessions working at once are fast, and they fail in ways no single session sees. Two
of them edit the same file. Builds pile up and starve the machine. A session reports a result its
worktree does not hold. A question waits unseen in a session you are not looking at. The coordinator
exists to catch those: it re-measures every result before recording it, runs builds one at a time
through a shared slot, and keeps every decision in one place.

## Start it

Type `/orchestrator`. The skill sets `disable-model-invocation`, so Claude never starts it on its
own; `hooks/suggest_orchestrator.py` only suggests typing the command when your prompt describes this
pattern.

It needs the Claude desktop app's session tools (starting, listing and messaging sessions) and a
shell. The skill's "Where it runs" table lists each tool, what it is used for, and whether a missing
one stops the run or only turns a step off.

## Configure a project

Each project has a config at `.claude/orchestrator.json`. `config.example.json` is a filled-in
example, and `references/config.md` describes every field: which step uses it, whether it is
required, and what happens when it is missing. The config names the ledgers, the build gate, the
build-slot limits, the notes folder, the review skill (if any) and the rules every side session must
follow.

## When sessions hand off

Each session takes a **baseline**: its first context reading after it has read what it was handed
(a brief, or a run-state file) and before its first change. It hands off past the first of two
limits:

| Session | At a round or item boundary past | Mid-row past (absolute) |
|---|---|---|
| Side session | baseline + `successor_after_takeover_tokens` | `successor_hard_ceiling_tokens` |
| Coordinator | baseline + `coordinator_successor_after_takeover_tokens` | `coordinator_successor_hard_ceiling_tokens` |

The defaults for all four are in [references/config.md](references/config.md), the one place they
are written.

The coordinator loads the files in `references/` only when a step first needs them, so its baseline
stays small. A config that still has the older `successor_at_context_tokens` keeps working: its value
is read as `successor_after_takeover_tokens`, and step 0 says so. SKILL.md step 8 has the full rule.

## Two modes

- **Present** (the default): you are here. Decisions are asked as they come up.
- **Away** ("overnight", "while I'm away"): nothing is asked. Only rows you approved before leaving
  start, and every decision goes into one morning file (`references/morning-file.md`), the first
  thing you read when you return.

Say "I'm leaving for <time>" to switch to away mode, and "I'm back" to switch back; other messages
while you are away are acted on and leave it away. Orchestrator stays on until you turn it off, an
off-ramp you accept turns it off, or the limit you set before leaving is reached. Your progress
is saved; re-enter `/orchestrator` to pick it back up.

## How questions reach you (present mode)

Everything comes to you in the coordinator's session, as option cards. You should not have to leave
it to answer anything.

- **Side sessions do not ask you directly.** A side session that needs a decision sends the
  coordinator its question, options and recommendation; the coordinator asks you and passes your
  exact words back.
- **Discuss in <session>.** Every relayed card also offers to take you to that side session, for when
  you want its full context first. An ordinary decision can be answered there; the side session
  reports your exact words back.
- **Reviewer sends happen in the coordinator.** When a review skill is configured, the coordinator
  asks that skill's own send question here, with the request's fingerprint recomputed just before
  asking, and sends only after your own click. You can discuss a send in the side session, but the
  click is always here, so only one session can approve and send a given review.
- **Only what cannot be done here** (a step on a device, or a question a side session asked you
  directly anyway) appears in one "Waiting for you in other sessions" block at the top of a reply,
  each with a card. Session links anywhere else are references only.

## What it never does

These bind the coordinator and every side session, whatever a side session's note says:

- tag, deploy, or write secrets or remote config;
- commit, push or merge, except on your own word for that specific change (a general "go ahead"
  approves nothing);
- send anything to a reviewer, or answer a send question for you; the one exception is the
  coordinator's send after your own approval in its session;
- flip a feature flag;
- change the status of a release-blocking ledger row, except on your word naming the row and the
  status;
- archive a session you have not named, or one whose work is not saved outside its worktree;
- delete or discard a worktree, branch, stash or file it did not create, unless you name it.

The coordinator also never builds, tests or edits product code, never makes a product or wording
decision for you, and never ends a process it did not start.

## What is in this folder

| Path | What it is |
|---|---|
| `SKILL.md` | The procedure the coordinator follows, step by step |
| `references/brief.md` | The template for each side session's brief |
| `references/ready-note.md` | The report each side session writes when its row is done |
| `references/morning-file.md` | The away-mode decision file |
| `references/config.md` | Every config field |
| `references/likelihood.md` | The default likelihood scale, and how a rating is written |
| `references/history.md` | The evidence behind each rule (not read during a run) |
| `references/revisit.md` | The checklist to answer after every 2 to 3 runs (not read during a run) |
| `revisits/` | The dated answers to that checklist |
| `config.example.json` | A filled-in config |
| `scripts/build_slot.py` | Runs a build only when a slot is free and the machine gate passes; stops it under critical memory pressure |
| `scripts/machine_gate.py` | Checks memory pressure, CPU, disk space and competing processes before a build |
| `scripts/measure_ready.py` | Re-measures what a side session's report claims, fingerprints its worktree, checks running rows' file sets, and checks a brief against the template before it starts |
| `hooks/suggest_orchestrator.py` | Suggests typing `/orchestrator` when a prompt describes this pattern |

## Tests

The tests live outside this folder, in the repository's `tests` folder. From there:

```bash
python3 -m unittest -q test_orchestrator_scripts
```
