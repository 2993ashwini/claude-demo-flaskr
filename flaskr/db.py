import sqlite3
from datetime import datetime

import click
from flask import current_app
from flask import g
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash

from .posts import set_post_tags


def get_db():
    """Connect to the application's configured database. The connection
    is unique for each request and will be reused if this is called
    again.
    """
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"], detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(e=None):
    """If this request connected to the database, close the
    connection.
    """
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    """Clear existing data and create new tables."""
    db = get_db()

    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))
    migrate_db()


def migrate_db():
    """Add the label tables if they are missing. Keeps all existing data."""
    db = get_db()

    with current_app.open_resource("tags_schema.sql") as f:
        db.executescript(f.read().decode("utf8"))


@click.command("migrate-db")
@with_appcontext
def migrate_db_command():
    """Add tables that newer code needs, without touching existing data."""
    migrate_db()
    click.echo("Migrated the database.")


@click.command("init-db")
def init_db_command():
    """Clear existing data and create new tables."""
    init_db()
    click.echo("Initialized the database.")


@click.command("seed-db")
def seed_db_command():
    """Add two demo users, thirteen posts, and some comments and likes."""
    db = get_db()
    users = (("alice", "alice123"), ("bob", "bob123"))
    for username, password in users:
        db.execute(
            "INSERT OR IGNORE INTO user (username, password) VALUES (?, ?)",
            (username, generate_password_hash(password)),
        )
    ids = {
        row["username"]: row["id"]
        for row in db.execute("SELECT id, username FROM user").fetchall()
    }
    posts = (
        ("Hello from Alice", "My first post on Flaskr.", "alice"),
        ("Practice plans", "Practising two pointers and sliding window.", "alice"),
        ("Bob's reading list", "Designing Data-Intensive Applications.", "bob"),
        ("Why I like hash maps", "Constant-time lookups change everything.", "bob"),
        ("Big-O in plain words", "How the work grows with the input.", "alice"),
        ("Two Sum, three ways", "Brute force, sort, then a map.", "bob"),
        ("Sliding window notes", "Grow on the right, shrink on the left.", "alice"),
        ("Asking better questions", "Clarify before you code.", "bob"),
        ("Mock interview notes", "Think aloud, state the complexity.", "alice"),
        ("A bug I fixed today", "The test told me where to look.", "bob"),
        ("Reading code first", "Understand before you change.", "alice"),
        ("Why I write tests", "They let me change code without fear.", "alice"),
        ("Small pull requests", "Easy to review, easy to revert.", "bob"),
    )
    post_ids = {}
    for n, (title, body, author) in enumerate(posts):
        cur = db.execute(
            "INSERT INTO post (title, body, author_id, created)"
            " VALUES (?, ?, ?, datetime('now', ?))",
            (title, body, ids[author], f"-{len(posts) - n} hours"),
        )
        post_ids[title] = cur.lastrowid
    comments = (
        ("Small pull requests", "alice", "This saved my last review."),
        ("Small pull requests", "bob", "Glad it helped."),
        ("Small pull requests", "alice", "Sharing with my team."),
        ("Why I write tests", "bob", "Same here."),
        ("Why I write tests", "alice", "Thanks Bob."),
        ("Mock interview notes", "bob", "Useful list."),
        ("Mock interview notes", "alice", "More to come."),
    )
    for title, who, body in comments:
        db.execute(
            "INSERT INTO comment (post_id, author_id, body) VALUES (?, ?, ?)",
            (post_ids[title], ids[who], body),
        )
    likes = (
        ("Small pull requests", "alice"), ("Small pull requests", "bob"),
        ("Reading code first", "alice"), ("Reading code first", "bob"),
        ("Mock interview notes", "bob"),
    )
    for title, who in likes:
        db.execute(
            "INSERT OR IGNORE INTO post_like (post_id, user_id) VALUES (?, ?)",
            (post_ids[title], ids[who]),
        )
    labels = {
        "Practice plans": ["interviews", "algorithms"],
        "Why I like hash maps": ["algorithms"],
        "Big-O in plain words": ["algorithms"],
        "Two Sum, three ways": ["algorithms", "interviews"],
        "Sliding window notes": ["algorithms"],
        "Asking better questions": ["interviews"],
        "Mock interview notes": ["interviews"],
        "A bug I fixed today": ["testing"],
        "Why I write tests": ["testing"],
        "Small pull requests": ["code review", "testing"],
    }
    for title, names in labels.items():
        set_post_tags(db, post_ids[title], names)
    db.commit()
    click.echo("Added demo users alice / alice123 and bob / bob123.")


sqlite3.register_converter("timestamp", lambda v: datetime.fromisoformat(v.decode()))


def init_app(app):
    """Register database functions with the Flask app. This is called by
    the application factory.
    """
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(migrate_db_command)
    app.cli.add_command(seed_db_command)
