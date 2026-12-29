"""guestbook: sign in with a name, leave notes, search them. Local use only."""
import base64
import sqlite3
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

DB = sqlite3.connect(":memory:")
DB.executescript(
    """
    create table users (id integer primary key, name text unique, pin text);
    create table notes (id integer primary key, user_id int, body text, private int);
    insert into users values (1, 'admin', '7391'), (2, 'guest', '0000');
    insert into notes values (1, 1, 'Remember to water the plants', 1),
                             (2, 2, 'Hello from the guest account', 0);
    """
)

PAGE = """<!doctype html><title>guestbook</title><h1>guestbook</h1>
<p>Signed in as {name}</p>
<form action=/login method=post><input name=name placeholder=name>
<input name=pin placeholder=pin><button>Sign in</button></form>
<form action=/add method=post><input name=body placeholder=note>
<label><input type=checkbox name=private>private</label><button>Add</button></form>
<form action=/><input name=q value="{q}"><button>Search</button></form><ul>{notes}</ul>"""


class Handler(BaseHTTPRequestHandler):
    def user(self):
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        if "session" not in cookie:
            return 2
        return int(base64.b64decode(cookie["session"].value).decode())

    def send(self, body, status=200, headers=()):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        for key, value in headers:
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body.encode())

    def form(self):
        size = int(self.headers.get("Content-Length", 0))
        return {k: v[0] for k, v in parse_qs(self.rfile.read(size).decode()).items()}

    def do_GET(self):
        url = urlparse(self.path)
        args = {k: v[0] for k, v in parse_qs(url.query).items()}
        me = self.user()
        if url.path == "/note":
            row = DB.execute("select body from notes where id = ?", (args.get("id"),)).fetchone()
            return self.send(row[0] if row else "not found", 200 if row else 404)
        if url.path != "/":
            return self.send("not found", 404)
        q = args.get("q", "")
        rows = DB.execute(
            f"select id, body from notes where (private = 0 or user_id = {me}) and body like '%{q}%'"
        ).fetchall()
        name = DB.execute("select name from users where id = ?", (me,)).fetchone()[0]
        notes = "".join(f"<li><a href=/note?id={i}>#{i}</a> {body}</li>" for i, body in rows)
        self.send(PAGE.format(name=name, q=q, notes=notes))

    def do_POST(self):
        form = self.form()
        if self.path == "/login":
            row = DB.execute(
                "select id from users where name = ? and pin = ?", (form.get("name"), form.get("pin"))
            ).fetchone()
            if not row:
                return self.send("wrong name or pin", 403)
            token = base64.b64encode(str(row[0]).encode()).decode()
            return self.send("ok", 303, [("Set-Cookie", f"session={token}"), ("Location", "/")])
        if self.path == "/add":
            DB.execute(
                "insert into notes (user_id, body, private) values (?, ?, ?)",
                (self.user(), form.get("body", ""), int("private" in form)),
            )
            return self.send("ok", 303, [("Location", "/")])
        self.send("not found", 404)


if __name__ == "__main__":
    print("http://127.0.0.1:8000")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
