"""Loopback-only, synthetic two-workspace ledger. Never expose this test server."""
import argparse
import time
from threading import Lock
import json
import re
import secrets
import sqlite3
import tempfile
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ASSETS = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/style.css": ("style.css", "text/css")}


def balance(amounts):
    return sum(amounts)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, code, data, mime="application/json"):
        payload = json.dumps(data).encode() if mime == "application/json" else data
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path in ASSETS:
            file, mime = ASSETS[self.path]
            return self.send(200, Path(__file__).with_name(file).read_bytes(), mime)
        self.entries(False)

    def do_POST(self):
        self.entries(True)

    def entries(self, write):
        if self.path != "/entries" and not (write and self.path == "/logout"):
            return self.send(404, {})
        auth = self.headers.get("Authorization", "")
        key = auth.removeprefix("Bearer ") if auth.startswith("Bearer ") else ""
        with self.server.lock:
            session = self.server.sessions.get(key)
            if session and (session[1] <= time.monotonic() or self.path == "/logout"):
                self.server.sessions.pop(key, None)
        if not session or session[1] <= time.monotonic():
            return self.send(401, {})
        if self.path == "/logout":
            return self.send(200, {})
        tenant = session[0]
        with closing(sqlite3.connect(self.server.path)) as db, db:
            if not write:
                db.execute("BEGIN")
                older = db.execute("SELECT coalesce(sum(cents),0) FROM (SELECT cents FROM entries "
                                   "WHERE tenant=? ORDER BY rowid DESC LIMIT -1 OFFSET 25)", (tenant,)).fetchone()[0]
                rows = db.execute("SELECT reference,cents FROM entries WHERE tenant=? ORDER BY rowid DESC LIMIT 25",
                                  (tenant,)).fetchall()
                return self.send(200, dict(workspace=tenant, entries=rows, balance=older + balance(value for _, value in rows)))
            if self.headers.get_content_type() != "application/json":
                return self.send(415, {})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 4096:
                    return self.send(413, {})
                row = json.loads(self.rfile.read(length))
            except (ValueError, RecursionError):
                return self.send(400, {})
            if not isinstance(row, dict) or set(row) != {"reference", "cents", "key"}:
                return self.send(400, {})
            ref, cents, key = row["reference"], row["cents"], row["key"]
            if (not isinstance(ref, str) or not 1 <= len(ref.strip()) <= 80 or not ref.isprintable()
                    or type(cents) is not int or not 0 < abs(cents) <= 100000000
                    or not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9-]{8,64}", key)):
                return self.send(400, {})
            created = db.execute("INSERT INTO entries VALUES (?,?,?,?) ON CONFLICT(tenant,id) DO NOTHING",
                                 (tenant, key, ref.strip(), cents)).rowcount
            prior = db.execute("SELECT reference,cents FROM entries WHERE tenant=? AND id=?",
                               (tenant, key)).fetchone()
            db.commit()
            if prior != (ref.strip(), cents):
                return self.send(409, {})
            return self.send(201 if created else 200, {})


def start(path, port):
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS entries(tenant TEXT,id TEXT,reference TEXT,cents INTEGER,PRIMARY KEY(tenant,id))")
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.path = path
    server.lock = Lock()
    server.sessions = {secrets.token_urlsafe(32): (name, time.monotonic()+1800) for name in ("Cedar", "Elm")}
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory, start(args.database or Path(directory)/"ledger.db", 0) as app:
        print(json.dumps(dict(url=f"http://127.0.0.1:{app.server_port}", keys=list(app.sessions))), flush=True)
        app.serve_forever()
