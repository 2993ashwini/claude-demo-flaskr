"""Queries for posts and their labels. The views in blog.py call these."""
import re

MAX_TAGS = 5
MAX_TAG_LENGTH = 30
TAG_CHARACTERS = re.compile(r"[a-z0-9 -]+")

POST_COLUMNS = (
    "p.id, p.title, p.body, p.created, p.author_id, u.username,"
    " (SELECT COUNT(*) FROM comment c WHERE c.post_id = p.id) AS comment_count,"
    " (SELECT COUNT(*) FROM post_like l WHERE l.post_id = p.id) AS like_count,"
    " (SELECT group_concat(t.name, ',') FROM post_tag pt JOIN tag t ON t.id = pt.tag_id"
    " WHERE pt.post_id = p.id) AS tags"
)


def search_pattern(q):
    """LIKE pattern for "contains q", with \\, % and _ in q matched literally.

    An empty q gives "%", which matches every post.
    """
    escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def count_posts(db, q="", tag=""):
    """How many posts match q (title, body or author) and, if given, have label tag."""
    return db.execute(
        "SELECT COUNT(*) FROM post p JOIN user u ON p.author_id = u.id"
        " WHERE (p.title LIKE :pattern ESCAPE '\\'"
        " OR p.body LIKE :pattern ESCAPE '\\'"
        " OR u.username LIKE :pattern ESCAPE '\\')"
        " AND (:tag = '' OR EXISTS (SELECT 1 FROM post_tag pt JOIN tag t ON t.id = pt.tag_id"
        " WHERE pt.post_id = p.id AND t.name = :tag))",
        {"pattern": search_pattern(q), "tag": tag},
    ).fetchone()[0]


def list_posts(db, limit, offset, q="", tag=""):
    """One page of posts matching q and tag, newest first, with counts and labels."""
    return db.execute(
        f"SELECT {POST_COLUMNS}"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " WHERE (p.title LIKE :pattern ESCAPE '\\'"
        " OR p.body LIKE :pattern ESCAPE '\\'"
        " OR u.username LIKE :pattern ESCAPE '\\')"
        " AND (:tag = '' OR EXISTS (SELECT 1 FROM post_tag pt JOIN tag t ON t.id = pt.tag_id"
        " WHERE pt.post_id = p.id AND t.name = :tag))"
        " ORDER BY p.created DESC, p.id DESC"
        " LIMIT :limit OFFSET :offset",
        {"pattern": search_pattern(q), "tag": tag, "limit": limit, "offset": offset},
    ).fetchall()


def parse_tags(text):
    """Turn "Python, sql, , python" into (["python", "sql"], None), or ([], error)."""
    names = []
    for part in text.split(","):
        name = part.strip().lower()
        if name and name not in names:
            names.append(name)
    if len(names) > MAX_TAGS:
        return [], f"At most {MAX_TAGS} labels per post."
    for name in names:
        if len(name) > MAX_TAG_LENGTH:
            return [], f"A label can be at most {MAX_TAG_LENGTH} characters."
        if not TAG_CHARACTERS.fullmatch(name):
            return [], "Labels may only use letters, digits, spaces and dashes."
    return names, None


def set_post_tags(db, post_id, names):
    """Replace a post's labels with names, creating labels that don't exist yet."""
    delete_post_tags(db, post_id)
    for name in names:
        db.execute("INSERT OR IGNORE INTO tag (name) VALUES (?)", (name,))
        db.execute(
            "INSERT INTO post_tag (post_id, tag_id) SELECT ?, id FROM tag WHERE name = ?",
            (post_id, name),
        )


def delete_post_tags(db, post_id):
    db.execute("DELETE FROM post_tag WHERE post_id = ?", (post_id,))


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
