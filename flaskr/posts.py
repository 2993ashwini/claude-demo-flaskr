"""Read-side queries for posts. The views in blog.py call these."""

POST_COLUMNS = (
    "p.id, p.title, p.body, p.created, p.author_id, u.username,"
    " (SELECT COUNT(*) FROM comment c WHERE c.post_id = p.id) AS comment_count,"
    " (SELECT COUNT(*) FROM post_like l WHERE l.post_id = p.id) AS like_count"
)


def search_pattern(q):
    """LIKE pattern for "contains q", with \\, % and _ in q matched literally.

    An empty q gives "%", which matches every post.
    """
    escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def count_posts(db, q=""):
    """How many posts match q in their title, body or author name."""
    return db.execute(
        "SELECT COUNT(*) FROM post p JOIN user u ON p.author_id = u.id"
        " WHERE p.title LIKE :pattern ESCAPE '\\'"
        " OR p.body LIKE :pattern ESCAPE '\\'"
        " OR u.username LIKE :pattern ESCAPE '\\'",
        {"pattern": search_pattern(q)},
    ).fetchone()[0]


def list_posts(db, limit, offset, q=""):
    """Posts matching q for one page, newest first, with their comment and like counts."""
    return db.execute(
        f"SELECT {POST_COLUMNS}"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " WHERE p.title LIKE :pattern ESCAPE '\\'"
        " OR p.body LIKE :pattern ESCAPE '\\'"
        " OR u.username LIKE :pattern ESCAPE '\\'"
        " ORDER BY p.created DESC, p.id DESC"
        " LIMIT :limit OFFSET :offset",
        {"pattern": search_pattern(q), "limit": limit, "offset": offset},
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
