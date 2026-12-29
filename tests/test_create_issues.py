"""Tests for src/create_issues.py: a bad batch is refused before any issue exists. No network."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import create_issues as ci  # noqa: E402

SHA = "a" * 40
LABELS = "kind:defect, not-sent, unverified, publisher:cra, source:cra-list, project:origin-map"
REGISTER = ("# DATA_ISSUES\n\n| this file | elsewhere |\n|---|---|\n| x | y |\n\n"
            "| Date found | Source / dataset | Defect | Evidence | What it breaks here | Status |\n"
            "|---|---|---|---|---|---|\n"
            "| 2026-12-05 | s | newer | e | b | NOT SENT |\n"
            "| 2026-11-14 | s | older | e | b | NOT SENT |\n")


class FakeGitHub:
    def __init__(self):
        self.visibility = "PUBLIC"
        self.register = REGISTER
        self.private = [ci.PRIVATE, "secret-project", "research"]
        self.public = [ci.PUBLIC, "origin-map", "secret-project-public"]
        self.lagging = False
        self.issues = {ci.PUBLIC: [], ci.PRIVATE: []}
        self.fail_create_at = None

    def __call__(self, *args, stdin=None):
        if args[:2] == ("repo", "view"):
            return json.dumps({"visibility": self.visibility})
        if args[:2] == ("repo", "list"):
            return json.dumps([{"name": name, "visibility": visibility} for visibility, names in
                               (("PRIVATE", self.private), ("PUBLIC", self.public)) for name in names])
        if args[0] == "api":
            assert args[-1] == f"repos/{ci.OWNER}/origin-map/contents/{ci.REGISTER}?ref={SHA}"
            return self.register
        if args[:2] == ("label", "list"):
            return json.dumps([{"name": name} for name in LABELS.split(", ") + ["drafted", "kind:request"]])
        repo = args[args.index("-R") + 1].split("/")[1]
        if args[:2] == ("issue", "list"):
            return json.dumps([] if self.lagging else self.issues[repo])
        assert args[:2] == ("issue", "create")
        number = len(self.issues[repo]) + 1
        if number == self.fail_create_at:
            raise ci.Refused("gh issue create failed: network")
        self.issues[repo].append({"number": number, "body": stdin, "title": args[args.index("--title") + 1],
                                  "labels": [args[i + 1] for i, a in enumerate(args) if a == "--label"]})
        return f"https://github.com/{ci.OWNER}/{repo}/issues/{number}\n"

    @property
    def created(self):
        return self.issues[ci.PUBLIC] + self.issues[ci.PRIVATE]


@pytest.fixture
def hub(monkeypatch):
    fake = FakeGitHub()
    monkeypatch.setattr(ci, "gh", fake)
    return fake


def _draft(folder, row, found, title="A title", labels=LABELS, body="What is wrong.", sha=SHA):
    (folder / f"{row}.md").write_text(
        f"origin: origin-map@{sha}\nrow: {row}\nfound: {found}\ntitle: {title}\nlabels: {labels}\n---\n{body}\n")


@pytest.fixture
def batch(tmp_path):
    _draft(tmp_path, 1, "2026-12-05", title="Newer")
    _draft(tmp_path, 2, "2026-11-14", title="Older")
    return tmp_path


def _refused(folder, hub, match):
    before = len(hub.created)
    with pytest.raises(ci.Refused, match=match):
        ci.run(folder, create=True)
    assert len(hub.created) == before


def test_preview_creates_nothing(batch, hub, capsys):
    assert ci.run(batch, create=False) == 0
    assert hub.created == []
    assert "nothing was created" in capsys.readouterr().out


def test_create_makes_one_issue_per_row_oldest_first(batch, hub, capsys):
    assert ci.run(batch, create=True) == 0
    issues = hub.issues[ci.PUBLIC]
    assert [issue["title"] for issue in issues] == ["Older", "Newer"]
    assert issues[0]["labels"] == LABELS.split(", ")
    assert f"/origin-map/blob/{SHA}/docs/DATA_ISSUES.md?plain=1#L10), row 2" in issues[0]["body"]
    out = capsys.readouterr().out
    assert "2 rows, 2 issues" in out and "| 2 | 2026-11-14 | data-issues#1 |" in out


def test_rerun_creates_no_duplicates(batch, hub):
    ci.run(batch, create=True)
    assert ci.run(batch, create=True) == 0
    assert len(hub.created) == 2


def test_rerun_while_the_issue_list_lags_creates_no_duplicates(batch, hub):
    hub.lagging = True
    assert ci.run(batch, create=True) == ci.EXIT_FAIL
    ci.run(batch, create=True)
    assert len(hub.created) == 2
    hub.lagging = False
    assert ci.run(batch, create=True) == 0
    assert len(hub.created) == 2


def test_create_that_got_no_answer_stops_the_next_run(batch, hub):
    hub.fail_create_at = 2
    with pytest.raises(ci.Refused, match="network"):
        ci.run(batch, create=True)
    hub.fail_create_at = None
    _refused(batch, hub, "1.md: an earlier run tried")
    ledger = json.loads((batch / ci.LEDGER).read_text())
    del ledger["1"]
    (batch / ci.LEDGER).write_text(json.dumps(ledger))
    assert ci.run(batch, create=True) == 0
    assert [issue["title"] for issue in hub.created] == ["Older", "Newer"]


def test_create_that_got_no_answer_but_went_through_is_not_repeated(batch, hub):
    ci.run(batch, create=True)
    (batch / ci.LEDGER).write_text(json.dumps({"1": None, "2": None}))
    assert ci.run(batch, create=True) == 0
    assert len(hub.created) == 2


@pytest.mark.parametrize("visibility", ["PRIVATE", "INTERNAL"])
def test_private_origin_goes_to_the_private_repo(batch, hub, visibility):
    hub.visibility = visibility
    ci.run(batch, create=True)
    assert hub.issues[ci.PUBLIC] == [] and len(hub.issues[ci.PRIVATE]) == 2


@pytest.mark.parametrize("body", [
    "Also seen in secret-project.", "See Secret-Project@abc1234.", "Draft in /home/opc/research/x.", "research@abc1234",
    "Seen in _secret-project_.", "From secret-project-cron.", "From secret-project_v2.", "See data-issues-data#3.",
    "In PeterFriedrich/research, too.", "Logged in `research`.", "See research:docs/x.md.", "In the research repo.", "In the **research** repo."])
def test_public_text_naming_a_private_repo_is_refused(batch, hub, body):
    _draft(batch, 1, "2026-12-05", body=body)
    _refused(batch, hub, "names the private repo")


def test_private_name_in_the_title_is_refused(batch, hub):
    _draft(batch, 1, "2026-12-05", title="Breaks secret-project")
    _refused(batch, hub, "names the private repo secret-project")


def test_ordinary_words_and_longer_names_are_not_private_names(batch, hub):
    _draft(batch, 1, "2026-12-05", body="Needs more research. See secret-project-public and origin-map@abc1234.")
    assert ci.run(batch, create=False) == 0


def test_request_bound_for_the_public_repo_is_refused(batch, hub):
    _draft(batch, 1, "2026-12-05", labels=LABELS.replace("kind:defect", "kind:request"))
    _refused(batch, hub, "is a data request")


def test_request_is_allowed_in_the_private_repo(batch, hub):
    hub.visibility = "PRIVATE"
    _draft(batch, 1, "2026-12-05", labels=LABELS.replace("kind:defect", "kind:request"))
    assert ci.run(batch, create=True) == 0


def test_private_name_is_allowed_in_the_private_repo(batch, hub):
    hub.visibility = "PRIVATE"
    _draft(batch, 1, "2026-12-05", body="Also seen in secret-project.")
    assert ci.run(batch, create=False) == 0


def test_untrustworthy_private_repo_list_is_refused(batch, hub):
    hub.private = []
    _refused(batch, hub, "can't be trusted")


@pytest.mark.parametrize("body", ["Ask @someone.", "By _@someone_.", "x/@someone", "`x`@someone", "@someone"])
def test_mention_is_refused(batch, hub, body):
    _draft(batch, 1, "2026-12-05", body=body)
    _refused(batch, hub, "has an @name")


@pytest.mark.parametrize("labels, match", [
    (LABELS.replace("kind:defect, ", ""), "exactly one kind"),
    (LABELS + ", kind:request", "exactly one kind"),
    (LABELS.replace("not-sent, ", ""), "exactly one status"),
    (LABELS + ", drafted", "exactly one status"),
    (LABELS.replace("unverified, ", ""), "unverified"),
    (LABELS.replace("publisher:cra, ", ""), "publisher:"),
    (LABELS.replace("source:cra-list, ", ""), "source:"),
    (LABELS.replace("project:origin-map", "project:other"), "project:origin-map"),
    (LABELS + ", publisher:typo", "doesn't exist"),
    (LABELS + ", not-sent", "repeated"),
])
def test_bad_labels_are_refused(batch, hub, labels, match):
    _draft(batch, 1, "2026-12-05", labels=labels)
    _refused(batch, hub, match)


def test_missing_draft_is_refused(batch, hub):
    (batch / "2.md").unlink()
    _refused(batch, hub, "2 origin rows")


def test_draft_for_a_row_that_does_not_exist_is_refused(batch, hub):
    _draft(batch, 3, "2026-11-14")
    _refused(batch, hub, "2 origin rows")


def test_wrong_date_for_the_row_is_refused(batch, hub):
    _draft(batch, 1, "2026-11-14")
    _refused(batch, hub, "row 1 was found 2026-12-05")


def test_rows_already_filed_from_another_commit_are_refused(batch, hub):
    ci.run(batch, create=True)
    other = "b" * 40
    hub.issues[ci.PUBLIC][0]["body"] = hub.issues[ci.PUBLIC][0]["body"].replace(SHA, other)
    _refused(batch, hub, "already holds a row from origin-map@bbbbbbb")


def test_rows_already_filed_in_the_other_repo_are_refused(batch, hub):
    hub.visibility = "PRIVATE"
    ci.run(batch, create=True)
    hub.visibility = "PUBLIC"
    _refused(batch, hub, "data-issues-data#1 already holds")


def test_full_issue_list_is_refused(batch, hub, monkeypatch):
    monkeypatch.setattr(ci, "LIST_LIMIT", 1)
    hub.issues[ci.PUBLIC] = [{"number": 1, "body": ""}]
    _refused(batch, hub, "may be cut off")


def test_two_projects_or_commits_in_a_batch_are_refused(batch, hub):
    _draft(batch, 1, "2026-12-05", sha="b" * 40)
    _refused(batch, hub, "one project at one commit")


@pytest.mark.parametrize("register, match", [
    ("# no table\n", "found 0"),
    (REGISTER + "\n| 2026-10-01 | split off | d | e | b | NOT SENT |\n", "outside the counted table"),
    (REGISTER + "\n  | 2026-10-01 | split off | d | e | b | NOT SENT |\n", "outside the counted table"),
    (REGISTER + " | 2026-10-01 | indented | d | e | b | NOT SENT |\n", "doesn't start with"),
    (REGISTER + "2026-10-01 | no pipe | d | e | b | NOT SENT |\n", "doesn't start with"),
    (REGISTER.split("| 2026-12-05")[0], "no rows"),
])
def test_register_that_cannot_be_counted_is_refused(batch, hub, register, match):
    hub.register = register
    _refused(batch, hub, match)


@pytest.mark.parametrize("text, match", [
    ("origin: a@b\nno separator", "no '---'"),
    ("titel: x\n---\nbody", "unknown"),
    (f"origin: a@{SHA}\n---\nbody", "missing"),
    ("origin: a@abc1234\nrow: 1\nfound: d\ntitle: t\nlabels: l\n---\nbody", "40-character"),
    (f"origin: a@{SHA}\nrow: one\nfound: d\ntitle: t\nlabels: l\n---\nbody", "must be a number"),
])
def test_malformed_draft_is_refused(text, match):
    with pytest.raises(ci.Refused, match=match):
        ci.parse_draft("x.md", text)


def test_count_mismatch_after_creating_fails(batch, hub, monkeypatch, capsys):
    monkeypatch.setattr(ci, "existing_issues", lambda origin: [])
    assert ci.run(batch, create=True) == ci.EXIT_FAIL
    assert "don't match" in capsys.readouterr().out
