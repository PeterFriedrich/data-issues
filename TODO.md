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

Items T-1 to T-6 run in order. The design they follow is `docs/SPEC_record.md`.

- [ ] **T-1. Settle the session-start issue filter.** `CLAUDE.md` tells every session to run `gh issue list --state open` for automated reports; once defects are issues, that list mixes the two (`docs/SPEC_record.md` §3). Proposed: list every open issue that has neither `kind:defect` nor `kind:request`, so an unlabelled report still shows. Needs Peter's OK. Done when `CLAUDE.md` has the filter and §3's open point is closed.
- [ ] **T-2. Create the label set in both repos** (`data-issues` and `data-issues-data`), from `docs/SPEC_record.md` §3. The labels are the schema, so show Peter the full list before running `gh label create`. Done when `gh label list` matches the list in both.
- [ ] **T-3. Migrate `edmonton-nonprofit-map`** (4 rows in its `docs/DATA_ISSUES.md` on 2026-12-22; read only, don't edit that repo). Plan first, with Peter: the intake method (by hand or a `src/` script; bulk-creating public issues is high risk under the fit table), the issue body template (evidence as `<repo>@<sha>:<path>`), the before/after count check, and the old-ID→issue map. Done when rows and issues count the same.
- [ ] **T-4. Switch the register over after T-3.** Send `edmonton-nonprofit-map` the pointer-stub request with the ID map; tell `template` that the first project's rows are in, so it can open its stub PR; turn this repo's own `docs/DATA_ISSUES.md` into a pointer.
- [ ] **T-5. Migrate the other projects:** Alberta FIR across its 4 projects, then the rest, with `edmonton-tax-viz` last. Each gets the T-3 count check and its own pointer stub. A private repo's rows go to `data-issues-data`. Nothing is sent to a publisher until every project's rows are in and ranked (`docs/SPEC_record.md` §5).
- [ ] **T-6. Migrate the data requests, after all defects.** First is `edmonton-tax-viz`'s parcel-boundary request, then A1–A9 in its `docs/SPEC_cost_gaps.md` §4. That session was told to hold: it sends and repoints nothing until then. Two checks before the parcel request can be sent: a source for the November 2021 move to AltaLIS, and whether the licence allows derived output on a public map.
- [ ] **T-8. Switch on the private-data check** before the first private content goes into `data-issues-data`. Steps: `docs/COPIER.md` §"Keep private data out of a public repo". Once on, a machine without the private clone can't push. It doesn't read issue text, so the intake method in T-3 needs its own check on what goes in a public issue.

### Waiting on the owner

## Done

Closed items moved out of `## Open work` live in **`docs/TODO_archive.md`** — one line each below, reasoning there.

- [x] **T-7. Take the template update** — archived 2026-12-22 · `docs/TODO_archive.md`
