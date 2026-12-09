# Claude Demo: Flaskr

Flaskr is a small blog built with Python and Flask. People can register, log in, write posts, edit or delete their own posts, like posts, and comment on them. The home page is paginated. It has **two bugs to fix and two features to add**, and you work on all of it with Claude Code.

The app is about 550 lines of Python in six files, with a test suite next to it, so you can skim all of it in a few minutes.

## What the app does

| Page | URL | Who can use it |
|---|---|---|
| All posts, newest first, five per page (`/?page=2`) | `/` | Everyone |
| One post with its comments | `/<id>` | Everyone |
| Register | `/auth/register` | Everyone |
| Log in / Log out | `/auth/login`, `/auth/logout` | Everyone |
| Write a new post | `/create` | Logged-in users |
| Edit or delete a post | `/<id>/update` | The post's author only |
| Like or unlike a post | `/<id>/like` | Logged-in users |
| Comment on a post | `/<id>/comment` | Logged-in users |

## How it is built

```
Browser
   │
   ▼
flaskr/__init__.py     creates the app and plugs in the parts below
   │
   ├── auth.py         register, log in, log out, "must be logged in" check
   ├── blog.py         the views: list, detail, create, update, delete, like, comment
   ├── posts.py        the SQL that reads posts, with comment and like counts
   ├── pagination.py   works out pages, offsets and prev/next
   └── db.py           opens the SQLite database, init-db and seed-db commands
          │
          ▼
   schema.sql          four tables: user, post, comment and post_like
   instance/flaskr.sqlite   the database file (created on your machine)

templates/             HTML pages (Jinja), one folder per part: auth/ and blog/
static/style.css       styling
tests/                 pytest tests, plus test data in data.sql
```

A request flows like this: the browser asks for a URL, the matching function in `auth.py` or `blog.py` reads or writes the database through `db.py`, and returns an HTML page built from `templates/`.

## Set up on your machine

You need **Python 3.10 or newer**, **Git** and **Claude Code** (install steps: https://code.claude.com/docs/en/setup).

**1. Get the code**
```
git clone https://github.com/new-programs-ik/claude-demo-flaskr.git
cd claude-demo-flaskr
```

**2. Create and activate a virtual environment**

macOS / Linux:
```
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):
```
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

**3. Install the app and the test tools**
```
pip install -e ".[test]"
```

**4. Create the database and add demo data**
```
flask --app flaskr init-db
flask --app flaskr seed-db
```
`seed-db` adds two demo users, `alice` (password `alice123`) and `bob` (password `bob123`), thirteen posts, and a few comments and likes. You can also register your own users in the app.

**5. Run the app**
```
flask --app flaskr run --debug
```
Open http://127.0.0.1:5000 in your browser. Stop the server with Ctrl+C.

**6. Run the tests**
```
pytest
```
Some tests fail. That is on purpose: see the tasks below.

To start again with a clean database, run `flask --app flaskr init-db` and then `flask --app flaskr seed-db`.

## Your tasks

There are **two bugs to fix** and **two features to add**. Do them in any order: they do not depend on each other. Each task teaches a different skill, and each one gives you less help than the one before.

Run everything with Claude Code. Try the steps yourself, ask Claude to do the same, and compare.

### See what is failing

```
pytest
```

The last line tells you how many tests failed. They fail on purpose. Each of the first three tasks has its own test file, so you can run one task at a time:

| Task | Run this |
|---|---|
| Bug 1 | `pytest tests/test_bug1_pagination.py` |
| Bug 2 | `pytest tests/test_bug2_counts.py` |
| Feature 1 | `pytest tests/test_feature1_search.py` |
| Feature 2 | No tests yet. Writing them is part of the task. |

### Bug 1: the pages

There may be a bug around how the home page splits posts into pages. The blog has thirteen posts. Open the home page, click through the pages, and see whether you can read all of them, once each.

### Bug 2: the numbers

There may be a bug around the like and comment numbers. Compare the numbers on the home page with the numbers on each post's own page. Do they agree for every post?

### Feature 1: search

Readers cannot find old posts. Add search to the home page. The rules are already written, as tests, in `tests/test_feature1_search.py`. Read them first: they are your spec.

### Feature 2: tags

Writers want to label their posts, and readers want to click a label to see every post that has it. There are no tests and no detailed spec for this one. Decide what "done" means, plan it, then build it.

### The playbook

Use the same steps on any repository you have never seen:

1. **Run it.** Start the app and click around.
2. **Run the tests.** Count the failures and note which files they are in.
3. **Narrow it down.** Read one failure. Which code does it reach?
4. **Ask Claude to spot something odd.** Ask for the likely causes and the reasons. No edits yet.
5. **Make the smallest fix.** Read the diff before you accept it.
6. **Prove it.** Run all the tests again, then check the app.

## Troubleshooting

- **`flask` is not recognised:** the virtual environment is not active. Run the activate command from step 2 again.
- **Windows says running scripts is disabled:** run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once in PowerShell, or use Command Prompt and run `.venv\Scripts\activate.bat`.
- **Port 5000 is busy:** run `flask --app flaskr run --debug --port 5001` and open http://127.0.0.1:5001.
- **`no such table` error:** run `flask --app flaskr init-db`, and then `flask --app flaskr seed-db` to add the demo data back.

## Credits

Based on the Flaskr tutorial app from the Flask project (https://github.com/pallets/flask/tree/main/examples/tutorial), used under the BSD 3-Clause licence in [LICENSE.txt](LICENSE.txt).
