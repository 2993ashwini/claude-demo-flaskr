"""The rules for labels (tags) on posts. One test, or one group, per rule."""
import re

import pytest

from flaskr.db import get_db


def labels_of(app, post_id):
    with app.app_context():
        return [
            r[0]
            for r in get_db().execute(
                "SELECT t.name FROM post_tag pt JOIN tag t ON t.id = pt.tag_id"
                " WHERE pt.post_id = ? ORDER BY t.name",
                (post_id,),
            ).fetchall()
        ]


def create(client, title="tagged", tags=""):
    return client.post("/create", data={"title": title, "body": "b", "tags": tags})


def edit_post_1(client, tags):
    return client.post("/1/update", data={"title": "t", "body": "", "tags": tags})


def count(app, sql):
    with app.app_context():
        return get_db().execute(sql).fetchone()[0]


# Rule 1: the New and Edit forms have an optional Labels field.
def test_forms_have_a_labels_field(client, auth):
    auth.login()
    assert b'name="tags"' in client.get("/create").data
    assert b'name="tags"' in client.get("/1/update").data


def test_labels_are_optional(client, auth, app):
    auth.login()
    client.post("/create", data={"title": "no labels", "body": ""})
    assert count(app, "SELECT COUNT(*) FROM post") == 2
    assert labels_of(app, 2) == []


# Rule 2: labels are lowercased and trimmed; blanks and duplicates are dropped.
def test_labels_are_normalised(client, auth, app):
    auth.login()
    create(client, tags="Python, python, , SQL ")
    assert labels_of(app, 2) == ["python", "sql"]


# Rule 3: at most 5 labels, each 1-30 letters, digits, spaces or dashes.
# A bad label shows an error and saves nothing.
@pytest.mark.parametrize(
    ("tags", "message"),
    [
        ("a, b, c, d, e, f", b"At most 5 labels per post."),
        ("x" * 31, b"A label can be at most 30 characters."),
        ("c++", b"Labels may only use letters, digits, spaces and dashes."),
    ],
)
def test_invalid_labels_save_nothing(client, auth, app, tags, message):
    auth.login()
    assert message in create(client, title="bad", tags=tags).data
    assert count(app, "SELECT COUNT(*) FROM post") == 1
    assert count(app, "SELECT COUNT(*) FROM tag") == 0


def test_labels_at_the_limits_are_accepted(client, auth, app):
    auth.login()
    create(client, tags="a, b, c, d, " + "x" * 30)
    assert len(labels_of(app, 2)) == 5


# Rule 4: editing replaces the labels, and the form starts with the current ones.
def test_editing_replaces_labels(client, auth, app):
    auth.login()
    edit_post_1(client, "b, a")
    assert b'value="a, b"' in client.get("/1/update").data
    edit_post_1(client, "c")
    assert labels_of(app, 1) == ["c"]


# Rule 5: labels show as sorted links on the home page and the post page.
def test_labels_are_sorted_links(client, auth):
    auth.login()
    create(client, tags="zeta, alpha")
    for url in ("/", "/2"):
        data = client.get(url).data
        assert b'href="/?tag=alpha"' in data and b'href="/?tag=zeta"' in data
        assert data.index(b"?tag=alpha") < data.index(b"?tag=zeta")


# Rule 6: /?tag= shows only labelled posts, names the label, and can be cleared.
def test_label_filter(client, auth):
    auth.login()
    create(client, title="tagged post", tags="python")
    data = client.get("/?tag=python").data
    assert b"tagged post" in data and b"test title" not in data
    assert b"Labelled: python" in data and b"Show all posts" in data
    assert b"No posts found" in client.get("/?tag=nothing").data


# Rule 7: the page count counts only labelled posts, and page links keep the label.
def test_label_filter_paginates(client, auth):
    auth.login()
    for n in range(7):
        create(client, title=f"tip {n}", tags="python")
    create(client, title="untagged")
    data = client.get("/?tag=python").data
    assert b"Page 1 of 2" in data
    assert re.search(rb'href="/\?[^"]*page=2[^"]*tag=python', data)
    assert b"untagged" not in client.get("/?tag=python&page=2").data


# Rule 8: a label and a search combine; the search form keeps the label.
def test_label_and_search_combine(client, auth):
    auth.login()
    create(client, title="python window", tags="python")
    create(client, title="python other", tags="python")
    create(client, title="window untagged")
    data = client.get("/?tag=python&q=window").data
    assert b"python window" in data
    assert b"python other" not in data and b"window untagged" not in data
    form = client.get("/?tag=python").data
    assert b'type="hidden" name="tag" value="python"' in form


# Rule 9: deleting a post deletes its labels.
def test_delete_removes_labels(client, auth, app):
    auth.login()
    edit_post_1(client, "a")
    client.post("/1/delete")
    assert count(app, "SELECT COUNT(*) FROM post_tag WHERE post_id = 1") == 0


# Rule 10: labels don't change the like and comment counts.
def test_labels_do_not_change_counts(client, auth, app):
    auth.login()
    edit_post_1(client, "a, b")
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO post_like (post_id, user_id) VALUES (1, 1), (1, 2)")
        db.executemany(
            "INSERT INTO comment (post_id, author_id, body) VALUES (1, 2, ?)",
            [("x",), ("y",), ("z",)],
        )
        db.commit()
    for url in ("/", "/?tag=a", "/1"):
        assert b"2 likes &middot; 3 comments" in client.get(url).data


# Rule 11: a label in the URL is data, not SQL, and % and _ are not wildcards.
@pytest.mark.parametrize("tag", ["' OR 1=1 --", "%", "_"])
def test_label_in_url_is_harmless(client, auth, tag):
    auth.login()
    edit_post_1(client, "a")
    response = client.get("/", query_string={"tag": tag})
    assert response.status_code == 200
    assert b"No posts found" in response.data


# Existing data: migrate-db adds the label tables and keeps every row.
def test_migrate_db_keeps_data(app, runner):
    with app.app_context():
        get_db().executescript("DROP TABLE post_tag; DROP TABLE tag;")
    assert "Migrated" in runner.invoke(args=["migrate-db"]).output
    assert count(app, "SELECT COUNT(*) FROM post") == 1
    assert count(app, "SELECT COUNT(*) FROM tag") == 0
