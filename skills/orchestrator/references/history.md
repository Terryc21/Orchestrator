# Why the rules are as they are

Evidence behind the rules in `../SKILL.md`, from the runs that produced them. SKILL.md keeps a
one-line reason beside each rule; the full account is here. Not read during a run.

## The resume exception (11/23/2026)

*Why:* every coordinator handoff stalled at "please type /orchestrator" until the user noticed, while
side sessions waited, though step 0a's resume adds no new consent: the earlier yes already covers
the inherited rows. The user chose reading the files over dropping the flag, injecting the skill
through a hook, or starting the successor's brief with the command (11/23/2026).

## When to use it (cost rules R1, R2)

*Why:* the 11/15-18/2026 cost measurement tied spend to how many long sessions ran at once
and how large each one grew (cost rules R1 and R2, adopted 11/20/2026).

## Reference files on demand

*Why on demand:* everything a coordinator reads before its first change is part of its takeover
baseline, and fresh coordinators measured 183,847 to 208,249 tokens there (11/23-25/2026); a file a
step never reaches costs on every reply for the rest of the session (cost rule R2).

## A queued row's card waits for room (11/25/2026)

*Why:* on 11/25/2026 a card proposed while three rows ran
  was clicked before any finished, and four ran against a cap of three.

## Starts the app refuses (11/20-22/2026)

*Why:* on 11/20/2026 two starts the user approved inside a notification-driven turn were refused and
became cards; that night the coordinator started two builders early, five against a cap of three,
because it could not start them later; on 11/22/2026 two successors waited all night as cards while
away mode's standing permission promised a start.

## How questions reach the user (11/20-21/2026)

*Why:* in the second run (11/20 to 11/21/2026) a side session's send question sat open for hours while
the coordinator listed it only as "your click there, whenever you like", and the user found it. Links
and cards mixed into long replies hid what needed the user and where, and every answer meant leaving
the coordinator's session and finding the way back. The user chose "everything here" after comparing it
with a top block plus split view, and with relaying questions while sends stayed in the side sessions;
the user then added the "Discuss in <session>" option, keeping the send click in the coordinator.

## A side session with an open question (11/21/2026)

*Why:* in the same run a "superseded, don't send" message never reached a side session while its send
question was open; the user answered the stale question and the side session sent a duplicate (it
failed harmlessly). The user approved this rule on 11/21/2026.

## When a card is lost (11/23/2026)

*Why:* on 11/23/2026 four card sets were cancelled by incoming messages, each needing a re-ask later;
a batch of four questions meant one interruption dropped all four.

## The run-state file (11/20-23/2026)

*Why:* across five coordinator handoffs on 11/20-23/2026: a successor could not withdraw its
predecessor's successor card (a duplicate start waited one click away); a detached side session
could no longer find its coordinator through `linked: true` and had to be re-pointed by message; a
coordinator put a new READY path in its predecessor's folder, and live notes in older folders blocked
an archive; and a successor coordinator restated the whole step 0 for a set the user had already
approved.

## Batching small rows (11/25-26/2026)

*Why:* on 11/25/2026 three small ordinary rows each spent 183,000 to 209,000 tokens taking over
   and 37,000 to 65,000 doing the work; one session for all three would have taken over once.

## Release scope direction (11/25/2026)

*Why:* on 11/25/2026 a row promoted into
  the release had its send held, and the user's answer to the scope question was "send".

## Stand the old session down (11/22/2026)

*Why:* on 11/22/2026 a resent decision woke a stopped session, which resumed editing while its
successor was being briefed on the same worktree; the successor caught it only by the fingerprint.

## Hand-off limits (11/15-25/2026)

*Why tokens, not a percent:* the retired `successor_at_context_pct` (60) meant 600,000 tokens on a
1M window, a guess no run had measured. The 11/15-18/2026 measurement found 57% of re-read input
above 400,000 tokens; every reply costs more as a session grows (cost rule R2, adopted 11/20/2026),
which is why the ceilings stay absolute. *Why a baseline:* fresh coordinators measured 183,847 to
208,249 tokens right after taking over (three coordinators, 11/23-25/2026), so a 250,000 line counted
from zero left 40,000 to 65,000 tokens of work, and one review round needed seven sessions; the user
chose to count from the baseline on 11/25/2026. The coordinator's 850,000 ceiling leaves room to
write the handoff before auto-compaction at 97% of a 1,000,000-token window.

## Checks from earlier runs

Each of these happened in a real run of this skill (the first on 11/19-20/2026, later ones as dated); each
is a step above, listed here with its evidence.

| Check | Why |
|---|---|
| Times from file stamps, not note text | A note said it finished at 02:10; its file was stamped 02:01 |
| Status-cell length measured before writing | A ledger cell went over its 1600-character hard budget twice |
| Read code before stating a gate | The coordinator stated a gate from memory that the code contradicted |
| One line or none for "still waiting" turns | Lesson the run itself recorded; the notes read for this draft do not show the turns, so the cost is unmeasured |
| Follow-ups go to the session that has the context | It already holds the row's files, evidence and reasoning |
| Name your own stray processes before blaming another session | A side session read its own 73 orphaned test-runtime processes as another session's run; the coordinator found it |
| Every question asked in the coordinator's session; the coordinator sends reviews after the user's click there (second run) | A side session's send question sat open for hours while the coordinator reported it as "whenever you like"; each answer meant leaving the coordinator's session and finding the way back |
| Clear a side session's open question before messaging it (second run) | A "superseded, don't send" message never reached a side session while its send question was open; the user answered the stale question and the side session sent a duplicate (failed harmlessly) |
| A start in a turn the user did not start is a card, never an early start (11/20-22/2026) | Starts approved in notification-driven turns were refused; one coordinator started builders early, over the cap, to get around it; two successors waited all night as cards |
| A run-state file, and a short resume form of step 0 (11/20-23/2026) | Five coordinator handoffs lost the coordinator's own id, folder and cards: a predecessor's card could not be withdrawn, detached side sessions lost their coordinator, a READY path went to the wrong folder |
| Stand a session down before starting its successor (11/22/2026) | A queued message woke a stopped session, which resumed editing while its successor was being briefed on the same worktree |
| One card per gating decision; nothing asked lives only on a card (11/22-23/2026) | Typed messages cancelled four card sets of up to four questions each; a typed "send it" could not authorize a send, so a second card was needed |
| A row's file set is checked again at each wake, not only when rows are chosen (11/23/2026) | One side session edited a test outside its files (11/21) and another added a file its brief allowed (11/21); neither collided, but only the side sessions themselves checked, and step 5 compared a worktree with its own note, not with its brief |
| The coordinator offers the sibling scan when a fix becomes final (11/22/2026) | Three fixes landed and no session offered bug-echo: the side sessions could not ask, and no step owned it. The user had to ask; the scan then found 2 bugs and about 40 watch sites |
