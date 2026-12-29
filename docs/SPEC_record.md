# SPEC — the record: issues, labels, ranking, migration

Settled with Peter in a `/grilling` on scope, 2026-12-15 to 2026-12-18. `docs/DECISIONS.md` has one row for each decision below, pointing here. If a row and this file disagree, this file wins.

## 1. Scope

- **Defects:** data that a publisher publishes wrongly (wrong values, missing rows, broken keys), found by one of Peter's data projects.
- **Data requests:** data we want that isn't open. That covers a new dataset, a new field on an existing one, data that was withdrawn, or a formal FOIP request. Requests have the same flow as defects but are ranked in their own lane (§4).
- **Not here:** how each project reads around a defect. The workaround stays in that project's `data/DATA.md`, which links to the issue. No shared per-dataset quirks file: it would copy the `DATA.md` files and drift from them. Revisit if one source's workaround ends up the same in three or more projects (FIR is the likeliest).

## 2. Who does what

- **Claude drafts and Peter sends.** Report drafts go in `data-issues-data` (private). Claude never emails or files anything with a publisher. Sending, replies and the status that follows are logged on the issue.
- **The origin projects own their evidence.** An issue cites it as `<repo>@<sha>:<path>` and doesn't copy it. The origin sessions edit their own repos; this project sends them requests.

## 3. Where an issue lives, and its labels

- **GitHub issues are the record, "for now".**
  - A defect from a public repo is an issue in `data-issues` (public).
  - A defect from any private repo is an issue in `data-issues-data` (private). Check each origin with `gh repo view <repo> --json visibility` when it migrates, instead of relying on a list here.
  - A data request is always an issue in `data-issues-data` (private), whatever its origin (Peter, 2026-12-29): it says who Peter plans to contact and what they'll ask.
  - Correspondence with a publisher always goes in `data-issues-data`.
- **Labels:** 21 fixed labels, the same in both repos (created 2026-12-23). GitHub's other default labels were deleted.

| Group | Label | Meaning |
|---|---|---|
| Kind (one) | `kind:defect` | The publisher's data is wrong |
| | `kind:request` | Data we want that isn't open |
| Status (one) | `not-sent` | Publisher not told, no draft yet |
| | `drafted` | Report written, waiting for Peter to send it |
| | `sent` | Sent to the publisher, no reply yet |
| | `acknowledged` | Publisher replied, not fixed yet |
| | `fixed` | Publisher fixed it, or released the requested data |
| | `wontfix` | Publisher declined, or we chose not to report it |
| Check | `unverified` | Not yet re-checked against the live source; added alongside a status |
| Ranking inputs (§4), each `:high`/`:med`/`:low` | `confirmable:` | Reproduces now from public data |
| | `breadth:` | How many projects and published figures it breaks |
| | `fixable:` | The publisher can plausibly fix it |
| | `effort:` | Work to report it; low is better, unlike the other three |

- **Who-and-what labels** are added as each project migrates: `publisher:<name>`, `source:<id>`, `project:<repo>`.
  - `source:` takes the dataset ID where there is a stable one (`source:q7d6-ambg`). Otherwise it's a short name for the whole series (`source:cra-charities-list`), because some sources span many files and years.
  - A private repo's `project:` label is created only in `data-issues-data`.
- **Dashboard:** a private claude.ai artifact built from `gh issue list --json` over both repos. It is rebuilt on demand by the session that changed issues. No cron.
- **Session-start list:** sessions look for automated reports with `gh issue list --state open --search '-label:"kind:defect" -label:"kind:request"'` (`CLAUDE.md`). It excludes the record's issues instead of requiring a label on reports, so an unlabelled report, or a defect filed without its `kind:` label, still shows. Every record issue therefore needs a `kind:` label when it is created.

## 4. Ranking

- **Defects: an ordered sort, not weights,** for now. Revisit it after the first batch is sent.
  1. **Confirmable:** it reproduces now from public data.
  2. **Breadth:** how many projects and published figures it breaks.
  3. **Fixable:** the publisher can plausibly fix it.
  4. **Effort** to report, as the tie-break.

  A weighted formula was turned down: there's nothing to tune it against until replies come back.
- **Requests: a separate lane,** ranked by the requesting project's judgement and kept out of the defect ranking. A request's value depends on one project's analysis, so breadth across projects doesn't measure it.

## 5. Migration from the origin projects

- **Order:**
  1. `edmonton-nonprofit-map` (about 4 rows) proves the process.
  2. Then Alberta FIR across its 4 projects.
  3. Then the rest.
  4. `edmonton-tax-viz` last (about 37 rows, needs hand-porting).

  Existing requests migrate after defects. The first request is tax-viz's parcel-boundary request (`edmonton-tax-viz@090ac71:docs/PARCEL_LEVEL_OPPORTUNITIES.md`, §"Addendum 2026-12-16"). Before it can be sent, two things need checking: a source for Edmonton's November 2021 move of parcel GIS to AltaLIS, and whether the licence allows derived output on a public map.
- **New items don't wait for the migration** (Peter, 2026-12-29). When a project's session reports a new defect or request, it is drafted here and becomes an issue once Peter has approved the text. Old rows still move project by project.
- **Nothing is sent until every project's rows are in and ranked.** That way the first reports are the ones that matter most, not the ones that migrated first.
- **Intake is as-is.** Each row becomes an issue labelled `unverified`. Then one ranking pass re-checks every defect against the live source. A row can be stale in its status and in its diagnosis, and checking it also scores whether it's confirmable.
- **Creating the issues:** one hand-written draft per row, checked and created by `src/create_issues.py`. It previews by default, and refuses the whole batch if a label, count, date or privacy check fails. The target repo comes from the origin repo's visibility, never from the draft. One row is one issue; a row that holds two defects is split in the ranking pass.
- **Status at intake:** `drafted` if a report draft already exists, even when the origin row says NOT SENT.
- **Counts:** the rows in the origin file and the issues created are counted before and after, per project.
- **Pointer stubs, project by project.** As soon as a project's rows are in, its own session turns its `docs/DATA_ISSUES.md` into a pointer: a link here plus a map from old ID to new issue, because other docs in that project cite the old IDs. This avoids a window where a new defect gets logged in two places. `template` ships its stub PR (and the `make_brief.py` and `check_fit_table.py` changes) after the first project's rows are in.
