# DATA_ISSUES — where defects in other people's data are recorded

**This repo is the register.** The steps below are for the other projects; here, file
by `docs/SPEC_record.md`.

**No rows here.** Every project's upstream defects are GitHub issues in one
register, `PeterFriedrich/data-issues`, with whether the publisher has been told
as a label: https://github.com/PeterFriedrich/data-issues/issues

- **This project's defects:** filter that list by the label `project:<this repo>`.
- **A private repo's defects, and every data request** (data we want that isn't
  open), are in the private `PeterFriedrich/data-issues-data` instead.

## Reporting a new one

Send it to the `data-issues` session as soon as you find it. Don't create the issue
yourself: the owner approves the text first, because a public issue can't be
recalled. If you can't message that session (a cloud VM, or it isn't running), open
a `TODO.md` item with the same text and tell the owner. A finding that never leaves
the repo is the standing failure mode.

Say:
- the source or dataset, with its id, and the date you found it;
- the defect, and what it breaks here;
- the evidence as `<repo>@<sha>:<path>`, on a pushed commit;
- whether this repo is private. A private repo's name, paths and data never go in
  the public register.

## What stays in this repo

How the project reads around a defect goes in `data/DATA.md`, with a link to the
issue. A number that rests on that workaround may need a row in
`docs/ASSUMPTIONS.md`.

If this project had rows here before the register existed, list each old row and its
issue below, because other docs may cite the old ones.
