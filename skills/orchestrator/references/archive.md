# When a side session is finished, and archiving it

Read in full when the first side session finishes (SKILL.md step 8). This covers only side sessions
the coordinator started; archiving is never the coordinator's own judgment.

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
