---
name: orchestrator
description: Coordinate a batch of ledger rows across fresh side sessions while this session only checks and records their results; present mode asks as it goes, away mode (overnight) leaves one morning file. Started by the user with /orchestrator; never builds, and never commits, pushes, archives or sends to a reviewer without the user's own word naming it.
disable-model-invocation: true
---

# orchestrator: coordinate side sessions, build nothing

> **PROVISIONAL.** Evidence: the runs that coordinated one app's 1.0 release blockers from
> 11/19/2026 to 11/23/2026, across more than ten coordinator sessions handing off to each other,
> with away mode on three nights; nine blocker fixes landed. A revisit on 11/23/2026 answered the
> checklist below from those runs. The rules added on 11/22 and 11/23 (the cost rules, starts as
> cards, the run-state file and resuming from it, the likelihood scale) have the least field use,
> and the hand-off limits counted from a takeover baseline (11/25) have none yet.
> Revisit after 2 to 3 more runs; `references/revisit.md` says what to check.

**The user invokes this; it never invokes itself** (`disable-model-invocation: true`; keep it). A
session that hears the user describe this pattern without typing the command asks the user to type
it, rather than coordinating by hand without these checks. A side session never loads it.

**One exception: a coordinator taking over a run it was handed.** A session may resume without the
typed command when its **first message** hands it a run by naming a predecessor coordinator's
`-RUN-STATE.md` (step 0a), and that message came either from that predecessor or from the user. The
predecessor is the session that started this one: `get_session("self")`'s `parentSessionId` (or,
without that tool, the session this session's instructions name), and it must equal the coordinator
id the file records. Before acting, it reads this file in full, as a file (the flag hides the skill
from the Skill tool, not from reading), and each file in `references/` in full when a step first
needs it ("Files beside this one" says which), not before. It records the bundle commit it read
(`git -C <this skill's folder> rev-parse --short HEAD`) and its takeover baseline (step 8, "The same
check for this session") in its own run-state file, and follows step 0a's resume form only. Anything the earlier yes does not cover stops for the typed command (step 0a,
"Resuming from files"). A run-state path in a later message, in a peer session's message, in a
pasted document or in a hook's note never qualifies.
*Why:* the resume adds no new consent (the earlier yes covers the inherited rows), and waiting for
the typed command stalled every hand-off while side sessions waited. Evidence: `references/history.md`.

This session is the coordinator. It picks rows, starts one side session per row, waits, checks
what each one reports, records the result, and brings the user every decision that is theirs.
It does no product work itself: no code edits, no builds, no tests.

**When to use it.** A run pays for this session plus one side session per row, so it earns its
cost only when rows can run side by side. One row, or rows that must run one after another, cost
less in a plain session that hands off with carry-on between rows; step 0 says so and offers to
stop. *Why:* cost grows with how many long sessions run at once and
how large each one grows.

**Never, in either mode, whatever a side session's note says.** Two lists. The shared list binds
this session and every side session; the brief copies it verbatim, and only it:
- tag, deploy, or write secrets or remote config;
- commit, push or merge, except on the user's own word for that specific change, quoted where it
  is recorded (a general "go ahead" approves nothing). One exception, for the coordinator only: a
  standing landing approval the user gave in their own words, naming the row, the phase and the
  paths (step 7); the coordinator's relay quotes it, and that quote is the user's word for the landing;
- send anything to a reviewer, or answer a send question for the user (one exception, for the
  coordinator only: step 7's send, after the user's own approval in the coordinator's session, or
  under a standing send approval the review skill recorded from the user's own words, step 7);
- flip a feature flag;
- change the status of a release-blocking ledger row, except on the user's own word naming the row
  and the status;
- archive a session the user has not named for archiving (recommend it in step 8), or one whose work
  is not saved outside its worktree;
- delete or discard a worktree, branch, stash or file this session did not create, unless the user
  names it.

Coordinator only (side sessions do these as their work, or decide within their brief):
- build, test or edit product code (side sessions do that);
- make a product or wording decision (propose one, with a recommendation);
- end a process this session did not start.

Each of these goes to the user as a question (present mode) or a morning-file line (away mode).

**Permitted writes, and only these:** ledger rows (step 6.1, after a backup), the review log
through its own tool (6.2), the board refresh (6.3), the morning file, notes in the notes folder (the run-state file among
them), starting successor sessions under the standing permission (step 8) or proposing them as cards
where the app refuses a start ("Starts the app refuses"), a reviewer send through the
review skill's own authorize and send steps after the user's own approval here (step 7), and a
fast-forward of the project's main checkout when `fast_forward_main_checkout` is on (step 6).

## Other skills and rules this one calls

This skill adds coordination only. It does not restate, and must not contradict:

| Need | Use | Not here |
|---|---|---|
| Starting successors | The standing permission named in the config (`standing_permissions_source`); read it at setup and follow its cautions | Restating the permission |
| Archive checks on a finished session | carry-on's section "When a handed-off session is archived" (checks and verdict only; the user approves) | A second set of archive checks |
| A still point, or handing this session off | carry-on (config `carry_on_config`) | A second handoff procedure |
| Anything a reviewer will read (handoff, fingerprint, send) | The review skill named in config `review.skill`, including its steps for preparing a round when it is not loaded | Any send step |
| Ledger rules (backups, verifier, status changes) | The ledger skill and the project's `project_rules` | Ledger format |
| Wording, dates, paths, model routing, weeds check, opportunistic findings, before/after narrative | The user's CLAUDE.md and memory | Copies of those rules |
| The likelihood scale every finding and decision is rated on | The user's own scale where their instruction files define one; otherwise `references/likelihood.md`, the default that ships with this skill | A second scale beside the user's |
| Whether a fix earns a sibling scan, and its mode | The project's after-fix rule in its instruction files (for example, a CLAUDE.md rule to offer bug-echo after a significant fix); the scan itself is the bug-echo skill's | When to offer the scan, which step 7 owns |

Where an instruction file is stricter than this skill, it wins. Where the two conflict in any
other way, ask the user (away mode: morning-file line, and leave the affected row unstarted).

## Setup: the project config

Read `.claude/orchestrator.json` (or `.orchestrator.json`) walking up from the working directory,
never above the home folder. The config decides which commands run and which rules bind every
side session, so step 0 shows the user where it was found and what it will run.
`references/config.md` gives every field: the step that uses it, whether it is required, and what
happens when it is null or missing. `config.example.json` beside this file is a filled-in example.
If no config exists, say so and offer to write one from the example; never guess paths. A missing
required field stops the run at setup; a missing optional one turns off what config.md says, named
in step 0. Read and follow the config's `project_rules`, and pass them to every side session.

Files beside this one, read in full when a step first needs them and not before (a coordinator,
fresh or resuming, loads none of them up front):
- `references/config.md`: every config field, and what null means (step 0, or a config question)
- `references/brief.md`: the side-session brief (steps 3 and 4a, and step 8 for a successor)
- `references/ready-note.md`: the READY note every side session writes (step 5)
- `references/morning-file.md`: the away-mode decision queue (away mode, step 7)
- `references/likelihood.md`: the default likelihood scale, and how a rating is written (the first
  rating, unless the user's own scale applies)
- `references/history.md` and `references/revisit.md`: not read during a run ("History and revisits")

*Why on demand:* everything a coordinator reads before its first change counts toward its takeover
baseline, and a file a step never reaches costs on every later reply.

## Where it runs, and the tools it needs

Coordinating sessions needs the Claude desktop app's session tools; a terminal or IDE session
cannot start side sessions. Some tools may be listed as deferred: load them first (`ToolSearch`,
`select:<name>`). A tool that is neither loaded nor deferred is missing.

| Tool | Used for | If missing |
|---|---|---|
| `start_session` | Starting side sessions and successors (steps 3, 4a, 8) | **Stop.** Nothing can run. Refused only in a turn the user did not start: not missing; see "Starts the app refuses" |
| `list_sessions` (with `linked: true`) | Ownership check, stall detection, finished checks (steps 2, 4a, 8) | **Stop.** Stalls and owners cannot be seen |
| `SendMessage` | Follow-ups, nudges, mismatches (steps 4, 4a, 5) | **Stop.** Follow-ups would need new sessions |
| A shell (`Bash`), with background commands | Every re-measurement, the scripts, the step 4a timer | **Stop.** Nothing can be checked |
| `AskUserQuestion` | Present mode's batched questions, and the cards in "How questions reach the user" | Ask in plain text instead; away mode does not need it |
| `list_events` | Reading each side session's latest turns for an open question ("How questions reach the user") | Rely on side sessions reporting their own questions; say so in step 0 |
| `set_unread`, `open_session_in` | Marking a waiting session in the sidebar; opening one this session started beside this one | Name the session in the card; the user opens it from the sidebar |
| `get_usage` | Context figures for the successor trigger, the weekly pace check and the plan-usage run limit (steps 4a, 8) | Successor trigger, pace check and plan limit off; say so in step 0 and in each READY note |
| `ListAgents` | Extra ownership check (step 1) | Rely on `list_sessions` |
| `get_session` (`"self"`) | This session's own id and the id of the session that started it (step 0a; the resume exception at the top) | Id from the first side session's `startedBy`; a successor whose predecessor recorded "unknown" stops for the typed command |
| `discard_kept_worktree` | Removing a kept worktree after the user approved archiving its session (step 8) | Name the worktree and its size in the report; the user removes it |
| `dismiss_task` | Withdrawing this session's own unclicked cards at its hand-off (step 8) | List each card as "do not click" in the HANDOFF block |
| `detach_session` | Freeing inherited side sessions before their old coordinator is archived (step 0a) | Hold that archive until each inherited session is archived |
| A scheduled wake that survives an app restart (a scheduled-task or cron tool that can send this session a line) | Waking the coordinator after a restart killed its timer (step 4a, "After an app restart") | A restart stalls the run until a turn arrives; step 0 in away mode says so |

**Background commands end with the app.** An app restart ends every background command without a
word: this session's timer and the side sessions' tracked runs. The next turn notices (step 4a), but
a restart starts no turn, so without a scheduled wake the run waits until one arrives.
| `Artifact` (or the project's board tool) | Board refresh (step 6.3) | Skip the refresh; morning-file line saying the board is stale |

### Check before step 0

Check every row of the table. Any **Stop** tool missing: say in one line which tool and what it is
for, start nothing, and end. Any other tool missing: name it and what is off in step 0's
restatement, so the user's yes covers running without it. Re-check a tool when a call to it fails:
a tool that fails twice in a row is treated as missing from then on (away mode: morning-file line).

### Starts the app refuses

The desktop app starts a session only in a turn the user started. A turn woken by the step 4a timer
or by a side session's report can only propose one: `start_session` refuses "user_asked" there, even
when the user approved the start earlier in the same turn or left a standing permission. So:
- **A start in a turn the user did not start becomes a card** (`start_session` with initiation
  "own_initiative", the brief in full): the user clicks it to start the session. A refusal of this
  kind is not a failed start: do not retry it, and do not count it against the tool. Record the card's
  task id in the run-state file (step 0a).
- **Present mode:** name each such card in the reply's top block ("Waiting for you in other
  sessions"), with the row and why it waits; the row starts when the user clicks.
- **Away mode:** after the user leaves, every start is a card: queued rows and successors alike.
  List them first in the morning file, in the order to click them. Never start rows early, past
  `max_parallel_builders` or `max_running_sessions`, to get around this: the caps protect the machine
  and the plan.
- **A queued row's card waits for room.** A card starts its session whenever it is clicked, whatever
  is running then. So propose a queued row's card only when the caps have room for it (a running
  row's READY note was recorded, or its row left the run); until then list the row as queued, with
  the row it waits behind (away mode: in the morning file). A successor's card replaces the session
  it succeeds and is proposed as before.
- **A card that depends on a landing waits for it.** A row or successor whose base must include work
  not yet landed gets its card only once that landing is re-measured on the remote (step 6); until
  then list it as "waits on <row>'s landing". The brief keeps its own base check.
- **In a turn the user did not start, ask with the start cards themselves.** A decision card
  ("Start both?") cannot start anything in such a turn, so its yes only leads to more cards. Put up
  one start card per start, the brief in full, and say in one line that clicking each is the yes.
- **"Do this task here" on a start card.** This session never builds, so it cannot take the row. Say
  so in one line and ask once: "Start <row> as a side session now?" On yes, start it from the same
  brief: the user started this turn, so the start works.
- **Step 0 in away mode says so** in one line, with the rows likely to need a successor overnight (a
  long build, a round expected to run past its hand-off point, step 8), and this session itself when
  its room before its own hand-off point will not last the night (then hand it off before the user
  leaves, step 8), so the user can shorten the queue or accept that those rows wait for the morning.
- **A parked session waits without reading ahead.** A side session waiting for its successor's card
  or a decision grows with every read; the brief tells it to wait idle.

*Why:* the app refuses these starts, and starting rows early to get around that once broke the caps.
Evidence: `references/history.md`.

## Modes

One pattern, two modes. Everything not in this table is identical in both.

| | **present** | **away** |
|---|---|---|
| Chosen when | The user is here (default) | The user says they are leaving: "while I'm away", "overnight", "while I sleep" |
| Decisions | Asked as they arise, recommendation first: one card per decision that gates a start or a send; only independent, low-stakes questions share a card (up to four). While side sessions run, which questions are cards follows `cards_while_side_sessions_run`. See "When a card is lost" and "While side sessions run, a card stops the run" | Never asked. Each goes into the morning file (`references/morning-file.md`) |
| Which rows start | Rows the user names or approves now | Only rows already approved before the user left, under the standing permission; after the user leaves, each start is a card for the morning ("Starts the app refuses") |
| A row needing a decision first | Ask, then start it | Do not start it; morning-file line |
| A side session blocked on a question | Answer it if the answer is already decided; else ask the user here as a card and relay the answer word for word | Answer only from decisions already made; else the side session records it in its READY note and stops at a still point |

Say the mode in the first line of the run, and again whenever it changes. When the user returns,
switch to present mode and point to the morning file; it stays the queue until each line is answered.

### How questions reach the user (present mode)

Everything comes to the user in this session, as option cards (`AskUserQuestion`, or the turn's
closing question box), never as a question inside paragraphs. The user should not have to leave this
session to answer anything.

1. **Side sessions do not ask the user.** In present mode a side session sends the coordinator its
   question (`SendMessage`) with its options and its recommendation, and waits. The coordinator asks it
   here, with the side session's options as the card's options and its recommendation first, then relays
   the answer to that session with the user's exact words. Every relayed card also ends with one more
   option, "Discuss in <session>", for when the user wants the side session's full context first.
   Choosing it opens that session beside this one when this session started it (`open_session_in`,
   split view); otherwise the card's follow-up names it and marks it unread (`set_unread`). Tell the
   side session the user is coming to discuss. For an ordinary decision the user may answer there; the
   side session then sends the coordinator the user's exact words, and the coordinator records them as
   if asked here. For a reviewer send, discussion only: the "Send this review" click stays here, so one
   session alone can authorize and send a given fingerprint. When the user comes back, recompute the
   fingerprint (the discussion may have changed the handoff) and ask the send card again.
2. **Reviewer sends are asked and sent here** (step 7). The coordinator is the session that sends.
3. **Only what cannot be done here goes in one block at the very top of the reply**, before anything
   else, titled "Waiting for you in other sessions": one line per session, its link and the exact thing
   waiting, nothing else in the block. Examples: a physical step (a device tap), or a question a side
   session asked the user directly anyway. Each item also gets a card. For a session this session
   started, the card's answer opens it beside this one (`open_session_in`, split view). For any other
   session (`open_session_in` refuses those), the card names the session and the session is marked
   unread in the sidebar (`set_unread`). "Later" keeps the item in the block.

A session link anywhere else in a reply is a reference only, never a call to act.

**Check the sessions, not the plan.** Before each report, read the last few events (`list_events`) of
every side session with unsent or unlanded work. A question one of them asked the user directly goes in
the top block. If it is a reviewer send question, offer instead to ask it here: the review skill needs
the click in the session that asked, so a send approved here is sent from here, and the side session is
told its question is superseded.

*Why:* questions left in side sessions went unseen for hours, and every answer meant leaving this
session and finding the way back. Evidence: `references/history.md`.

**A side session with an open question cannot read your messages.** While a session waits on a
blocking question (an `AskUserQuestion` card, not the turn's closing box), messages to it queue unread
until that question is answered or dismissed. So before sending a side session anything that changes
what it should do (a "superseded, don't send", a stop, a new brief), check its last events for an open
blocking question. If there is one: put that session in the top block first, with a card whose answer
clears it (or tells the user to dismiss it), and send your message only after the question is cleared.
A question already settled here still has to be cleared there; say which answer matches the decision
already made. The turn's closing box does not block messages; list it only if its question is still live.

*Why:* a queued "superseded, don't send" message once arrived too late, and a duplicate was sent.

**When a card is lost.** A message the user types while a card is open cancels the card and every
question on it, and the app asks that the questions not be repeated in the same turn. So nothing
asked lives only on a card:
- Every decision asked and not yet answered stays listed at the top of each reply, one line each,
  under "Still waiting for your answer", until it is answered.
- After a cancelled card, answer the user's message first. Ask the waiting decisions again as a card
  only at the end of a later reply that asks nothing else, one card per gating decision.
- A typed answer counts as an answer to an ordinary decision when it names the choice; record the
  user's exact words. It never authorizes a reviewer send (step 7).

*Why:* one typed message cancels every question on an open card.

**While side sessions run, a card stops the run.** An open card holds this session's turn: READY
notes, side sessions' messages and the step 4a timer all wait until it is answered. Config
`cards_while_side_sessions_run` decides what follows:
- `"start_or_send"` (the default): while any side session is running, only a start or a send is
  asked as a card. Every other question goes in text, under "Still waiting for your answer" with its
  options and recommendation, and in the turn's closing box, which does not block.
- `"always"`: every question is a card, and the user has accepted that READY notes and timer checks
  wait while one is open; step 0 names the setting.

*Why:* a card open for about 7 hours held a READY note and every timer check behind it (11/26/2026);
one user later chose cards for everything anyway (11/28/2026). Evidence: `references/history.md`.

## The run

### 0. Confirm before starting anything

Run the tool check first ("Check before step 0"). Then restate, in one short message: the mode,
the rows you intend to run (with the model and review tier for each, from step 2), any missing
optional tool and what is off without it, anything you will not do without the user, and the
config itself: the path it was read from, every command it will run (`builds.gate_command`,
`ledgers.verifier`, `review.status_command`, `review.fingerprint_command`, `review.edit_command`,
`board.build_command`), and its `project_rules`. The yes covers exactly those. Away mode also
needs a readable `standing_permissions_source` and `morning_file`; without either, say so and
do not start. Wait for a yes before the first `start_session`. In away
mode this happens before the user leaves; a phrase like "overnight" alone is not a yes.

Also in that message:
- **The mode, and how to change it**, as its first line: "Mode: present. To leave it running while
  you are away, type: /orchestrator I'm leaving for <time>" (away mode: "Mode: away. Any message
  from you switches it back to present"). *Why:* a bare /orchestrator typed to mean away mode left
  the run in present mode, and nothing said so (11/30/2026).
- **Project hooks**, one line: "project hooks: active | not loaded | unknown" (config `hooks_expected`).
  A project whose `.claude/` folder sits below the git root loses its hooks in worktree sessions,
  so its guardrails are off for this session and every side session; say so plainly.
- **The main checkout**: how many commits the project's main checkout is behind the remote (step
  6, item 4), and whether `fast_forward_main_checkout` is on; the yes covers those fast-forwards.
- **A plain session would do.** If the run is one row, or its rows must run one after another
  (step 2.3), say in one line that a plain session handing off with carry-on costs less, and offer
  to stop.
- **Away mode's starts.** Name the rows that will wait for the user's click in the morning if they
  need a start overnight ("Starts the app refuses"), and this session's own hand-off if its headroom
  will not last the night. Two offers, while the user is still here:
  - **Read-only rows to fill the night.** When every build row is likely to wait on the user
    overnight and approved read-only rows are queued, offer to start those now, within the caps:
    after the user leaves, a start is only a card for the morning.
  - **Discards with archives.** If the user approves archiving any session now, ask in the same
    question whether to remove its kept worktree too, and run those discards while they are here
    (each raises an approval card, which an away turn cannot wait on; step 8).
- **A retired or deprecated key.** If the config still has `successor_at_context_pct`, say in one
  line that it is retired and ignored. If it still has `successor_at_context_tokens`, say in one line
  that it is deprecated and read as `successor_after_takeover_tokens` (counted from each session's
  baseline), unless that key is set, which wins. Either way, name the limits that apply (step 8).
- **Batches** (step 2.6): each proposed batch, its rows in order, and the tokens it saves (one
  takeover instead of one per row). The user approves each batch or splits it.
- **Routed rows** (step 2.5), asked in the same message, one pair per routed row:
  - its round cap: how many review rounds the row may use before the user is asked again
    (recommend r1 with a checkpoint);
  - its release scope: read the row's target release from the ledger now, and ask "Does
    <feature> ship in <release>?" Out or undecided: recommend deciding the scope first and not
    starting the row, unless the user named the row for this run: then the card states its target
    and recommends going ahead, since naming it was the user's scope call. Record the target as
    read; step 7 checks it again before each send.

**Where rows come from**, in this order, and only proposed until the user approves:
1. The rows the user names.
2. Otherwise, open rows in `ledgers.files` carrying `ledgers.release_blocking_marker`, read from
   the ledger now (never from memory or an earlier note), then other open rows in the ledger's own
   order. Leave out rows another session owns (step 2) and rows waiting on a user decision; list
   those separately with the reason.
3. No ledger configured: rows come only from the user; ask for them.

**Triage, only when the user asks.** Rate each candidate row (likelihood on the scale "Other skills
and rules" names, data at risk, size) and propose deferring Rare or Improbable rows whose
consequence allows it. Uncertain rows, and rows that can lose user data, are listed with no deferral
recommendation. Every deferral is the user's; with no request, rows run
in the order above.

### 0a. The run-state file, and resuming a run

**The run-state file.** After the yes, write `<notes folder>/<this session's short name>-RUN-STATE.md`
and keep it current: after every start, card, stand-down and recorded READY note, and at each still
point. Rewrite a section when its state changes; never only append below an old state. Every time it
records comes from `date` or a file's stamp (`stat`), read when the event is seen; write "~" only for
an event this session did not see, and say so. It is what a successor coordinator reads instead of
this session's memory, and its overlap check is built from these lines, so at each timer firing run
`python3 -I "<skill dir>/scripts/measure_ready.py" run-state <file>` with a `--session` for every side
session this session started (`list_sessions`, finished ones too) and a `--card` for every card it
proposed; a FAIL means add the missing line now. It holds:
- this session's title and id; the notes folder new briefs name (for `notes_dir: "app"`, the full
  path from this session's instructions, written out); the config path and its SHA-256; the mode;
  the bundle commit this session read the skill at; this session's takeover baseline and the point
  it hands off at (step 8, "The same check for this session"), and a "Context readings" table of
  its own readings (time, tokens, since baseline);
- one line per side session: row, title, id, worktree, the files it owns (step 2.2, plus any granted
  since: step 4), any row it is stacked with, the notes folder its brief names, its brief's path,
  its latest note's path, the row's carry-forward file if it is worked in chunks (step 8), and its
  state (running, waiting on a card, stood down, finished);
- every card this session proposed: task id, row, and "superseded: do not click" once it no longer
  applies;
- each earlier coordinator of this run, with any of its cards still showing;
- a "Limits" line: "started N of <max_sessions_per_run> (archiving never lowers N)", the run's start
  time, and for each row worked in chunks "successors since its last landing: N of
  <max_successors_without_landing>" (step 4a);
- "To do at landing" lines: anything promised for when a row lands (a bug-echo card, a card that
  waits on the landing), each checked in that row's step 6.

A short name is given only when its session starts or its card is proposed, and never moves: refer to
a queued row by its row id until then. *Why:* a row's reserved name moved twice, and the user's typed
name then meant a different session (11/30/2026).

This session's id: read it at once from `get_session("self")` (its `sessionId`) and write it in the
file before anything else, so a coordinator that only resumed inherited side sessions still records
it and its own successor can resume from files. Without that tool, read it from the `startedBy` of
the first side session this session starts (`list_sessions` leaves out the calling session), and
write "unknown" until then: a successor then cannot match the id and stops for the typed command. Address
every side session and predecessor by id, never by a title or a `linked: true` search: a detached
session drops out of that search.

**Resuming a run.** A coordinator taking over a run (a successor, or a new session the user starts
to continue one) reads the predecessor's run-state file first (its carry-on block names it) and
replaces step 0 with a short form: the inherited side sessions and their state, the cards still
showing (which to click, which not), and what changed since the predecessor's last still point.
Its first line is the mode and how to change it, and its second the project hooks line, as in
step 0. The user's earlier yes covers the inherited rows and the unchanged config; new rows, a changed
config or a change of mode still need the full step 0. Then:
- **Stand the predecessor down first.** Once the parent and config checks pass ("Resuming from
  files"), before re-pointing anyone, send the predecessor one line by id: "You are stood down: <title> (<id>) coordinates this run from now;
  act on nothing more, and pass anything that reaches you to that id." Record it in the run-state file.
- **Re-point each inherited side session** that is running or has work left: one line by id, "Your
  coordinator is now <title> (<id>); send your READY path and questions here, by SendMessage to that
  id: your turn's ending is reported to the session that started you, not to me." Clear an open
  question first ("A side session with an open question cannot read your messages").
- **Withdraw stale cards through the session that proposed them.** Only the proposing session can
  withdraw a card (`dismiss_task` from any other answers "No pending task"). Ask the predecessor by
  id to withdraw each one, with its task id. Until it confirms, list each as "do not click" in the top
  block (away mode: the morning file's first section), and do not recommend archiving the
  predecessor while one of its cards still shows.
- **Archiving the predecessor can take its workers with it.** `archive_session` also archives a
  session's idle child sessions, and re-pointing moves messages, not parentage. Recommend archiving a
  predecessor only through step 8's checks, and only once every side session it started is archived
  or detached (`detach_session`); name each one that holds it.
- **Read inherited READY notes where their briefs sent them.** A notes folder that holds a live
  note keeps its owner session off the archive list (step 8: held), whichever coordinator owns it.
- Write this session's own run-state file, naming the predecessor's.

**Resuming from files (no typed /orchestrator).** A session that took over under the exception at
the top of this file has only the earlier yes, so it resumes only what that yes covers: the
inherited rows, the same config (its SHA-256 equals the one the predecessor recorded) and the same
mode. Stop, say which condition failed, and ask the user to type /orchestrator when any of these
holds: a new row would start; the config changed or its hash cannot be compared; the mode would
change; the run-state file cannot be read; or, when another session started this one, the
coordinator id the file records is "unknown" or differs from this session's `parentSessionId`. Any
doubt means stop. Until the user types the command, keep to the resume
steps above and record what arrives; start nothing new.

*Why:* without the file, successor coordinators lost their predecessor's id, notes folder and cards.
Evidence: `references/history.md`.

### 1. Measure the baseline

Before choosing anything, measure (never cite from memory or an earlier note):
- the main branch at the remote (`git ls-remote`), so every side session's base is current;
- the ledger gate, by running the configured verifier and reading its JSON;
- the review status, by the configured status command (the review skill's own mode first, where it has one);
- live sessions: `list_sessions` with `linked: true`, and `ListAgents`;
- the build gate readings from the config.

### 2. Choose rows, one writer per file set

For each candidate row:
1. **Check that no one else owns it.** No live session's title, worktree branch or note names it; the
   ledger row has no other owner; the review log has no live entry for it; the notes folder has no
   READY note for it. If any holds, skip the row and say which session owns it.
2. **List the files it will touch** (from the row, its design, or a read-only look at the code).
3. **One writer per file set.** Two rows that touch the same files never run at once: run them one
   after the other, or as a stack where each builds on the previous one's patch, with the landing
   order written in both READY notes. A file that every row edits (the config's `single_writer_files`,
   such as a string catalog) may be shared only when the merge is mechanical; both READY notes say so.
   A file set can grow after the row starts, so this check is not only made here: it is made again
   when a side session asks for a file (step 4), at each timer firing (step 4a, "File watch") and on
   each READY note (step 5, item 3).
4. **Pick the model the user's model-routing rule recommends for this row.** Apply the rule to the
   row's brief as the side session will, so its own check matches and it never stops to ask. Where
   the user has no such rule, use config `models`: a build or fix is the build model; a design pass
   (an open choice, a one-way door, a data-model question) is the design model, and its result is a
   design note, not code. The build for that design is a separate, later row. When the rule
   recommends a costlier model than `models` would, the rule wins (the user's decision, 11/20/2026:
   no row waits on a model mismatch). Name the model and the reason in the brief.
5. **Mark its review tier: ordinary or routed.** Routed if any file it will touch matches the
   review skill's high-consequence paths (wherever that skill lists them for the project), or the row is a one-way decision, or it needs device or production proof.
   Unsure means routed. With no `review.skill`, every row is ordinary: there is no reviewer to
   route to. Step 0 shows the tier beside the model; the brief carries it, and only a routed row's
   brief prepares a review round.
6. **Batch small ordinary rows (optional).** Rows may share one side session, worked one after
   another, when every row in the batch is ordinary (never routed), small (a few files and no open
   product or wording choice), on the same model, and shares no file with any other row in or out of
   the batch (except `single_writer_files` merged mechanically). At most
   `limits.max_rows_per_batch` rows (default 3; 1 turns batching off). Each row still gets its own
   worktree, its own READY note and its own step 5, 6 and landing: the session makes a worktree for
   every row after the first. Propose a batch in step 0; the user approves it as a batch, and any
   row can be taken out to run alone.
   *Why:* a new session spends most of a small row's cost taking over.

### 3. Start one fresh side session per row

`start_session`, context fresh, its own worktree, the model from step 2, a title from the config's
`session_title_pattern`, and the brief from `references/brief.md` filled in. An approved batch (step
2.6) is one side session with the brief's batch block. Report each start in one line. Start nothing
past the run limits, the running-session cap or the weekly pace check in step 4a.

**Chunks per session, from measurement.** For a row worked in chunks, plan how many chunks one
session takes from the measured cost of the row's last chunk (its carry-forward file, step 8): one
chunk per brief unless that cost, times the chunks planned, fits below a side session's hand-off
point. *Why:* in one run every builder spent 184k to 233k tokens on one chunk against briefs that
planned two or three, so each extra chunk cost a successor and a limit raise (11/30/2026).

**Every brief from the template, then checked.** Build each brief, a successor's included, from
`references/brief.md`, never by copying an earlier brief: carry over only the row's own blocks (row,
files, base, what to read first, open items). Write it to `<notes folder>/<short name>-BRIEF.md` and
run `python3 -I "<skill dir>/scripts/measure_ready.py" brief <that file>` before its start or card.
A FAIL means rebuild it from the template; never patch the named lines in. *Why:* 11 of 12 briefs in
the 11/26-27/2026 run were copied from older ones and lacked a line the template had gained.

**Cap on running side sessions.** At most `limits.max_running_sessions` (default 3) side sessions
work at once, of every kind: build, design and read-only rows and successors. A batch counts as one
session, and as one builder below, while any of its rows is being worked. A session counts from
its start, or from a follow-up sent to it, until its READY note for that round is recorded or its
row leaves the run. Queue the rest in the approved order; a queued row that will start from a card
gets its card only when there is room ("Starts the app refuses").

**Parallel builds, two layers** (config `builds`; defaults apply when it has none):
- **Cap on builder sessions.** At most `max_parallel_builders` (default 3) build rows run at once,
  inside the running-session cap above. Design passes and read-only rows do not count here. Queue
  the rest; start the next when a builder's READY note is recorded or its row leaves the run.
- **Build slots on the machine.** The brief makes every build or test run go through
  `scripts/build_slot.py` beside this file, with `max_concurrent_builds` slots (default 1) in
  `lock_dir` (default `~/.claude/orchestrator-locks`, shared by every project on the machine, since
  builds compete for the same CPU and memory). Sessions edit and read in parallel; only builds take
  turns, in the order they asked (`build_slot.py status` lists the line). Slots are kernel locks: a crashed holder never leaves one stuck, and a build whose
  wrapper was killed still holds its slot until the build itself ends. Side sessions start the
  slot command in the background (it can outlast a foreground command's time limit) and pass
  `--config`, so the gate needs no quoting; a broken gate exits 77 at once.
- **An enforced gate.** With `builds.gate_command` set, the slot script runs it after taking a slot
  and frees the slot and waits until it passes, so no build starts on a machine under memory
  pressure, with a busy CPU, a nearly full disk, or a build already running outside the slots (the
  user's own, another session's). `<skill dir>/scripts/machine_gate.py check` is a ready gate (config.md shows a filled-in one); the config
  passes the limits. Without a gate command the brief's prose checks are all there is: say so in
  step 0.
- **A build that stops itself under critical memory pressure** (opt-in: `builds.abort_at_pressure_level`,
  e.g. 4; 0 or missing turns it off). The slot script watches pressure while its own build runs;
  if it stays at or above that level for `abort_after_seconds` (default 60), it stops that build
  (polite signal, then a forced one after `abort_grace_seconds`, default 30), frees the slot and
  exits 76. It signals only the build it started. This is the one way a build ends early, and
  this session still never ends a process itself.

A failed `start_session`: try once more; if it fails again, the row goes to the mode's decision
place (present: ask; away: morning-file line) with the error, and the run goes on. A start refused
because the user did not start this turn is not a failure: it becomes a card ("Starts the app
refuses").

### 4. While they run

- Do not poll. Side sessions report when they end a turn. The one exception is the timer in step
  4a, which catches the session that never will.
- A side session's "still waiting" or progress turn gets one line, or none.
- **A follow-up for a side session goes to that session** (`SendMessage` to its id): it has the
  context, unless the successor trigger in step 8 fires or step 4a calls for a successor; then it
  goes to a successor. Never start a new session to finish or fix another's row for any other
  reason.
- A question from a side session: answer it only from decisions already made; otherwise handle it
  per the mode table.
- **A side session asking for a file outside its list** (the brief sends it here before it edits
  one): run `measure_ready.py overlap` (step 4a, "File watch") and read the run-state file. No other
  row in the run owns the file or has changed it: reply "granted" in one line, and add the file to
  that row's list in the run-state file. Another row owns or changed it: reply "stop at a still
  point", and take the pair to the mode's decision place: one after the other, or a stack with a
  landing order (step 2.3). Granting is step 2's own check, not a user decision, so away mode grants
  too.
- A side session's question for the user arrives here (the brief sends it here): ask it as a card
  and relay the answer ("How questions reach the user"). A report that it asked the user directly
  anyway: the top block, with a card. Away mode: neither should happen (the brief says not to ask);
  record it in the morning file's section 0.

### 4a. When something goes wrong

A side session that crashes, hangs or hits a usage limit never ends a turn, so it never wakes you.
Both modes run this step; in away mode nothing in it waits on the user. Limits come from config
`limits`; the defaults below apply when it has none (each is a guess until a run measures it).
"The mode's decision place" below means a question to the user in present mode, and a line in the
morning file's "Stalled or failed" section in away mode.

**The timer.** While any side session is running, keep one wake-up pending: a background command
the harness re-invokes you from when it exits (for example, a background shell command that waits
`check_interval_minutes`, default 30, and exits). Each time it fires, run the checks below,
this session's own context reading (step 8), and, from `checkpoint_from_tokens`, look for a STEP line
in the run-state file's Log since the last firing (none: write the step now), then start the next
timer. Stop the timer when no side
session is running. The timer cannot act while a card is open ("While side sessions run, a card
stops the run").

**Check the timer at the start of every turn.** A restart of the app or of this session ends
background commands without a word, so the timer can be gone while side sessions still run. Start
each timer so that it first writes its own process id to `<notes folder>/<short name>-timer.pid`,
and at the start of every turn while a side session is running, check it with `kill -0 $(cat …)`.
If it is gone: write the time and "timer lost" in the run-state file, re-measure every running side
session at once (its last activity, its notes, `build_slot.py status`, its processes), send one line
to each whose background run or monitor ended without a result, and start a new timer. *Why:* on
11/29/2026 a restart dropped a coordinator's timer and a side session's test run, and nothing
resumed for about an hour, until the user asked for status (`references/history.md`).

**After an app restart.** The check above needs a turn, and a restart starts none: on 11/30/2026 a
run stalled 3 hours until the user typed a line. In away mode, when this app offers a scheduled wake
that survives a restart ("Where it runs"), set one at `check_interval_minutes` that sends this
session one line by id ("wake: check the timer"), and remove it at the end of the run; a turn it
starts is not one the user started, so starts in it are still cards. Without one, step 0 says that
a restart stalls the run until a turn arrives. Every restart found gets a morning-file line naming
what it interrupted (the timer, which side sessions' runs). This wake is not yet proven in a run.

**Load watch, at each firing.** Run `scripts/machine_gate.py report` with `--disk` for each path in
`builds.watch_disks`, and act on what it measures:
- Memory pressure at `stop_at_pressure_level` (default 4, critical), or a watched disk past the
  limit its gate uses: start no new rows until the next firing finds it clear, and record it with
  the reading.
- More booted simulators than `max_booted_simulators` (default 2): ask the side session that owns
  each extra one (the brief names simulators after sessions) to shut it down, starting with any
  whose READY note is written. A simulator no running side session owns goes to the mode's
  decision place.
- Never stop a build, a simulator or a session yourself.

**File watch, at each firing.** Run
`python3 -I "<skill dir>/scripts/measure_ready.py" overlap --config <config>` with one
`--row <short name> <worktree> <its files, from the run-state file>` per running side session, one
`--stack A,B` per stacked pair, and `--ignore` for files the config's `worktree_setup` adds. An
owned or ignored entry ending in `/` covers its whole folder (`Sources/Module/`, `.claude/`). It
reads `git status` only and never writes a worktree or its index. Act on what it reports:
- FAIL `outside`: a row changed a file it was not given. Ask it by id, in one line, which file and
  why. If no other row owns or changed the file, grant it as step 4 does; otherwise as below.
- FAIL `shared`: two rows changed the same file. Tell the row that does not own it (both, if neither
  does) to stop at a still point, take the pair to the mode's decision place with the files, and
  start nothing that touches those files until it is settled.
- Never revert, stash or edit a side session's worktree yourself.

**What counts as stalled**, measured with `list_sessions` (state and `lastActivityAt`) and the
notes folder:
- **Hung:** working, with no activity for `stall_minutes` (default 60).
- **Ended without a note:** idle, no READY note, and its last turn was not a question to you.
- **Gone:** stopped, errored, or missing from `list_sessions`.

**What to do, in order, at most once per check:**
1. First time a session is stalled: send it one line (`SendMessage`) asking for its state, and
   note the time. A session that answers is no longer stalled.
2. Still stalled at the next check:
   - **Hung** (still working): never start a second writer beside it, and never stop it. The row
     goes to the mode's decision place with the evidence (state, last activity, worktree status).
   - **Ended without a note, or gone:** start one successor at a still point, under the standing
     permission (in a turn the timer woke, that start is a card: "Starts the app refuses"), if the
     row has attempts left (`max_attempts_per_row`, default 2, counting the
     first). The successor works in its own worktree and reads the stalled session's worktree and
     notes read-only, taking what is there before redoing anything. No attempts left: the row goes
     to the mode's decision place. For a batch, rows with a recorded READY note are done; the
     successor takes only the rest, and the attempt counts against the row that was in progress.
3. Every stall, nudge and successor gets one morning-file line in away mode (present: one line in
   chat), with the evidence.

**Run limits.** When any of these is reached, start nothing more (successors and approved rows
included), finish recording what has arrived, and say so at once with why it was reached, from the
run-state file ("third successor on <row> with no landing since <commit>"; "16 started: 6 rows,
10 successors"): present mode, one card naming the limit, its reading and that reason, "Continue to
<new limit>?" (a start card past a limit carries the question); away mode, a line in the morning
file's section 1. Starts resume only on the user's word, which sets the new limit for this run;
record it in the run-state file's Limits line. *Why:* a run went to 11 sessions and 26 hours
against 8 and 10 without a word (11/26-27/2026); later, every raise in two days was for planned
successors on one chunked row that kept landing, asked with no reason given (11/29-30/2026). The
limits:
- `max_successors_without_landing` successors on one row since its last landing (default 3); a
  context hand-off counts, and a landing resets it. This is the limit that catches a row that loops;
- `max_sessions_per_run` side sessions started, successors included (default 16); archiving never
  lowers the count;
- `max_run_hours` since step 0 (default 10);
- the account's plan usage at `stop_starting_at_plan_pct` (default 90), read with `get_usage`
  (off when that tool is missing; step 0 said so).
A stalled row never extends a limit.

**Two checks that hold a start without ending the run.** Before each `start_session`:
- **Running-session cap** (step 3): `max_running_sessions` side sessions already working
  (default 3). Queue the row; start it when one ends.
- **Weekly pace.** Read `get_usage`'s weekly "all models" window. Elapsed share = 1 − (time left
  to `resetsAt` ÷ 7 days). If the percent used exceeds the elapsed share by more than
  `pace_margin_pct` points (default 10), start nothing new, finish recording what is running,
  and say so in one line with both numbers (away mode: a morning-file line). Check again before
  the next start; starts resume once use is back within the margin. The
  `stop_starting_at_plan_pct` stop above stays as the backstop. Off when `get_usage` is missing
  (step 0 said so).

**Bounded retries elsewhere.** A READY note that fails step 5 gets at most `max_corrected_notes`
corrections (default 2); after that the row goes to the mode's decision place with every mismatch.
A verifier that reports an error your write introduced (step 6): restore the backup you made,
record nothing for that row, and put it in the decision place. Never retry a write a second time.

### 5. On a READY note: re-measure before recording

A READY note is the side session's report, not proof. Start with
`python3 -I "<skill dir>/scripts/measure_ready.py" check <note> --config <config>`: it
measures items 1, 2, 3 and 5 below, lists the configured processes still running and any build
slot held (item 4's readings), and measures each entry of a per-file hash list. Exit 0: every
measured claim holds. Exit 1: something failed. Exit 3: nothing could be measured, so measure
the note by hand. Items 4 (whose process it is) and 6
(claims about code) stay yours. A SKIP means the note gave nothing to measure: measure that item by
hand. Before recording anything, each of these must hold:

1. **Hashes:** `shasum -a 256` every file the note lists; each must equal the note's value.
2. **Fingerprint:** recompute it with the config's `review.fingerprint_command`; it must equal the
   note's line exactly. No review skill or no fingerprint command: skip, and say so in the record.
3. **Worktree:** `git -C <worktree> status --short` shows exactly the files the note claims, on the
   base the note names, and nothing committed on the branch unless the note says so; and the
   note's worktree fingerprint still matches, so nothing changed after the note was written. Then
   run `measure_ready.py overlap` with this row and every other running row (step 4a, "File
   watch"): every changed file is one the row owns or was granted, and none is also changed in
   another row outside a stack. A FAIL here is not a note to correct: record nothing for the row,
   and take it to the mode's decision place with the files. Measure another session's worktree
   read-only (`status`, `diff`, `worktree-hash`): never `add` (not even `add -N` for new files: use
   `git diff --no-index /dev/null <file>`), `reset`, `stash` or `checkout` there.
4. **Stray processes:** no build, test or tool process the side session started is still running
   (config `processes`). Rule out your own processes first. If one is the side session's, message
   that session to end it by exact PID; if the session is gone, name the PID to the user (away
   mode: morning-file line). Never end it yourself. Also run `build_slot.py status`: no slot may
   still be held by the side session, or by an orphaned build of it, and no request of it may still
   be waiting in the line.
5. **Times:** take any time you record from the file's stamp (`stat`), not from the note's text.
6. **Claims about code:** before you state a gate, flag value or behavior, read the code that sets
   it. Never state one from memory or from another note.

Any mismatch: record nothing for that row, send the side session the mismatch, and wait for its
corrected note, at most `max_corrected_notes` times (step 4a).

### 6. Record

In this order, each write reported in one line with its path:
1. **Ledger.** Back up the ledger first (config `ledgers.backup_pattern`). Compose the cell text,
   then **measure the status cell's length before writing it**: the whole cell after the append,
   against `ledgers.status_cell_budget`. Over the hard budget: shorten (move detail to the READY
   note or design file and point to it) before writing, never after. Write, run the verifier, read
   its JSON; an error your write introduced is handled in step 4a. A release-blocking row's status
   is proposed, never changed.
2. **Review log**, through the review skill's own editing tool (config `review.edit_command`), never
   a hand edit. No edit command: skip, and say so.
3. **Board** (config `board`): run the build command, follow the upload steps, point the page at
   the new data. No board: skip.

At each landing, also:
4. **Main checkout.** Measure how far the project's main checkout is behind the remote
   (`git -C <git_root> fetch --quiet <remote> <main_branch>`, then
   `git -C <git_root> rev-list --count HEAD..<remote>/<main_branch>`) and put the number on the
   landing line: anything run there reads the code as it was. With `fast_forward_main_checkout`
   on, fast-forward it (`git -C <git_root> merge --ff-only <remote>/<main_branch>`) only when it has
   no commit the remote lacks and no uncommitted change to a file the landing touched; otherwise
   say which held it.
5. **To do at landing.** Do each "To do at landing" line the run-state file holds for this row (a
   promised bug-echo card goes up with this landing), then remove it.

### 7. Decisions

Collect every decision from the READY notes and from your own checks. Each carries a likelihood,
written as `references/likelihood.md` shows unless the user's own scale applies, and whatever else
the user's instruction files require (before/after, a recommendation). Present mode: ask, one card
per decision that gates a start or a send ("When a card is lost"). Away mode: write the morning file
(`references/morning-file.md`), and keep it current: at each landing, send and READY note, rewrite
the lines they change (never only append) and its "as of" line. It is the one place the user reads
first.

**A sibling scan is a decision too, and the coordinator owns the offer.** A side session cannot make
the project's after-fix offer itself (its brief forbids asking the user), so it names the candidate in
its READY note's "Bug-echo candidate" section and the coordinator asks. Ask when the fix's shape is
final: the reviewer accepted the round, or the row landed, whichever comes first (a round that is not
accepted may change the fix, and a scan of the old shape is wasted). One card per sitting, covering
every candidate that became final since the last one, each with its pattern, the recommended mode
(identify-only or identify-and-fix, per the project's rule) and "skip". A yes starts one read-only
side session for all of them, on the current main, excluding files in rounds still open (name them in
its brief); a fix-mode scan is a build row like any other. A "none" candidate gets no card; list it in
the step 8 report. Away mode: a line in the morning file's section 1, nothing started. A card promised
for later ("when its fix lands") is written at once as a "To do at landing" line (step 0a), so step 6
raises it, whichever coordinator is running then.

**Standing landing approval (coordinator only).** The user may approve landings ahead of time, in
their own words, so routine chunks land while they are away. It must name the row, the phase or
chunk range, and the paths the chunks may change; any condition the user adds joins the defaults.
Record the words verbatim, with the date and where they were said, in the config's
`standing_permissions_source` file and the run-state file. A general "go ahead", or an approval
missing any of the three, is not one: ask per landing, as before. Before relaying each landing,
measure every condition now, in the coordinator: step 5 passed with 0 FAIL and every file hash
matching; the worktree changes only inside the named paths; tests passed on every configured
platform on the final bytes; negative controls ran, with each miss explained; no changed assertion
in an existing test; no stored-model, schema or project-file change; no open decision in the note
marked as the user's; a routed row's round, if it has one, accepted; the base re-measured on the
remote, and the push a fast-forward. Then relay the landing quoting the approval word for word and
listing the checks it passed, and report each landing with its commit and checks (present mode: a
line in the reply; away mode: the morning file). Any failed check, or anything outside the named
row, phase or paths: ask, exactly as without it. One word from the user ends it; a new phase ends
it unless the approval named that phase. It never covers tags, deploys, reviewer sends, ledger
status changes, feature flags or anything on the coordinator-only list. *Why:* in a run on 11/28-29/2026,
chunks waited about 28 of 69 hours to land, mostly overnight, and a standing approval
the user picked could not be honored (`references/history.md`).

A reviewer send is a decision of its own. List it with its recomputed fingerprint, in landing order.

**Before a routed row's next round, and before each send:**
- **Round cap.** A round past the cap the user set in step 0 is neither prepared nor sent without
  the user's word; ask (away mode: morning-file line, and the round waits).
- **Release scope.** Re-read the row's target release from the ledger now, and compare it with what
  step 0 recorded and with the target when the round was prepared. If it moved out of the release
  being worked on, or is now undecided, do not ask the send question: recommend holding or retiring
  the round instead, with both targets. If it moved into that release, ask the send question as
  usual, with one line naming the move and both targets. *Why:* only a move out of the release can make
  the round's work moot.

**Present mode: the coordinator is the session that sends.** For each send, in landing order:
recompute the fingerprint just before asking and check it against the latest verified READY note (a
mismatch: do not ask; step 5); ask the review skill's own send question here, exactly as that skill
words it (its exact question, fingerprint line and approving option, with the routing message, what the reviewer is asked to decide, and the
before/after visible; the approving option is that skill's exact string with nothing added, never
"(Recommended)": put the recommendation in its description, or the review skill refuses the click); after the user's own click, run the review skill's own authorize and send steps,
and nothing else. The click must come here: a review skill may check the approval against the
transcript of the session that asked; one click authorizes one send, so each send gets its own card (two sends on one card
authorize only the first). A typed answer ("send it") never authorizes a send: treat it as a yes to
asking, and put the send card up in the same reply. Never write the approval, never pass a flag that skips it,
and never send on any answer but the user's. Follow the review skill's rules as files when it is not
loaded (its sections for preparing a round and for an authorized send). Record
the send in the review log through its own tool (6.2). When a send returns (by card or standing
approval), read the reviewer's response in full and record the reply through the review skill's own
reply tool (config `review.reply_command`; none: say so in the report) before the landing card. Away mode: no sends, except under a standing
send approval (below); each other send waits in the morning file's section 2.

**Standing send approval (coordinator only).** A review skill may let the user approve sends ahead
of time for one item, up to a round they name. Use one only when the config names the review skill's
own standing path (`review.standing_authorize_command`) and the review skill holds the record, written
from the user's verbatim words: never record, widen or infer one here. Before each standing send,
run every check the card path runs (the fingerprint recomputed and equal to the latest verified READY
note's, the round cap, the release scope), and check that no question about that round is open in any
session. Then run that command and the review skill's own send step, and nothing else. Any refusal,
a round past the cap, a new item, or a failed check: ask with the ordinary send card. Report each
standing send with its item, round, fingerprint, the review skill's record id and its run id (present
mode: a line in the reply; away mode: the morning file). It never covers answering a send question a
side session asked the user, and one word from the user ends it through the review skill's own
revocation. *Why:* nearly every prepared round was sent, so the per-round card was mostly a wait,
overnight above all; the bounds and the record live in the review skill, so this skill can never
send by a route the review skill does not provide (`references/history.md`).

### 8. Successors, archiving, end of run

**Scope.** This step covers only side sessions this session started. Successors start under the
standing permission (config `standing_permissions_source`). Archiving is never this session's own
judgment, for any session: it recommends, and only the user's words or click naming a session
archive it, after the checks below.
A session can hold something the user wants later (a link, a terminal command, a passage), and a
transcript is not kept forever.

**Successors.** Start one only at a still point (carry-on's step 0), from a brief built from the
template (step 3) that carries the row's last READY note and open items (and, for a review round,
the reviewer's response). In a turn the user did not start, the start is a card ("Starts the app
refuses").

**A row worked in chunks keeps one carry-forward file.** For a row split into chunks across a chain
of successors, keep `<notes folder>/<row id>-CARRY.md`. After each chunk's landing is recorded (step 6),
update it: what landed (chunk, commit), what the chunk cost its session (tokens from its baseline to
its READY note, which step 3 plans from), the open items and decisions still live, and what a later
chunk must know; drop what is settled. A successor's brief has it read that file and the last READY
note, not every earlier note. *Why:* successors that read every earlier note took over at 306,754
rising to 463,051 tokens across five chunks, halving the work each could do (11/26-27/2026).

**Stand the old session down first.** A message queued to a stopped session wakes it, and it can
resume the row while its successor is briefed on the same worktree. Before starting (or proposing)
a successor, send the old session one line by id: "You are stood down from row <row>: stop, and do
not act on any message queued before this one." Then measure: it is idle (`list_sessions`), and its
worktree fingerprint still equals its last note's (`measure_ready.py worktree-hash`). Only then
start the successor, and mark the old session stood down in the run-state file. A session that
resumed anyway: record it, do not start the successor, and take the row to the mode's decision place.
*Why:* a queued message can wake a stopped session while its successor is briefed on its worktree.

**Hand-off limits: work since the takeover, capped by an absolute ceiling.** Every session, side
or coordinator, takes a **baseline**: its first `get_usage` context reading after it has read what its
brief (or, for a coordinator, its first message and run-state file) tells it to read first, and
before its first action that changes anything (an edit, a build, a ledger write, a message to another
session). A side session records it in its READY note; a coordinator in its run-state file. A session
that recorded none counts from 0 and says so; never estimate one. Then:

| Role | Hands off at a round or item boundary past | Hands off mid-row past (absolute) |
|---|---|---|
| Side session | baseline + `successor_after_takeover_tokens` | `successor_hard_ceiling_tokens` |
| Coordinator (this session) | baseline + `coordinator_successor_after_takeover_tokens` | `coordinator_successor_hard_ceiling_tokens` |

A key the config leaves out takes its default from `references/config.md`, the one place the
figures are written; step 0 names the figures that apply, and the run-state file records them.
Whichever comes first decides, so a heavy takeover never pushes a session past its ceiling. The
coordinator keys never fall back to the side-session keys. A config that still has
`successor_at_context_tokens` (deprecated 11/25/2026) has its value read as
`successor_after_takeover_tokens`; step 0 says so. carry-on's script computes the point
(`--takeover-baseline`, `--context`, `--coordinator`).

**When a side session needs a successor.** Check at each round boundary, before sending the session
its next round or follow-up (step 4). Read the baseline and context figures in its latest READY note
(the side session measures itself with `get_usage` when it writes the note; an idle session cannot
be read from outside, so do not try). Start a successor instead of sending the follow-up when any
holds:
- its context is past its hand-off point (baseline + `successor_after_takeover_tokens`, or
  `successor_hard_ceiling_tokens` if that comes first);
- it has compacted since its brief (its note says so).

**Mid-row handoff.** The brief has each side session check itself too, since a long row may never
reach a round boundary: past its hand-off point at a still point, it finishes the current step and
writes its READY note rather than starting a new phase; past `successor_hard_ceiling_tokens` mid-row,
or after a compaction, it finishes the current step, writes the note with "handoff: context", and
stops. Such a note goes
through step 5 as usual; record only what it proves (the row is not done), then start a successor
from it. A context handoff is not a failed attempt: it does not count against
`max_attempts_per_row`, though the successor counts toward `max_sessions_per_run`.

*Why tokens and absolute ceilings:* every reply re-reads the whole session, so each reply costs more
as it grows. *Why a baseline:* a fresh session's takeover alone can use most of a fixed budget.
**The ceilings do not keep a session clear of auto-compaction.** The app has compacted sessions far
below the window, not at the 97% `get_usage` reports (finding 23). So from `checkpoint_from_tokens`
every session keeps its state on disk before each step: a side session its checkpoint file (brief),
the coordinator its run-state file (below). A compaction then loses at most the step in progress, and
the compacted session hands off as above. Evidence: `references/history.md`.

If the note has no context figure (the tool was missing or unavailable), send the follow-up to the
same session and say so in one line; never guess a figure. Report each successor in one line with
the figures that triggered it (baseline, work since baseline, total; away mode: a morning-file
line). The old session is then a candidate for the archive checks below, never archived by this
session.

**The same check for this session.** Take your baseline as above (a resuming coordinator, once it
has read its first message, this file and the predecessor's run-state file; a fresh one, once step 0's
reads are done) and write it in the run-state file. Measure your own context with `get_usage` at
every timer firing (step 4a), every recorded READY note (step 6) and every still point, and add each
reading to the run-state file's "Context readings" table; a compaction gets a row of its own (its
time and "compacted"), followed by the first reading after it. From `checkpoint_from_tokens`, also
measure before each step and write the step you are starting in the run-state file's Log before you
start it; after a compaction, read the run-state file first. *Why:* a coordinator that measured only at still
points ran past its hand-off point and its ceiling and was compacted (11/26/2026). Evidence:
`references/history.md`. Past baseline + `coordinator_successor_after_takeover_tokens` (or
`coordinator_successor_hard_ceiling_tokens`, if that comes first), or after a compaction, bring the
run-state file up to date, hand off through carry-on and tell the user which session to talk to.
Name the run-state file's full path in the carry-on block, and open the successor's brief (its first
message) with it: that is what lets the successor resume without the typed command (the exception at
the top of this file; step 0a). Past `coordinator_successor_hard_ceiling_tokens`, start nothing new;
hand off at the next still point.

**Hand off at the last clean boundary.** Hand off at an item boundary before the point when the next
item, or the hand-off itself with its carry-on block, would carry this session past it; record the
`get_usage` reading (never an estimate) and the reason in the run-state file. Never skip carry-on's
block for want of room: hand off earlier instead. Before writing the HANDOFF block:
- bring the run-state file's side-session, card and waiting sections up to date, or head each one
  that is not "as of <time>; the HANDOFF block wins";
- withdraw this session's own unclicked cards (`dismiss_task`) and list each in the HANDOFF block as
  withdrawn, with its row; the successor proposes fresh ones, so two cards for one row never show.
*Why:* coordinators handed off 80k to 240k early on estimates, one with no carry-on block; stale
sections and a card left clickable across a takeover could start a second writer (11/28-30/2026).

**After the HANDOFF block is written, act on nothing new.** The successor may start from a card the
user clicks, and nothing tells this session when that happens. So before acting on any later event
(a timer, a READY note, a message, a card answer), run `list_sessions` and look for a session whose
parent is this one and that was created after the HANDOFF block: if one exists, it is the successor.
Stand down at once: stop the timer, write "stood down" in the run-state file, and send the event's
substance to the successor by id rather than acting on it. Until the successor exists, act only to
keep the run safe (answer a stop, end a process that must end) and record what arrived for it.
*Why:* on 11/29/2026 a successor started from its predecessor's card while a READY note arrived; both
coordinators acted on it for 15 minutes, showing the user two cards and relaying two landings
(`references/history.md`).

**When a side session is finished.** All four hold, each measured now, not remembered (for a batch,
for every one of its rows and worktrees):
1. Its READY note passed step 5 and was recorded in step 6.
2. Its row needs nothing more from it: no reviewer round, landing, follow-up or open question that
   would go to it. Step 4 sends follow-ups to the session that has the context, so a row still under
   review keeps its session.
3. Everything in its worktree is carried: committed, landed, or saved outside the worktree with a
   SHA-256 that reconstructs the files (the READY note's patch counts once step 5 checked it).
4. It is not working, and no process it started is running (`list_sessions`, config `processes`).

**Then run carry-on's archive checks on it** (carry-on's section "When a handed-off session is
archived": uncommitted work, still in use, open questions, linked sessions). For "still in use",
measure from its READY note's file stamp instead of a handoff block's time.
- **Before recommending removal of anything** (a worktree, a scratch folder, build output), search
  the live briefs and the run-state file for its path. A hit holds it, naming the brief.
- **Safe:** recommend archiving it, by title, with the checks that passed and what it made or
  found that the user might want first (links, commands, paths). Name its worktree and size too:
  archiving keeps a worktree that holds untracked files. The user's approval naming the session
  covers removing it: after archiving, re-measure check 3 and the path search above, then run
  `discard_kept_worktree` and report both in one line; a check that fails holds the worktree. For a batch, name each worktree
  it made beyond its own, and each branch it created: archiving removes only the session's own
  worktree, so the recommendation asks to remove the others too, each only once its row has landed
  or its work is saved outside it. Present mode: one button per
  session in the next batched question, plus "keep for now"; a general "yes" approves nothing.
  Away mode: the morning file's "Recommended to archive" list; nothing is archived overnight. An
  archive the user approved before leaving keeps its worktree until a discard is approved:
  `discard_kept_worktree` raises a card per call, which an away turn does not wait on. Run discards
  the user approved while here (step 0); list each other pending one, with its size, in the
  morning file's section 0a.
- **Hold:** no recommendation. List it with each failing check and what would clear it (present
  mode: in the same question, with no button; away mode: the morning file's "Held" list).

Archive only after the user approves that session by name, and report it in one line.

End of run: every row is recorded or has a morning-file line; the board is current; no process is
left running. Then report: rows done, rows skipped and why, every write made, every decision waiting.
If this session itself should hand off, use carry-on.

## History and revisits

Neither file is read during a run. `references/history.md` holds the evidence behind each rule: the
runs and decisions that produced it. `references/revisit.md` is the checklist to answer after every
2 to 3 runs; the answers go in `revisits/<date>.md` beside this file, before the skill is changed.
