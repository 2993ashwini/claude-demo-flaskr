from flask import Blueprint
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db
from .pagination import paginate
from .posts import count_posts
from .posts import delete_post_tags
from .posts import get_post_row
from .posts import list_comments
from .posts import list_posts
from .posts import parse_tags
from .posts import set_post_tags

PER_PAGE = 5

bp = Blueprint("blog", __name__)


@bp.route("/")
def index():
    """Show one page of posts, most recent first, optionally filtered by ?q= and ?tag=."""
    db = get_db()
    q = request.args.get("q", "").strip()
    tag = request.args.get("tag", "").strip().lower()
    total = count_posts(db, q, tag)
    page = paginate(total, request.args.get("page", 1, type=int), PER_PAGE)
    posts = list_posts(db, page.per_page, page.offset, q, tag)
    return render_template("blog/index.html", posts=posts, page=page, q=q, tag=tag)


def get_post(id, check_author=True):
    """Get a post and its author by id.

    Checks that the id exists and optionally that the current user is
    the author.

    :param id: id of post to get
    :param check_author: require the current user to be the author
    :return: the post with author information
    :raise 404: if a post with the given id doesn't exist
    :raise 403: if the current user isn't the author
    """
    post = (
        get_db()
        .execute(
            "SELECT p.id, title, body, created, author_id, username"
            " FROM post p JOIN user u ON p.author_id = u.id"
            " WHERE p.id = ?",
            (id,),
        )
        .fetchone()
    )

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    if check_author and post["author_id"] != g.user["id"]:
        abort(403)

    return post


@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    """Create a new post for the current user."""
    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        tags, error = parse_tags(request.form.get("tags", ""))

        if not title:
            error = "Title is required."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            cursor = db.execute(
                "INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
                (title, body, g.user["id"]),
            )
            set_post_tags(db, cursor.lastrowid, tags)
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/create.html")


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    """Update a post if the current user is the author."""
    post = get_post(id)

    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        tags, error = parse_tags(request.form.get("tags", ""))

        if not title:
            error = "Title is required."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE post SET title = ?, body = ? WHERE id = ?", (title, body, id)
            )
            set_post_tags(db, id, tags)
            db.commit()
            return redirect(url_for("blog.index"))

    current_tags = get_post_row(get_db(), id)["tags"] or ""
    tags_text = ", ".join(sorted(current_tags.split(","))) if current_tags else ""
    return render_template("blog/update.html", post=post, tags_text=tags_text)


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    """Delete a post.

    Ensures that the post exists and that the logged in user is the
    author of the post.
    """
    get_post(id)
    db = get_db()
    db.execute("DELETE FROM comment WHERE post_id = ?", (id,))
    db.execute("DELETE FROM post_like WHERE post_id = ?", (id,))
    delete_post_tags(db, id)
    db.execute("DELETE FROM post WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("blog.index"))


@bp.route("/<int:id>")
def detail(id):
    """Show one post with its comments."""
    db = get_db()
    post = get_post_row(db, id)
    if post is None:
        abort(404, f"Post id {id} doesn't exist.")
    return render_template("blog/detail.html", post=post, comments=list_comments(db, id))


@bp.route("/<int:id>/comment", methods=("POST",))
@login_required
def comment(id):
    """Add a comment from the current user."""
    db = get_db()
    if get_post_row(db, id) is None:
        abort(404, f"Post id {id} doesn't exist.")
    body = request.form["body"].strip()
    if not body:
        flash("Comment cannot be empty.")
    else:
        db.execute(
            "INSERT INTO comment (post_id, author_id, body) VALUES (?, ?, ?)",
            (id, g.user["id"], body),
        )
        db.commit()
    return redirect(url_for("blog.detail", id=id))


@bp.route("/<int:id>/like", methods=("POST",))
@login_required
def like(id):
    """Like a post, or take the like back if it is already there."""
    db = get_db()
    if get_post_row(db, id) is None:
        abort(404, f"Post id {id} doesn't exist.")
    existing = db.execute(
        "SELECT 1 FROM post_like WHERE post_id = ? AND user_id = ?", (id, g.user["id"])
    ).fetchone()
    if existing:
        db.execute(
            "DELETE FROM post_like WHERE post_id = ? AND user_id = ?", (id, g.user["id"])
        )
    else:
        db.execute(
            "INSERT INTO post_like (post_id, user_id) VALUES (?, ?)", (id, g.user["id"])
        )
    db.commit()
    return redirect(request.referrer or url_for("blog.index"))
