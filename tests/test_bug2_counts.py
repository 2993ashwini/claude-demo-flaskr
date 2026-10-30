"""Tests for the like and comment numbers shown next to each post."""
import pytest

from flaskr.db import get_db


def run(app, sql, *args):
    with app.app_context():
        db = get_db()
        db.execute(sql, args)
        db.commit()


def add_comments(app, post_id, n):
    for i in range(n):
        run(app, "INSERT INTO comment (post_id, author_id, body) VALUES (?, 2, ?)", post_id, f"c{i}")


def add_likes(app, post_id, n):
    for user_id in range(1, n + 1):
        run(app, "INSERT OR IGNORE INTO user (id, username, password) VALUES (?, ?, 'x')",
            user_id, f"user{user_id}")
        run(app, "INSERT INTO post_like (post_id, user_id) VALUES (?, ?)", post_id, user_id)


def add_post(app, title, created):
    run(app, "INSERT INTO post (title, body, author_id, created) VALUES (?, 'b', 1, ?)", title, created)


def expected(likes, comments):
    return f"{likes} likes &middot; {comments} comments".encode()


def test_a_new_post_has_no_likes_or_comments(client):
    assert expected(0, 0) in client.get("/").data


@pytest.mark.parametrize(("likes", "comments"), [(0, 3), (3, 0), (1, 1), (1, 3), (3, 1)])
def test_home_page_numbers_for_small_mixes(app, client, likes, comments):
    add_likes(app, 1, likes)
    add_comments(app, 1, comments)
    data = client.get("/").data
    assert str(comments).encode() + b" comments" in data
    assert str(likes).encode() + b" likes" in data


@pytest.mark.parametrize(("likes", "comments"), [(2, 2), (2, 3), (3, 3)])
def test_home_page_numbers_match_the_database(app, client, likes, comments):
    add_likes(app, 1, likes)
    add_comments(app, 1, comments)
    assert expected(likes, comments) in client.get("/").data


@pytest.mark.parametrize(("likes", "comments"), [(0, 3), (3, 0), (2, 3)])
def test_post_page_numbers_match_the_database(app, client, likes, comments):
    add_likes(app, 1, likes)
    add_comments(app, 1, comments)
    assert expected(likes, comments) in client.get("/1").data


def test_each_post_keeps_its_own_numbers(app, client):
    add_post(app, "second", "2019-01-01 00:00:00")
    add_post(app, "third", "2019-01-02 00:00:00")
    add_likes(app, 2, 2)
    add_comments(app, 2, 4)
    add_comments(app, 3, 1)
    data = client.get("/").data
    assert expected(2, 4) in data
    assert expected(0, 1) in data
