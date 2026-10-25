import sqlite3
from datetime import datetime

import click
from flask import current_app
from flask import g
from werkzeug.security import generate_password_hash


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


@click.command("init-db")
def init_db_command():
    """Clear existing data and create new tables."""
    init_db()
    click.echo("Initialized the database.")


@click.command("seed-db")
def seed_db_command():
    """Add two demo users and a few posts to the database."""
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
        ("Weekend plans", "Practising two pointers and sliding window.", "alice"),
        ("Bob's reading list", "Designing Data-Intensive Applications.", "bob"),
    )
    for title, body, author in posts:
        db.execute(
            "INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
            (title, body, ids[author]),
        )
    db.commit()
    click.echo("Added demo users alice / alice123 and bob / bob123.")


sqlite3.register_converter("timestamp", lambda v: datetime.fromisoformat(v.decode()))


def init_app(app):
    """Register database functions with the Flask app. This is called by
    the application factory.
    """
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_db_command)
