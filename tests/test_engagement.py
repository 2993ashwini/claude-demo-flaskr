from flaskr.db import get_db


def test_like_toggles(app, client, auth):
    auth.login()
    client.post("/1/like")
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM post_like").fetchone()[0] == 1
    client.post("/1/like")
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM post_like").fetchone()[0] == 0


def test_like_and_comment_need_login(client):
    assert client.post("/1/like").headers["Location"] == "/auth/login"
    assert client.post("/1/comment", data={"body": "hi"}).headers["Location"] == "/auth/login"


def test_comment_is_saved_and_shown(client, auth):
    auth.login()
    client.post("/1/comment", data={"body": "nice post"})
    assert b"nice post" in client.get("/1").data


def test_empty_comment_is_rejected(app, client, auth):
    auth.login()
    client.post("/1/comment", data={"body": "   "})
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM comment").fetchone()[0] == 0


def test_missing_post_is_404(client, auth):
    auth.login()
    assert client.get("/99").status_code == 404
    assert client.post("/99/like").status_code == 404


def test_deleting_a_post_removes_its_comments_and_likes(app, client, auth):
    auth.login()
    client.post("/1/comment", data={"body": "bye"})
    client.post("/1/like")
    client.post("/1/delete")
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM comment").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM post_like").fetchone()[0] == 0
