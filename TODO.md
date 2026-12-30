# TODO

The source of truth for what's left. Read first every session; update in place.

**Format contract** (`tools/todo_archive.py` depends on it): top-level items are
`- [ ]` / `- [x]` lines directly under `## Open work`; `###` sub-headings may
group them; closed items are moved to `docs/TODO_archive.md` by the tool, which
leaves a one-line stub under `## Done`. An open item can be stale — reproduce the
symptom and re-measure the stated cause before acting on it.

**Item IDs** (`tools/todo_ids.py`, checked by `tests/test_todo_ids.py`): each
item line starts `- [ ] **T-12. Title.**`. An ID is never reused or renumbered,
and the `## Done` stub keeps it. `python tools/todo_ids.py --next` gives the next
free one; `--assign` numbers items that have none (the check is off until a repo's
first ID). Sub-steps are cited as
"T-12 step 3". `Owner runs:` lines take no ID.

**By-hand actions** only the owner can do (a command a session's permissions
block, a settings change) go under `### Waiting on the owner`, the last group in
`## Open work`, one line each, so they can be collated across repos with
`grep -n '^- \[ \] \*\*Owner runs:'` (anchored, so this example doesn't match):
``- [ ] **Owner runs:** `<command or action>` — why · confirm: `<check>` · urgency · since YYYY-MM-DD``
The SessionStart hook lists the open ones; run each `confirm:` check and tick
the lines that pass.

## Open work

Items T-4 to T-6 run in order. The design they follow is `docs/SPEC_record.md`.

- [ ] **T-4. Finish switching the register over.** `edmonton-nonprofit-map`'s pointer stub merged 2026-12-29 (its PR #49), and so did the template's stub PR (#172). Left: turn this repo's own `docs/DATA_ISSUES.md` into a pointer, by taking the template's version in the next `copier update`.
- [ ] **T-5. Migrate the other projects:** Alberta FIR across its 4 projects, then the rest, with `edmonton-tax-viz` last. Each gets the T-3 count check and its own pointer stub. Tell each project to keep its own side of `docs/DATA_ISSUES.md` in a `copier update` until its rows are issues: taking the template's side deletes them. A private repo's rows go to `data-issues-data`. Nothing is sent to a publisher until every project's rows are in and ranked (`docs/SPEC_record.md` §5).
- [ ] **T-6. Migrate the data requests, after all defects.** First is `edmonton-tax-viz`'s parcel-boundary request, then A1–A9 in its `docs/SPEC_cost_gaps.md` §4. That session was told to hold: it sends and repoints nothing until then. Two checks before the parcel request can be sent: a source for the November 2021 move to AltaLIS, and whether the licence allows derived output on a public map.
- [ ] **T-8. Switch on the private-data check** before the first private content goes into `data-issues-data`. Steps: `docs/COPIER.md` §"Keep private data out of a public repo". Once on, a machine without the private clone can't push. It doesn't read issue text, so the intake method in T-3 needs its own check on what goes in a public issue.
- [ ] **T-9. File the last of the items that arrived in December 2026.** Done 2026-12-30, with Peter's approval: three defects from `edmonton-open-data-landscape` (#19 to #21) and one data request in `data-issues-data`. Left: five more defects from that project, drafted in `data/processed/intake/single/` (git-ignored; two are `.txt`, because the citation check reads local `.md` files and they cite another repo's handoff), each needing Peter's OK: `bcen-sjmi`, `hygp-5fnr`, nine empty datasets, `dg7f-ubac` and `7fus-qa4r`. `src/create_issues.py` can't file them (T-10), so create their `source:` labels and the issues by hand. Then add them to `docs/MIGRATION.md`, send all the numbers to `open-data-scape-main` and the last two to `open-data-scape-labels` as well, and ask `open-data-scape-main` for its pointer stub.
- [ ] **T-10. Settle how a single new item is filed.** `src/create_issues.py` only takes a project's whole register at one commit, so it can't file a request, or a defect found after a project has switched to a pointer stub.

### Waiting on the owner

## Done

Closed items moved out of `## Open work` live in **`docs/TODO_archive.md`** — one line each below, reasoning there.

- [x] **T-3. Migrate `edmonton-nonprofit-map`.** — DONE 2026-12-29 · `docs/TODO_archive.md`

- [x] **T-2. Create the label set in both repos.** — DONE 2026-12-23 · `docs/TODO_archive.md`

- [x] **T-1. Settle the session-start issue filter.** — DONE 2026-12-23 · `docs/TODO_archive.md`

- [x] **T-7. Take the template update** — archived 2026-12-22 · `docs/TODO_archive.md`
