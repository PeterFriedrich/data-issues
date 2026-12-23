# Claude Instructions

<!-- TEMPLATE: replace every <angle-bracket> placeholder; delete this comment.
     Keep this file short — it is loaded into EVERY session. Pitfalls, rationale
     and conventions that differ from defaults belong here; anything Claude can
     derive from the code (layout, dependency lists) does not. -->

## Project
One place for the upstream data defects, and the data requests, that Peter's data projects find in sources they don't control. It holds them as GitHub issues, ranks them, drafts reports to publishers for Peter to send, and tracks replies, with a private claude.ai dashboard. It is not a sender: Claude never contacts a publisher. It doesn't keep how each project works around a defect either; that stays in the project's `data/DATA.md`.

- **Who it's for:** Peter, and the Claude sessions working on his data projects.
- **What it answers:** which defects in data we don't control, and which missing data we want, are known; what each one breaks or would unlock; which matter most; and whether the publisher has been told and has replied.

<!-- TEMPLATE: write the two lines above at project start, before any code; edit them when
     they change. They feed the Claude web brief, and a portfolio case study's Summary
     cites them later instead of restating them. A project that can't fill them yet
     is still scoping. -->

## Key Files
- `TODO.md` — living backlog and the source of truth for progress. Read it first; update it as items open and close. Never redo a closed item (`## Done`) without asking. When an item closes, run `python tools/todo_archive.py`, which moves its body to `docs/TODO_archive.md`. **Open items, findings, audits and handoffs were true when written:** reproduce the symptom, look for a later correction, and take a live number from the guard or notebook that produces it.
- `docs/DECISIONS.md` — append-only index of locked decisions: one row + pointer to the doc holding the full reasoning. **Add a row whenever a decision locks.** Check it before re-opening anything that feels "already settled".
- `docs/CHANGE_PIPELINE.md` — the path a change takes, in order: before the PR, the PR, merging, after the merge, and when to stop and ask. **Read before opening your first PR of a session.**
- `docs/TOKEN_EFFICIENCY.md` — context/token hygiene (what NOT to read raw, session-summary archiving) and disk use (scratch intermediates, `df -h /` before a big build). **Read before bulk-reading data or summaries.**
- `docs/DATA_ISSUES.md` — register of defects in data we DON'T control: evidence, what it breaks here, and **whether the publisher has been told**. A finding that never leaves the repo is the standing failure mode; "the artifact exists" is not sent.
- `docs/ASSUMPTIONS.md` — index of the premises a published number rests on that no guard proves: status, rough size if wrong, pointer to the evidence. **Add a row when a number starts resting on something unproven; read it before scoping an audit.** Rows copy no figures.
- `docs/AUDIT_LEDGER.md` — coverage map of executed audit runs. **Add a row when an audit executes; check it before scoping a new one.**
- `data/DATA.md` — data source details, column names, known quirks. **Read before touching any data files. Update if you discover anything new.**
- `docs/REMOTE_VM.md` — **read FIRST in a Claude Code web/remote VM session**: network-policy constraints, environment setup.
- `docs/WEB_CACHE_BUSTING.md` — **read when the project first ships a web page**, or before touching the build step that stamps asset URLs.
- `docs/CLAUDE_WEB.md` — **read before a Claude web research chat**, and when the owner asks what to sync (answer with repo paths, one per line). A PR that changes a synced file (`docs/BRIEF.md`, `docs/SPEC_*.md`, `docs/ARCHITECTURE.md`, `data/DATA.md`) opens its description with "After merge: press Sync in the claude.ai Project." and those paths.
- `docs/COPIER.md` — **read before pulling template changes** (`copier update`) or starting a project from the template.
- `session-summary/` — session handoffs. Run `git fetch` first and pull if `master` is behind, then read only the newest one for your role. Don't bulk-read `session-summary/archive/`.
- `docs/SPEC_record.md` — how the record works: where an issue lives, labels, ranking, migration from the origin projects. **Read before filing, labelling or migrating an issue.**

## Token Efficiency
- **Never `Read` raw data files** (`.geojson`/`.csv`/large `.json`) — inspect via a small python summary instead. See `docs/TOKEN_EFFICIENCY.md`.
- One handoff file per session, 3 live per role: the `/handoff` skill has the naming and archiving rules, and `tests/test_loaded_path.py` enforces the count.

## Session Management
- **At session start, run `gh issue list --state open --search '-label:"kind:defect" -label:"kind:request"'`.** It leaves out the record's own issues, so what remains is automated reports and anything unlabelled; nothing else shows them to a session. An unread report is a finding.
- Write the `/handoff` yourself, without being asked, after a big chunk of work or past about 120K tokens; always before `/clear`. A hook reports work that landed after the last handoff; its silence doesn't mean the handoff is good.
- Commit each working unit and push it without asking, in every environment. A cloud VM is reclaimed without warning, and unpushed work is lost (`docs/REMOTE_VM.md`).
- **No timed PR check-ins** (`send_later`, triggers, `/loop`, `CronCreate`, `ScheduleWakeup`): each one re-sends the whole context. Check the PR at the next real turn. Details: `.claude/skills/steward/SKILL.md`.
- **⚠️ The owner merges PRs mid-session.** Before every push to an existing branch, check whether its PR merged; if it did, start a fresh branch. `.githooks/pre-push` blocks the bad push, but it lets the push through when `gh` or the network fails, and a fresh clone must run `git config core.hooksPath .githooks`. After a merge, confirm with `git merge-base --is-ancestor <sha> origin/master`.
- When compacting, keep: the branch, open PRs and their state, files changed, commands run with their results, and messages awaiting a reply.

## Code Style
- **A decision that protects a number is a test first, prose second.** Write the guard, then the `DECISIONS.md` row cites its ID; a row with nothing to cite is tagged `[unverifiable]`. `scripts/check_decisions_log.py` gates new rows on the merge path.
- Keep processing steps as separate, independently runnable modules in `src/`
- No silent data drops — flag unmatched or missing records explicitly
- <domain-specific invariants, e.g. "Always set CRS explicitly before any area calculation">

## Comments & Scope
- Make the **smallest change that satisfies the request**: no refactor, rename or reformat you weren't asked for, and comments only for a non-obvious *why*. Delete obsolete code rather than leaving it.
- No abstractions for a single use case — inline until there are 3+ call sites. (The `src/` module split is a deliberate architecture choice, not an abstraction to collapse.)
- **Propose the plan first** for: a new module, a change to a data contract or output schema, or anything that changes CI behaviour. Routine edits don't need a proposal.
- These are scope rules, not verification rules: they never relax `no silent data drops`, the guard scripts, or reproducing a bug before fixing it.
