# How questions reach the user (present mode)

Read in full before the run's first question (SKILL.md, "How questions reach the user"). Away mode
asks nothing: each question goes into the morning file instead.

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
