"""Exercise the real CLI and its loopback server with private test data."""

import json
import os
import select
import sqlite3
import subprocess
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import ProxyHandler, Request, build_opener

CLI = Path(__file__).resolve().parents[1] / "lever/scripts/lever"


class Dashboard(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        # GOTCHA: an unescaped # truncates a SQLite file URI in read-only mode.
        self.db = Path(home.name) / "history #1.db"
        self.env = dict(
            os.environ,
            HOME=home.name,
            LEVER_DB=str(self.db),
            LEVER_PROJECT="sample",
            LEVER_AGENT="Codex",
            LEVER_SESSION="private-session",
            LEVER_NO_TRACK="",
        )
        self.http = build_opener(ProxyHandler({}))

    def cli(self, *args):
        subprocess.check_output([CLI, *args], env=self.env, cwd=self.db.parent)

    def dashboard(self):
        server = subprocess.Popen(
            [CLI, "dashboard", "--no-open"],
            env=self.env,
            cwd=self.db.parent,
            stdout=subprocess.PIPE,
            text=True,
        )
        self.addCleanup(server.communicate, timeout=5)
        self.addCleanup(server.terminate)
        assert server.stdout
        self.assertTrue(select.select([server.stdout], [], [], 5)[0], "startup timeout")
        url = server.stdout.readline().strip()
        self.assertRegex(url, r"^http://127\.0\.0\.1:\d+/[^/]+/$")
        return url

    def get(self, url, mime="application/json"):
        with self.http.open(url, timeout=5) as response:
            self.assertEqual(response.headers.get_content_type(), mime)
            self.assertIn("no-store", response.headers.get("Cache-Control", ""))
            return response.read()

    def test_empty_dashboard_requires_private_path_and_creates_no_database(self):
        url = self.dashboard()
        self.assertIn(b"lever", self.get(url, "text/html").lower())
        self.assertEqual(
            json.loads(self.get(url + "data")),
            {"tasks": [], "lessons": [], "evidence": [], "lookups": []},
        )
        for request in (
            Request(urljoin(url, "/data")),
            Request(urljoin(url, "/invalid/data")),
            Request(url + "data/extra"),
            Request(url + "data", headers={"Host": "example.invalid"}),
        ):
            with self.subTest(request=request):
                with self.assertRaises(HTTPError) as error:
                    self.get(request)
                with error.exception as response:
                    self.assertIn(response.code, (403, 404))
        self.assertFalse(self.db.exists())

    def test_history_preserves_attribution_without_storing_search_text(self):
        self.cli("start", "Fix joins")
        self.cli("save", "Aliases", "Use IDs", "Two spellings", "--task", "1")
        self.cli("find", "aliases", "private-query")
        self.env["LEVER_AGENT"] = "Claude"
        self.cli("show", "1")
        self.env["LEVER_AGENT"] = "Viewer"
        self.env["LEVER_NO_TRACK"] = "1"
        self.cli("show", "1")
        url = self.dashboard() + "data"
        self.assertEqual(len(json.loads(self.get(url))["evidence"]), 1)
        self.cli("log", "1", "helped", "Matched", "--task", "1")
        raw = self.get(url)
        self.assertNotIn(b"private-session", raw)
        self.assertNotIn(b"private-query", raw)
        self.assertNotIn(b"private-query", self.db.read_bytes())
        data = json.loads(raw)
        (task,) = data["tasks"]
        (lesson,) = data["lessons"]
        self.assertEqual((task["agent"], task["summary"]), ("Codex", "Fix joins"))
        self.assertEqual(task["project"], "project:sample")
        self.assertEqual(lesson["scope"], task["project"])
        self.assertEqual((lesson["cue"], lesson["move"]), ("Aliases", "Use IDs"))
        self.assertTrue(task["started"])
        for event in data["lookups"] + data["evidence"]:
            self.assertTrue(event["recorded"])
        for lookup in data["lookups"]:
            self.assertEqual(lookup["project"], task["project"])
        self.assertCountEqual(
            [(e["task"], e["lesson"], e["event"], e["note"]) for e in data["evidence"]],
            [(1, 1, "saved", "Two spellings"), (1, 1, "helped", "Matched")],
        )
        self.assertCountEqual(
            [(r["agent"], r["command"], r["lesson"]) for r in data["lookups"]],
            [("Codex", "find", None), ("Claude", "show", 1)],
        )

    def test_historical_database_is_read_without_migration(self):
        with closing(sqlite3.connect(self.db)) as db:
            db.executescript("""
                CREATE TABLE task(id, project, summary, session, started);
                CREATE TABLE lesson(id, scope, cue, move, retired);
                CREATE TABLE evidence(lesson, task, event, note, recorded);
                INSERT INTO task VALUES(1,'project:old','Earlier',NULL,CURRENT_TIMESTAMP);
            """)
        before = self.db.read_bytes()
        data = json.loads(self.get(self.dashboard() + "data"))
        (task,) = data["tasks"]
        self.assertEqual((task["summary"], task["agent"]), ("Earlier", "Unknown"))
        self.assertEqual(data["lookups"], [])
        self.assertEqual(self.db.read_bytes(), before)
