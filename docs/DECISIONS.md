# Decisions Index

Append-only. **One ROW per locked decision** — when, what, why (including what
was rejected), and a pointer to where the argument lives in full. When a decision
locks, add a row; when one is superseded, strike it (`~~...~~`) or mark it
`SUPERSEDED <date>` in place and add the successor — don't delete history.

**What a row owes you:**

1. ⚠️ **EVERY ROW CARRIES A POINTER TO A DOC** — not only to code. Code moves;
   the argument has to live somewhere prose can hold it.
   `scripts/check_doc_citations.py` checks that every pointer resolves.
2. **The row is a self-contained summary** and may paraphrase the argument.
3. **The pointer is the authority.** When a row and its target disagree, the
   target wins and the row gets fixed.
4. **A row names the test that protects it**, or carries `[unverifiable]`.
   `scripts/check_decisions_log.py` enforces this on the merge gate (and that a
   superseded row is marked where it stands).

| When | Decision | Full reasoning |
|------|----------|----------------|
| 2026-12-18 | **Scope: continue.** One place for upstream data defects **and data requests** found by Peter's data projects. It's for Peter and the sessions on those projects; it answers what's known, what each item breaks or would unlock, what matters most, and whether the publisher has been told. Turned down: shrinking to triage only (leaves 0 SENT unsolved). [unverifiable] | `docs/SPEC_record.md` §1 |
| 2026-12-18 | **Claude drafts and Peter sends.** Drafts go in `data-issues-data`; Claude never contacts a publisher. [unverifiable] | `docs/SPEC_record.md` §2 |
| 2026-12-18 | **GitHub issues are the record, for now.** Defects from public repos are issues in `data-issues`; from private repos, issues in `data-issues-data`. Evidence stays in the origin repo, cited `<repo>@<sha>:<path>`. Labels: kind, status (`not-sent` `drafted` `sent` `acknowledged` `fixed` `wontfix`, plus `unverified`), `publisher:` `source:` `project:`, and the four ranking inputs. Dashboard: a private artifact rebuilt on demand, no cron. Turned down: a markdown/CSV register. [unverifiable] | `docs/SPEC_record.md` §3 |
| 2026-12-18 | **Defect ranking is an ordered sort:** confirmable, then breadth, then fixable, with effort as the tie-break; revisit after the first batch is sent. **Requests are a separate lane** ranked by the requesting project's judgement. Turned down: a weighted formula (nothing to tune it against yet). [unverifiable] | `docs/SPEC_record.md` §4 |
| 2026-12-18 | **Migration:** nonprofit-map, then FIR across its 4 projects, then the rest, with tax-viz last; requests after defects. Rows are imported as-is with `unverified`, re-checked in one ranking pass, and counted before and after. **Nothing is sent until every project's rows are in and ranked.** Each origin switches its `DATA_ISSUES.md` to a pointer stub as soon as its rows are in. [unverifiable] | `docs/SPEC_record.md` §5 |
| 2026-12-18 | **Boundary with `data/DATA.md`:** the defect, evidence, rank and status live here; each project's workaround stays in its own `data/DATA.md`, linking to the issue. Turned down: a shared per-dataset quirks file (would drift). [unverifiable] | `docs/SPEC_record.md` §1 |
| 2026-12-23 | **The session-start issue list excludes `kind:defect` and `kind:request`** (Peter), so automated reports aren't buried once defects are issues. Turned down: a label on automated reports, because a report filed without it would never be seen. [unverifiable] | `docs/SPEC_record.md` §3 |
| 2026-12-23 | **The label set is created: 21 fixed labels in both repos** (Peter), with GitHub's unused defaults deleted. `publisher:`, `source:` and `project:` labels are added as each project migrates; `source:` is the dataset ID, or a short series name where no stable ID exists; a private repo's `project:` label exists only in `data-issues-data`. Turned down: creating every project's labels up front. [unverifiable] | `docs/SPEC_record.md` §3 |
| 2026-12-23 | **Migrated issues are created by a script that checks the whole batch first** (Peter), because issue text in a public repo can't be recalled. The target repo follows from the origin repo's visibility (`test_private_origin_goes_to_the_private_repo`); public text naming a private repo is refused (`test_public_text_naming_a_private_repo_is_refused`); drafts must match the origin rows one to one (`test_missing_draft_is_refused`). Each issue's text is still written by hand. Turned down: creating them by hand, with about 60 more rows to come. | `docs/SPEC_record.md` §5 |
| 2026-12-29 | **Data requests are always private issues** (Peter), in `data-issues-data` whatever the origin repo's visibility, because a request says who Peter plans to contact and what they'll ask. Defects from public repos stay public. `create_issues.py` refuses a request bound for the public repo (`test_request_bound_for_the_public_repo_is_refused`). Turned down: routing requests by origin visibility, as defects are. | `docs/SPEC_record.md` §3 |
| 2026-12-29 | **New defects and requests are filed as they arrive** (Peter), once Peter has approved the text; existing rows still migrate project by project. Turned down: holding new items until their project migrates, because sessions already report them. [unverifiable] | `docs/SPEC_record.md` §5 |
