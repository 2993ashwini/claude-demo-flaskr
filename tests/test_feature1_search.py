"""The rules for the search feature. These stay red until search is built."""
import pytest

from flaskr.db import get_db


def add_post(app, title, body="body", author_id=1, created="2020-01-01 00:00:00"):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO post (title, body, author_id, created) VALUES (?, ?, ?, ?)",
            (title, body, author_id, created),
        )
        db.commit()


def test_home_page_has_a_search_box(client):
    assert b'name="q"' in client.get("/").data


def test_search_matches_the_title_ignoring_case(app, client):
    add_post(app, "Learning Python today")
    data = client.get("/?q=PYTHON").data
    assert b"Learning Python today" in data
    assert b"test title" not in data


def test_search_matches_the_body(app, client):
    add_post(app, "Notes", body="all about sliding windows")
    data = client.get("/?q=sliding").data
    assert b"Notes" in data
    assert b"test title" not in data


def test_search_matches_the_author_name(app, client):
    add_post(app, "By the other user", author_id=2)
    data = client.get("/?q=other").data
    assert b"By the other user" in data
    assert b"test title" not in data


def test_no_match_shows_a_message(client):
    data = client.get("/?q=zzzz").data
    assert b"No posts found" in data
    assert b"test title" not in data


def test_empty_search_shows_every_post(client):
    assert b"test title" in client.get("/?q=").data
    assert b"test title" in client.get("/?q=%20%20").data


def test_percent_and_underscore_are_plain_characters(app, client):
    add_post(app, "100% sure")
    add_post(app, "plain title")
    data = client.get("/?q=100%25").data
    assert b"100% sure" in data
    assert b"plain title" not in data
    assert b"plain title" not in client.get("/?q=_").data


def test_a_quote_mark_is_harmless(client):
    response = client.get("/?q=' OR 1=1 --")
    assert response.status_code == 200
    assert b"test title" not in response.data


@pytest.fixture
def ten_matches(app):
    for n in range(1, 11):
        add_post(app, f"python tip {n:02d}", created=f"2019-01-01 00:{n:02d}:00")
    add_post(app, "unrelated")


def test_page_count_only_counts_matches(client, ten_matches):
    data = client.get("/?q=python").data
    assert b"Page 1 of 2" in data
    assert b"unrelated" not in data


def test_page_links_keep_the_search(client, ten_matches):
    data = client.get("/?q=python").data
    assert b"q=python" in data and b"page=2" in data


def test_second_page_stays_inside_the_search(client, ten_matches):
    data = client.get("/?q=python&page=2").data
    assert b"python tip 05" in data
    assert b"unrelated" not in data
