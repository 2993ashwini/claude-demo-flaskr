# Claude Demo: Flaskr

Flaskr is a small blog built with Python and Flask. People can register, log in, write posts, and edit or delete their own posts. It is the project we use for the live debugging session with Claude Code.

The whole app is under 400 lines of Python, spread over four files, so you can read it end to end in a few minutes.

## What the app does

| Page | URL | Who can use it |
|---|---|---|
| All posts, newest first | `/` | Everyone |
| Register | `/auth/register` | Everyone |
| Log in / Log out | `/auth/login`, `/auth/logout` | Everyone |
| Write a new post | `/create` | Logged-in users |
| Edit or delete a post | `/<id>/update` | The post's author only |

## How it is built

```
Browser
   │
   ▼
flaskr/__init__.py     creates the app and plugs in the parts below
   │
   ├── auth.py         register, log in, log out, "must be logged in" check
   ├── blog.py         list, create, update and delete posts
   └── db.py           opens the SQLite database, init-db and seed-db commands
          │
          ▼
   schema.sql          two tables: user and post
   instance/flaskr.sqlite   the database file (created on your machine)

templates/             HTML pages (Jinja), one folder per part: auth/ and blog/
static/style.css       styling
tests/                 pytest tests, one file per part, plus test data in data.sql
```

A request flows like this: the browser asks for a URL, the matching function in `auth.py` or `blog.py` reads or writes the database through `db.py`, and returns an HTML page built from `templates/`.

## Set up on your machine

You need **Python 3.10 or newer** and **Git**.

**1. Get the code**
```
git clone https://github.com/uday-ik/claude-demo-flaskr.git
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
`seed-db` adds two demo users, `alice` (password `alice123`) and `bob` (password `bob123`), and a few posts. You can also register your own users in the app.

**5. Run the app**
```
flask --app flaskr run --debug
```
Open http://127.0.0.1:5000 in your browser. Stop the server with Ctrl+C.

**6. Run the tests**
```
pytest
```

To start again with a clean database, run `flask --app flaskr init-db` and then `flask --app flaskr seed-db`.

## Troubleshooting

- **`flask` is not recognised:** the virtual environment is not active. Run the activate command from step 2 again.
- **Windows says running scripts is disabled:** run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once in PowerShell, or use Command Prompt and run `.venv\Scripts\activate.bat`.
- **Port 5000 is busy:** run `flask --app flaskr run --debug --port 5001` and open http://127.0.0.1:5001.
- **`no such table` error:** run `flask --app flaskr init-db`.

## Credits

Based on the Flaskr tutorial app from the Flask project (https://github.com/pallets/flask/tree/main/examples/tutorial), used under the BSD 3-Clause licence in [LICENSE.txt](LICENSE.txt).
