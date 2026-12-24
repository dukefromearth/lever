"""Private, read-only view of the local Lever store."""

import json
import secrets
import sqlite3
import webbrowser
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def snapshot(path):
    empty: dict[str, list] = dict(tasks=[], lessons=[], evidence=[], lookups=[])
    if not path.is_file():
        return empty
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master")}
        if "task" not in tables:
            return empty

        def rows(query):
            return [dict(row) for row in db.execute(query)]

        source = (
            "(SELECT agent FROM task_source WHERE task=t.id)"
            if "task_source" in tables
            else "NULL"
        )
        return dict(
            tasks=rows(
                f"SELECT id, project, summary, started, coalesce({source},'Unknown') agent FROM task t"
            ),
            lessons=rows("SELECT id, scope, cue, move, retired FROM lesson"),
            evidence=rows("SELECT lesson, task, event, note, recorded FROM evidence"),
            lookups=rows(
                "SELECT project, agent, command, lesson, recorded, recovered FROM lookup"
            )
            if "lookup" in tables
            else [],
        )


def serve(path, port, no_open):
    if not 0 <= port <= 65535:
        raise ValueError("port must be between 0 and 65535")
    prefix = "/" + secrets.token_urlsafe(24) + "/"
    folder = Path(__file__).resolve().parent / "dashboard"
    assets = {
        prefix + name: (mime, (folder / (name or "index.html")).read_bytes())
        for name, mime in (
            ("", "text/html"),
            ("style.css", "text/css"),
            ("app.js", "text/javascript"),
            ("lever.svg", "image/svg+xml"),
        )
    }

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self.send_error(404)
            if self.path == prefix + "data":
                try:
                    mime = "application/json"
                    body = json.dumps(snapshot(path), ensure_ascii=False).encode()
                except (sqlite3.Error, OSError):
                    return self.send_error(503)
            elif self.path in assets:
                mime, body = assets[self.path]
            else:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        host = f"127.0.0.1:{server.server_port}"
        url = "http://" + host + prefix
        print(url, flush=True)
        if not no_open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
