"""Turn one origin project's defect rows into GitHub issues, after checking the whole batch.

Issues in ``data-issues`` are public the moment they exist, and their text and
notifications can't be recalled. So every check runs on the whole batch before
the first issue is created, and the default only prints what would be created.

A batch is a folder with one ``.md`` file per row of the origin project's
``docs/DATA_ISSUES.md`` table (row 1 is the first data row):

    origin: edmonton-nonprofit-map@<40-character sha>
    row: 4
    found: 2026-11-14
    title: ...
    labels: kind:defect, not-sent, unverified, publisher:cra, source:..., project:...
    ---
    What's wrong, and what it breaks.

The script adds the found-by line and the evidence link. The batch is refused when:

  1. a draft lacks exactly one kind label, exactly one status label,
     ``unverified``, a publisher, a source, or its own project's label;
  2. a label doesn't exist in the target repo;
  3. the drafts and the origin rows don't match one to one, by number and date;
  4. text bound for the public repo names a private repo, or has a bare ``@name``,
     which would notify that GitHub user;
  5. issues from the same project already exist at a different commit, because
     row numbers from two commits can't be compared.

The target repo is not in the draft: it follows from the origin repo's
visibility, asked from GitHub on every run. Rows that already have an issue are
skipped, so a run that stopped halfway can be run again.

Exit codes: 0 ok; 8 refused, or the counts differ after creating (2 is argparse's).

Usage:
    python src/create_issues.py <folder>            # preview, creates nothing
    python src/create_issues.py <folder> --create
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

OWNER = "PeterFriedrich"
PUBLIC = "data-issues"
PRIVATE = "data-issues-data"
REGISTER = "docs/DATA_ISSUES.md"

EXIT_OK = 0
EXIT_FAIL = 8

KINDS = {"kind:defect", "kind:request"}
STATUSES = {"not-sent", "drafted", "sent", "acknowledged", "fixed", "wontfix"}
FIELDS = {"origin", "row", "found", "title", "labels"}
ORIGIN = re.compile(r"^([\w.-]+)@([0-9a-f]{40})$")
EVIDENCE = re.compile(
    rf"^Evidence: .*github\.com/{OWNER}/([\w.-]+)/blob/([0-9a-f]{{40}})/{re.escape(REGISTER)}\?plain=1#L(\d+)\)",
    re.M)
MENTION = re.compile(r"(?<![\w`/])@[A-Za-z0-9]")
LIST_LIMIT = 1000


class Refused(Exception):
    pass


def gh(*args: str, stdin: str | None = None) -> str:
    done = subprocess.run(["gh", *args], input=stdin, capture_output=True, text=True)
    if done.returncode:
        raise Refused(f"gh {' '.join(args[:3])} failed: {done.stderr.strip()}")
    return done.stdout


def parse_draft(name: str, text: str) -> dict:
    head, sep, body = text.partition("\n---\n")
    if not sep:
        raise Refused(f"{name}: no '---' line between the fields and the body")
    draft = {"name": name, "body": body.strip()}
    for line in head.splitlines():
        key, colon, value = line.partition(":")
        if not colon or key not in FIELDS or key in draft:
            raise Refused(f"{name}: unknown, repeated or malformed field {line!r}")
        draft[key] = value.strip()
    missing = sorted(k for k in FIELDS | {"body"} if not draft.get(k))
    if missing:
        raise Refused(f"{name}: missing {', '.join(missing)}")
    match = ORIGIN.match(draft["origin"])
    if not match:
        raise Refused(f"{name}: origin must be <repo>@<40-character sha>")
    if not draft["row"].isdigit():
        raise Refused(f"{name}: row must be a number")
    draft["repo"], draft["sha"] = match.groups()
    draft["row"] = int(draft["row"])
    draft["labels"] = [label.strip() for label in draft["labels"].split(",")]
    return draft


def register_rows(text: str) -> list[dict]:
    """The data rows of the table headed ``Date found``, with their line numbers."""
    lines = text.splitlines()
    start = [i for i, line in enumerate(lines) if re.match(r"^\|\s*Date found\s*\|", line)]
    if len(start) != 1:
        raise Refused(f"{REGISTER}: expected one table headed 'Date found', found {len(start)}")
    rows = []
    for i in range(start[0] + 2, len(lines)):
        if not lines[i].startswith("|"):
            break
        rows.append({"line": i + 1, "found": lines[i].split("|")[1].strip()})
    stray = [i + 1 for i in range(start[0] + 2 + len(rows), len(lines)) if lines[i].startswith("|")]
    if stray:
        raise Refused(f"{REGISTER}: table lines outside the counted table, at {stray}")
    if not rows:
        raise Refused(f"{REGISTER}: the table has no rows")
    return rows


def label_problems(draft: dict) -> list[str]:
    labels = draft["labels"]
    problems = []
    if len(labels) != len(set(labels)):
        problems.append("a label is repeated")
    if sum(label in KINDS for label in labels) != 1:
        problems.append("needs exactly one kind label")
    if sum(label in STATUSES for label in labels) != 1:
        problems.append("needs exactly one status label")
    if "unverified" not in labels:
        problems.append("needs 'unverified'")
    for prefix in ("publisher:", "source:"):
        if not any(label.startswith(prefix) for label in labels):
            problems.append(f"needs a {prefix} label")
    if [label for label in labels if label.startswith("project:")] != [f"project:{draft['repo']}"]:
        problems.append(f"needs project:{draft['repo']} and no other project label")
    return problems


def row_problems(drafts: list[dict], rows: list[dict]) -> list[str]:
    problems = []
    numbers = [draft["row"] for draft in drafts]
    if sorted(numbers) != list(range(1, len(rows) + 1)):
        problems.append(f"{len(rows)} origin rows, but the drafts are for rows {sorted(numbers)}")
    for draft in drafts:
        if 1 <= draft["row"] <= len(rows) and rows[draft["row"] - 1]["found"] != draft["found"]:
            problems.append(f"{draft['name']}: row {draft['row']} was found "
                            f"{rows[draft['row'] - 1]['found']}, not {draft['found']}")
    return problems


def private_names_in(text: str, private: list[str]) -> list[str]:
    hits = []
    for name in private:
        # A one-word name ("research") is also ordinary prose, so it only counts as part of a path.
        pattern = (rf"(?<![\w-]){re.escape(name)}(?![\w-])" if re.search(r"[-_]", name)
                   else rf"/{re.escape(name)}(?![\w-])|(?<![\w-]){re.escape(name)}[/@]")
        if re.search(pattern, text, re.I):
            hits.append(name)
    return hits


def public_text_problems(draft: dict, private: list[str]) -> list[str]:
    text = "\n".join([draft["title"], draft["body"], *draft["labels"]])
    problems = [f"names the private repo {name}" for name in private_names_in(text, private)]
    if MENTION.search(text):
        problems.append("has a bare @name, which would notify that GitHub user")
    return problems


def issue_body(draft: dict, rows: list[dict]) -> str:
    repo, sha = draft["repo"], draft["sha"]
    link = f"https://github.com/{OWNER}/{repo}/blob/{sha}/{REGISTER}?plain=1#L{rows[draft['row'] - 1]['line']}"
    return (f"{draft['body']}\n\n"
            f"Found {draft['found']} by `{repo}`.\n\n"
            f"Evidence: [{repo}@{sha[:7]}:{REGISTER}]({link}), row {draft['row']}\n")


def target_repo(origin: str) -> str:
    visibility = json.loads(gh("repo", "view", f"{OWNER}/{origin}", "--json", "visibility"))["visibility"]
    return PUBLIC if visibility == "PUBLIC" else PRIVATE


def private_repos() -> list[str]:
    names = [repo["name"] for repo in json.loads(
        gh("repo", "list", OWNER, "--visibility", "private", "--limit", str(LIST_LIMIT), "--json", "name"))]
    # A token that can't see private repos gets an empty list, which would pass every text.
    if PRIVATE not in names:
        raise Refused(f"the private repo list lacks {PRIVATE}, so it can't be trusted")
    return names


def existing_issues(origin: str) -> list[dict]:
    """Issues made from this project's register, in either repo."""
    found = []
    for repo in (PUBLIC, PRIVATE):
        issues = json.loads(gh("issue", "list", "-R", f"{OWNER}/{repo}", "--state", "all",
                               "--limit", str(LIST_LIMIT), "--json", "number,body"))
        if len(issues) >= LIST_LIMIT:
            raise Refused(f"{repo} has {LIST_LIMIT} issues or more, so the list may be cut off")
        for issue in issues:
            match = EVIDENCE.search(issue["body"])
            if match and match[1] == origin:
                found.append({"repo": repo, "number": issue["number"], "sha": match[2], "line": int(match[3])})
    return found


def load(folder: Path) -> list[dict]:
    drafts = [parse_draft(path.name, path.read_text(encoding="utf-8")) for path in sorted(folder.glob("*.md"))]
    if not drafts:
        raise Refused(f"no .md drafts in {folder}")
    if len({draft["origin"] for draft in drafts}) != 1:
        raise Refused("a batch holds one project at one commit")
    return drafts


def run(folder: Path, create: bool) -> int:
    drafts = load(folder)
    origin, sha = drafts[0]["repo"], drafts[0]["sha"]
    target = target_repo(origin)
    rows = register_rows(gh("api", "-H", "Accept: application/vnd.github.raw+json",
                            f"repos/{OWNER}/{origin}/contents/{REGISTER}?ref={sha}"))
    known = {label["name"] for label in json.loads(
        gh("label", "list", "-R", f"{OWNER}/{target}", "--limit", str(LIST_LIMIT), "--json", "name"))}
    private = private_repos() if target == PUBLIC else []

    problems = row_problems(drafts, rows)
    for draft in drafts:
        own = label_problems(draft)
        own += [f"label {label!r} doesn't exist in {target}" for label in draft["labels"] if label not in known]
        if EVIDENCE.search(draft["body"]) or len(draft["title"]) > 256:
            own.append("has its own evidence link, or a title over 256 characters")
        if target == PUBLIC:
            own += public_text_problems(draft, private)
        problems += [f"{draft['name']}: {problem}" for problem in own]
    done = existing_issues(origin)
    problems += [f"{issue['repo']}#{issue['number']} already holds a row from {origin}@{issue['sha'][:7]}"
                 for issue in done if issue["sha"] != sha or issue["repo"] != target]
    if problems:
        raise Refused("\n".join(problems))

    done_lines = {issue["line"] for issue in done}
    todo = [d for d in sorted(drafts, key=lambda d: d["found"]) if rows[d["row"] - 1]["line"] not in done_lines]
    print(f"{origin}@{sha[:7]}: {len(rows)} rows, {len(done)} already issues, {len(todo)} to create in "
          f"{target} ({'public' if target == PUBLIC else 'private'})")
    for draft in todo:
        body = issue_body(draft, rows)
        print(f"\n=== row {draft['row']}: {draft['title']}\nlabels: {', '.join(draft['labels'])}\n\n{body}")
        if create:
            flags = [arg for label in draft["labels"] for arg in ("--label", label)]
            print("created", gh("issue", "create", "-R", f"{OWNER}/{target}", "--title", draft["title"],
                                "--body-file", "-", *flags, stdin=body).strip())
    if not create:
        print("Preview only: nothing was created.")
        return EXIT_OK

    issues = existing_issues(origin)
    print(f"\n{len(rows)} rows, {len(issues)} issues")
    by_line = {issue["line"]: issue["number"] for issue in issues}
    for number, row in enumerate(rows, 1):
        print(f"| {number} | {row['found']} | {target}#{by_line.get(row['line'], ' MISSING')} |")
    if len(issues) != len(rows) or len(by_line) != len(rows):
        print("Rows and issues don't match. GitHub's list can lag: preview again before re-running with --create.")
        return EXIT_FAIL
    return EXIT_OK


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--create", action="store_true", help="create the issues (default: preview)")
    args = parser.parse_args()
    try:
        return run(args.folder, args.create)
    except Refused as refused:
        print(f"REFUSED, nothing more was created:\n{refused}", file=sys.stderr)
        return EXIT_FAIL


if __name__ == "__main__":
    sys.exit(main())
