"""Read-side queries for posts. The views in blog.py call these."""

POST_COLUMNS = (
    "p.id, p.title, p.body, p.created, p.author_id, u.username,"
    " (SELECT COUNT(*) FROM comment c WHERE c.post_id = p.id) AS comment_count,"
    " (SELECT COUNT(*) FROM post_like l WHERE l.post_id = p.id) AS like_count"
)


def count_posts(db):
    return db.execute("SELECT COUNT(*) FROM post").fetchone()[0]


def list_posts(db, limit, offset):
    """Posts for one page, newest first, with their comment and like counts."""
    return db.execute(
        "SELECT p.id, p.title, p.body, p.created, p.author_id, u.username,"
        " COUNT(c.id) AS comment_count, COUNT(l.user_id) AS like_count"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " LEFT JOIN comment c ON c.post_id = p.id"
        " LEFT JOIN post_like l ON l.post_id = p.id"
        " GROUP BY p.id"
        " ORDER BY p.created DESC, p.id DESC"
        " LIMIT ? OFFSET ?",
        (limit, offset),
    ).fetchall()


def get_post_row(db, id):
    """One post with its author and counts, or None."""
    return db.execute(
        f"SELECT {POST_COLUMNS}"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " WHERE p.id = ?",
        (id,),
    ).fetchone()


def list_comments(db, post_id):
    return db.execute(
        "SELECT c.id, c.body, c.created, c.author_id, u.username"
        " FROM comment c JOIN user u ON c.author_id = u.id"
        " WHERE c.post_id = ? ORDER BY c.created, c.id",
        (post_id,),
    ).fetchall()
