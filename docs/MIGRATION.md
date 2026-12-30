# Migration map: old register rows to issues

One section per origin project: each row of its `docs/DATA_ISSUES.md`, at the commit it was read from, and the issue it became. Rows count from 1 at the top of the table. How migration works: `docs/SPEC_record.md` §5.

## edmonton-nonprofit-map

Read at `5b0c3ca615adc154a65c91141e24267b2d9e254d`; created 2026-12-29. 4 rows, 4 issues.

| Row | Date found | Issue |
|---|---|---|
| 1 | 2026-12-05 | data-issues#16 |
| 2 | 2026-11-24 | data-issues#15 |
| 3 | 2026-11-19 | data-issues#14 |
| 4 | 2026-11-14 | data-issues#13 |

## edmonton-open-data-landscape

Read at `d70e7024d28cef20df71a17a1071129b50cc8391`; created 2026-12-30. 3 rows, 3 issues. The five defects found after that commit were filed by hand and are in the second table.

| Row | Date found | Issue |
|---|---|---|
| 1 | 2026-12-25 | data-issues#21 |
| 2 | 2026-12-24 | data-issues#19 |
| 3 | 2026-12-24 | data-issues#20 |

Filed by hand on 2026-12-30, by dataset, because rows were added between commits. The last two were never rows in that register.

| Dataset | Date found | Issue |
|---|---|---|
| `bcen-sjmi` | 2026-12-29 | data-issues#24 |
| `hygp-5fnr` | 2026-12-30 | data-issues#25 |
| nine empty datasets | 2026-12-29 | data-issues#26 |
| `dg7f-ubac` | 2026-12-30 | data-issues#27 |
| `7fus-qa4r` | 2026-12-30 | data-issues#28 |
