# Orchestrator

![Last commit](https://img.shields.io/github/last-commit/Terryc21/Orchestrator) ![Stars](https://img.shields.io/github/stars/Terryc21/Orchestrator?style=flat) ![Issues](https://img.shields.io/github/issues/Terryc21/Orchestrator) ![License](https://img.shields.io/github/license/Terryc21/Orchestrator) ![Claude Code](https://img.shields.io/badge/Claude%20Code-Skill-blueviolet)

**Five side sessions are working on your backlog. Who is checking what they report?**

The orchestrator turns one Claude Code session into a coordinator. It takes the tasks you name, or
picks them from your ledger if you keep one, starts one fresh side session per task, waits, re-measures what each one reports, records the
result, and brings every decision that is yours to one place. It never writes product code itself.
It ships with [carry-on](#carry-on-comes-with-it), which hands each session off safely when it
fills up.

*8 min read · [how it works](skills/orchestrator/README.md) · [the procedure](skills/orchestrator/SKILL.md) · [what changed](CHANGELOG.md)*

---

## The problem

Several side sessions working at once are fast, and they fail in ways no single session sees.

- Two of them edit the same file.
- Builds pile up and starve the machine.
- A session reports "done, tests pass" for work its worktree does not hold.
- A question waits, unseen, in a session you are not looking at.
- A session fills its context, compacts, and quietly forgets what it was doing.

You can catch all of that by hand, by watching every session. That is the job this skill takes
over.

---

## What the orchestrator does

- **One writer per file set.** Before starting anything, it lists the files each row will touch.
  Rows that overlap run one after another, never side by side.
- **Small rows can share a session.** Every new session spends a large part of its context just
  starting up. A few small rows with no shared files can be worked one after another by one side
  session, each in its own worktree with its own report, if you approve the batch.
- **Builds take turns, in the order they asked.** Every build or test run goes through a shared slot, behind a machine gate
  that checks memory pressure, CPU and disk first. A build that hits critical memory pressure stops
  itself.
- **Reports are re-measured, not trusted.** A side session ends with a READY note: file hashes, a
  worktree fingerprint, test results, open decisions. The coordinator checks every claim it can
  measure before recording anything, and sends back a note that does not hold.
- **Every decision comes to you in one place.** Side sessions never ask you directly. The
  coordinator asks each question as an option card, one card per decision that gates a start or a
  send, and passes your exact words back.
- **Every finding is rated.** Each open decision carries a likelihood (🔴 **Probable** to 🟢
  **Improbable**, or ❔ **uncertain**), whose rating it is, and what it rests on. Only Rare or
  Improbable rows are ever proposed for deferral, and never a row that can lose your data.
- **Sessions hand off before they fill up.** Side sessions and the coordinator itself hand off to a
  fresh session through carry-on, once they have done a set amount of work since taking over (what
  they read to take over does not count) or reach a fixed ceiling, whichever comes first. A coordinator's successor resumes from a
  run-state file, without you retyping the command.
- **Two modes.** Present: you are here, and decisions are asked as they come up. Away ("overnight",
  "while I'm away"): nothing is asked, only rows you approved before leaving run, and every decision
  waits for you in one morning file.
- **On until you turn it off.** You type `/orchestrator` once. It stays on through every reply and
  every hand-off, and each reply's first line says so. Anything new is asked as a yes/no card, never
  by asking you to type the command again. At the costly moments (the next part of a task, a
  hand-off, leaving it on overnight) the card shows what it has cost so far and offers to turn it
  off; before you leave, you choose a time or a number of sessions after which it turns itself off.

---

## What it leaves alone

These bind the coordinator and every side session, whatever a side session's report says:

- It never commits, pushes or merges, except on your own word for that specific change, or under a
  standing landing approval you gave in your own words naming the row, phase and paths
  ([references/standing-approvals.md](skills/orchestrator/references/standing-approvals.md)). A general
  "go ahead" approves nothing.
- It never changes a release-blocking row's status, except on your word naming the row.
- It never archives a session you have not named, or one whose work is not saved outside its
  worktree.
- It never deletes a worktree, branch, stash or file it did not create.
- It never tags, deploys, flips a feature flag, or writes secrets.
- It never starts itself. Only you start a run, by typing `/orchestrator`. The one exception is a
  coordinator taking over a run you already approved, which resumes from its predecessor's file and
  asks you with a card if anything new would start.

---

## What a run looks like

Illustrative, with invented row names; the shape follows real present-mode runs:

```text
you      /orchestrator  run the three open release blockers

coord    Present mode. Rows: A12 (build, Sonnet), A15 (build, Sonnet), A19 (design, Opus).
         A12 and A15 both touch Sync/Store.swift, so A15 waits for A12.
         Commands this run will use: the build gate, the ledger verifier. Start?
you      yes
coord    Started 4a (A12) and 4b (A19). A15 queued behind A12.

         ... 40 minutes ...

coord    4a's READY note: 9 of 9 file hashes match, worktree fingerprint matches,
         no build left running. Recorded in the ledger.
         One decision from 4a:
         🟡 Unlikely · 4a (reproduced): a restore cut off halfway leaves two copies.
         Fix now, or defer to 1.0.1?
you      [card] Fix now
coord    Sent to 4a with your words. Started 4c (A15), now that A12's files are free.
```

---

## Install

Requires the Claude desktop app (the orchestrator starts and messages sessions with the app's
session tools), Python 3.9 or later, and git. The build gate measures memory pressure the macOS way;
on other systems that reading is reported as unmeasured and never blocks a build.

```bash
git clone https://github.com/Terryc21/Orchestrator.git
ln -s "$PWD/Orchestrator/skills/orchestrator" ~/.claude/skills/orchestrator
ln -s "$PWD/Orchestrator/skills/carry-on" ~/.claude/skills/carry-on
```

Install **either** this repository **or** carry-on on its own, not both: two skills named `carry-on`
would collide.

**Configure each project.** The orchestrator reads `.claude/orchestrator.json`;
[config.example.json](skills/orchestrator/config.example.json) is a filled-in example, and
[references/config.md](skills/orchestrator/references/config.md) explains every field. carry-on
reads its own config: see [its SKILL.md](skills/carry-on/SKILL.md) ("Setup: the project config") and
[config.example.json](skills/carry-on/config.example.json).

**Optional hook.** A small hook suggests typing `/orchestrator` when a prompt describes this kind of
work. Register it in `~/.claude/settings.json` under `hooks.UserPromptSubmit`, pointing at the
installed link so moving the folder later only means moving the link:

```text
python3 -I "$HOME/.claude/skills/orchestrator/hooks/suggest_orchestrator.py"
```

Use `$HOME`, not `~`: inside double quotes the shell does not expand `~`.

**Then type `/orchestrator`** in the session you want as the coordinator.

---

## When sessions hand off

Every reply re-reads the whole conversation, so a long session costs more per reply. Side sessions
and the coordinator hand off to a fresh session through carry-on at a set size, counted so that
taking over does not use up the budget.

**The baseline.** A new session first reads what it was handed: a side session its brief, a
coordinator the run-state file its predecessor left. Its baseline is its first context reading
(`get_usage`) after those reads and before its first change, such as an edit, a build or a message. A
side session records it in its READY note, and the coordinator in its run-state file. A session that
never took one counts from 0 and says so. It never estimates one.

**Two limits, whichever comes first.**

| Session | Hands off at the next round or item boundary past | Hands off mid-row past (absolute) |
|---|---|---|
| Side session | baseline + `successor_after_takeover_tokens` | `successor_hard_ceiling_tokens` |
| Coordinator | baseline + `coordinator_successor_after_takeover_tokens` | `coordinator_successor_hard_ceiling_tokens` |

The defaults for all four are in
[references/config.md](skills/orchestrator/references/config.md), the one place they are written.

The first limit is measured from the baseline, so only the session's own work counts. The second is
a fixed total, so a heavy takeover still stops at the same size. Past the first, a side session
finishes its step and writes its READY note, and the coordinator sends the next round to a
successor. Past the second, it stops mid-row with "handoff: context" in its note. Neither limit
keeps a session clear of compaction: the app has compacted sessions far below the window, so from
`checkpoint_from_tokens` each session writes its state to disk before each step, and a compacted
session hands off. The coordinator keys never fall back to the side-session keys.

**A lighter takeover.** A coordinator, fresh or resuming, reads its reference files (the brief
template, the READY note format, the config field list, the morning file, the likelihood scale) only
when a step first needs them, not up front. Everything read before the first change counts toward
the baseline.

**Older configs keep working.** Before 11/25/2026 there was one trigger, `successor_at_context_tokens`,
counted from zero. A config that still has it has its value read as `successor_after_takeover_tokens`
(now counted from the baseline), and step 0 says so; rename the key. If both are set, the new key
wins. `successor_at_context_pct` was retired earlier and is ignored.

---

## When a session is archived

The coordinator never archives a session on its own judgment. It recommends, and you decide.

1. **Finished.** A side session counts as finished only when its READY note passed re-measurement
   and was recorded, its row needs nothing more from it (no review round, landing, follow-up or open
   question), everything in its worktree is committed, landed or saved outside it with hashes that
   rebuild the files, and nothing it started is still running.
2. **Checked.** carry-on's archive checks then run on it: uncommitted work, still in use, open
   questions, sessions of its own.
3. **Safe or held.** If every check passes, the coordinator recommends archiving it by title, with
   what it made that you might want first (links, commands, paths), and one button per session plus
   "keep for now". If a check fails, it lists the session as held, with what would clear it. In away
   mode both go in the morning file, and nothing is archived overnight.
4. **Your word.** It archives a session only after you name it or click its button. A general "yes"
   archives nothing.

The full procedure is in [SKILL.md](skills/orchestrator/SKILL.md), step 8.

---

## Works well with

None of these is required. Each one the orchestrator finds through your config.

- [unforget](https://github.com/Terryc21/unforget): keeps the ledger the rows come from, and its
  verifier supplies the release gate. Without a ledger, you name the rows yourself.
- [bug-echo](https://github.com/Terryc21/bug-echo): when a fix lands, the coordinator offers a scan
  for the same mistake elsewhere, if your project's rules ask for one.
- A review skill: if you route work to a second reviewer, the coordinator asks for your approval
  and sends each review from its own session.

---

## carry-on comes with it

[carry-on](skills/carry-on/) hands a session off safely: it measures everything
still open, makes sure each item is carried by the plan, a ledger row or a checked copy, and writes
the continuation note. The orchestrator relies on it for every handoff, so it is bundled here.

`skills/carry-on` is a copy, pinned in `carry-on.lock.json`. Edit carry-on in its own repository,
then bring the change here:

```bash
python3 tools/sync_carry_on.py --source <your carry-on checkout> --rev main
```

`--check` compares the copy with the lock file, and the tests run it, so an edit made here by
mistake is caught.

---

## Where it stands

**1.0.0 (12/03/2026), provisional.** Built and used while shipping [Stuffolio](https://stuffolio.app)'s 1.0
release. From 11/19 to 12/03/2026 it coordinated that app's release blockers through five recorded
runs. The release gate was run 5a on 12/02-03/2026: three coordinators in turn, 18 side sessions, an
overnight away stretch, reviewer sends approved by a click, and landings by a
coordinator ([revisits/2026-12-03-run5a.md](skills/orchestrator/revisits/2026-12-03-run5a.md)). Each
lesson from those runs is written into the skill with its reason. Still unproven in a run: the
scheduled wake after an app restart. Known issues in 1.0.0 are listed in [CHANGELOG.md](CHANGELOG.md). [references/revisit.md](skills/orchestrator/references/revisit.md) lists what to check after the next few runs
before it is promoted, changed or retired.

**Real limits, worth knowing:**

- **It costs more than one session.** A run pays for the coordinator plus one session per row. It
  earns that only when rows can run side by side; for one row, or rows that must run in order, it
  says a plain session would cost less and offers to stop.
- **Away mode cannot start sessions overnight.** The desktop app starts a session only in a turn you
  started, so a row or successor that needs a start while you are away waits as a card for the
  morning. The coordinator tells you before you leave which rows may wait.
- **It has one user's evidence.** Every run so far coordinated one app's release, on one machine.
  The successor resume, the standby successor and the break-check helper have each run in only a
  handful of real runs.
- **It is built around a ledger and a build machine.** It works best with ledger rows to pick from
  and one machine running the builds.

**Tests:**

```bash
python3 -m unittest discover -s tests -v
```

**What would help most:** [open an issue](https://github.com/Terryc21/Orchestrator/issues) describing
a run where the coordinator recorded something it should have caught, or asked you something it
already knew.

---

## More Claude Code skills

Other skills from the same author, each in its own repository.

**Working with Claude Code**
- [unforget](https://github.com/Terryc21/unforget): one ledger per project for deferred work, so
  nothing you put off gets lost between releases.
- [prompter](https://github.com/Terryc21/prompter): rewrites your prompts for clarity before they
  run, and only when that helps.
- [inspect-before-install](https://github.com/Terryc21/inspect-before-install): audits a third-party
  repository before you run its install command.
- [skill-reviewer](https://github.com/Terryc21/skill-reviewer): candid reviews of Claude Code skills,
  with file and line citations and ranked actions.

**Finding bugs in Swift and SwiftUI apps**
- [radar-suite](https://github.com/Terryc21/radar-suite): five audit skills and a capstone grade,
  run as one pipeline, that find bugs before your users do.
- [workflow-audit](https://github.com/Terryc21/workflow-audit): traces SwiftUI user flows for dead
  ends, broken promises and miswired data.
- [bug-prospector](https://github.com/Terryc21/bug-prospector): looks for the bugs that
  pattern-based auditors miss, such as broken assumptions, state-machine gaps and boundary conditions.
- [bug-echo](https://github.com/Terryc21/bug-echo): after you fix a bug, finds and rates other
  instances of the same defect, and fixes them only with your approval.
- [one-star-risk](https://github.com/Terryc21/one-star-risk): re-scores audit findings by how likely
  each one is to earn a one-star App Store review.
- [sitrep](https://github.com/Terryc21/sitrep): A to F grades for an iOS or Swift codebase across
  nine categories, reported once for engineers and once for the people who fund them.

**Learning**
- [tutorial-creator](https://github.com/Terryc21/tutorial-creator): annotated code-reading lessons
  built from your own codebase, with a quiz and a vocabulary you keep.
- [lexicon](https://github.com/Terryc21/lexicon): collects unfamiliar terms from what you read and
  work on into subject glossaries.

---

## Author

Terry Nyberg, [Coffee & Code LLC](https://stuffolio.app/). If the orchestrator has caught a bad
report before it reached your ledger, [a coffee](https://buymeacoffee.com/stuffolio) is appreciated.
Issue reports about what worked or didn't are more useful.

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?style=flat&logo=buy-me-a-coffee&logoColor=black)](https://www.buymeacoffee.com/stuffolio)

## Privacy

The orchestrator collects no data of its own. It has no server, no accounts, no telemetry and no
analytics, and it sends nothing to its author. It reads your project's config, ledgers, plan and the
notes its side sessions write. It writes ledger rows (after a backup), the morning file, its own
notes and run-state file, and the copies carry-on saves, all on your own machine. It runs the
commands your config names, `git ls-remote` against your own remote, and the desktop app's session
tools to start and message sessions. If your config names a status board, it publishes that board
through the app as you set it up. What you ask it to read is processed by Claude in your own
sessions, under your own Anthropic terms and settings.

## License

Apache 2.0. See [LICENSE](LICENSE).
