# Orchestrator

Two Claude Code skills that install together:

| Skill | What it does |
|---|---|
| [orchestrator](skills/orchestrator/README.md) | Coordinates a batch of ledger rows across fresh side sessions. The session you run it in only checks and records their results, and brings every decision that is yours to one place. |
| [carry-on](skills/carry-on/SKILL.md) | Hands a session off safely: measures what is still open, makes sure each item is carried somewhere checkable, and writes the continuation note. The orchestrator relies on it for every handoff. |

carry-on is also published on its own at [Terryc21/carry-on](https://github.com/Terryc21/carry-on).
The copy here comes from that repository (see "carry-on in this repository" below).

## Install

Install **either** this repository **or** carry-on's own, not both: two skills named `carry-on` would
collide.

- Want only the session handoff: install [carry-on](https://github.com/Terryc21/carry-on).
- Want the orchestrator: install this repository. It includes carry-on.

```bash
git clone https://github.com/Terryc21/Orchestrator.git
ln -s "$PWD/Orchestrator/skills/orchestrator" ~/.claude/skills/orchestrator
ln -s "$PWD/Orchestrator/skills/carry-on" ~/.claude/skills/carry-on
```

Then configure each project for both skills: carry-on's config (see carry-on's
[README](https://github.com/Terryc21/carry-on#configure-a-project)) and the orchestrator's
`.claude/orchestrator.json` (see [its README](skills/orchestrator/README.md)).

The optional hook that suggests typing `/orchestrator` is registered in `~/.claude/settings.json`.
Point it at the installed link rather than this folder, so moving the folder later only means moving
the link:

```
python3 -I "$HOME/.claude/skills/orchestrator/hooks/suggest_orchestrator.py"
```

Use `$HOME`, not `~`: inside double quotes the shell does not expand `~`.

Requirements: the Claude desktop app (the orchestrator uses its session tools), Python 3.9 or later,
and git.

## carry-on in this repository

`skills/carry-on` is a copy. Edit carry-on in [its own repository](https://github.com/Terryc21/carry-on),
then bring the change here:

```bash
python3 tools/sync_carry_on.py --source <your carry-on checkout> --rev main
```

The script replaces `skills/carry-on` with the skill as it is at that commit and records the commit
and a content hash in `carry-on.lock.json`. Commit both together. `--check` compares the copy with the
lock file and fails when they differ, so an edit made here by mistake is caught; the tests run it.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

`test_orchestrator_scripts.py` covers the orchestrator's scripts; `test_carry_on_sync.py` checks that
the carry-on copy matches its lock file. carry-on's own tests live in its repository.

## Licence

Apache 2.0. See [LICENSE](LICENSE).
