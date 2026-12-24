import os
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "lever/scripts/lever"


class Contract(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.db = self.root / "state/ideas.db"

    def cli(self, *args, session="a", cwd=None, fails=False):
        env = dict(os.environ, LEVER_DB=str(self.db), LEVER_SESSION=session)
        env.pop("LEVER_PROJECT", None)
        result = subprocess.run(
            [CLI, *args], cwd=cwd or self.root, env=env, capture_output=True, text=True
        )
        if fails:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(result.stdout, "")
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_start_recalls_work_even_without_lessons(self):
        self.assertEqual(self.cli("find"), "")
        self.assertFalse(self.db.exists())
        self.assertEqual(self.cli("start", "Merge roster exports"), "task 1\n")
        self.cli("start", "Fix gallery captions")
        r = self.cli("start", "Audit roster joins", session="b")
        self.assertTrue(r.startswith("task 3\n"))
        self.assertIn("Merge roster exports", r)
        self.assertNotIn("gallery", r)
        self.assertNotIn("Audit roster", r)
        self.assertIn("gallery", self.cli("find", "--tasks", "gallery"))

    def test_transfer_feedback_retirement_and_recovery(self):
        self.cli("start", "reconcile roster")
        self.cli(
            "save",
            "Split names",
            "Use source IDs",
            "Two spellings merged",
            "--task",
            "1",
        )
        self.assertIn("Use source IDs", self.cli("find", "NAMES", "cards", session="b"))
        self.assertNotIn("Use source IDs", self.cli("find"))
        self.cli("log", "1", "seen", "Same problem again", "--task", "1")
        self.assertIn("sessions=1", self.cli("find", session="c"))
        self.assertIn(
            "Split names", self.cli("start", "join student names", session="b")
        )
        self.cli(
            "log", "1", "helped", "Recovered two people", "--task", "2", session="b"
        )
        self.cli("start", "check IDs", session="c")
        self.cli("log", "1", "hurt", "ID reassigned", "--task", "3", session="c")
        found = self.cli("find")
        for field in ("sessions=3", "helped=1", "hurt=1"):
            self.assertIn(field, found)
        self.cli(
            "log", "1", "retire", "Vendor recycles IDs", "--task", "3", session="c"
        )
        self.assertEqual(self.cli("find", "names"), "")
        self.assertIn("Split names", self.cli("find", "--retired"))
        self.cli("log", "1", "helped", "stale agent", "--task", "1", fails=True)
        self.cli(
            "save", "Split names", "Use source IDs", "repeat", "--task", "1", fails=True
        )
        self.cli("start", "review vendor", session="d")
        self.cli(
            "log", "1", "restore", "New lifetime guarantee", "--task", "4", session="d"
        )
        self.assertIn("sessions=3", self.cli("find"))
        history = self.cli("show", "1")
        for field in (
            "Two spellings",
            "Recovered",
            "reassigned",
            "recycles",
            "guarantee",
            "reconcile roster",
            "join student names",
        ):
            self.assertIn(field, history)
        self.assertNotIn("stale agent", history)

    def test_local_tasks_and_explicit_scopes(self):
        project = self.root / "one"
        child = project / "src"
        child.mkdir(parents=True)
        self.cli("start", "unrelated")
        subprocess.run(["git", "init", "-q", project], check=True)
        self.cli("start", "Sensitive title", cwd=project)
        self.cli("save", "Local", "Project-specific", "here", "--task", "2", cwd=child)
        self.assertIn("Local", self.cli("find", cwd=project))
        self.assertEqual(self.cli("find"), "")
        self.assertNotIn("Sensitive", self.cli("find", "--tasks"))
        self.cli("show", "1", fails=True)
        self.cli("save", "X", "Y", "Z", "--task", "2", fails=True)
        self.cli("log", "1", "hurt", "wrong project", "--task", "1", fails=True)
        for key, scope in (("2", "user"), ("3", "general")):
            self.cli(
                "save",
                "Broad",
                "Portable",
                "scrubbed",
                "--task",
                "2",
                "--scope",
                scope,
                cwd=child,
            )
            self.assertIn(scope, self.cli("find"))
            self.cli("log", key, "seen", "sensitive", "--task", "1", fails=True)
            self.cli("log", key, "seen", "general", "--task", "1", "--scope", scope)
            history = self.cli("show", key)
            self.assertNotIn("sensitive", history.lower())
            self.assertNotIn("unrelated", self.cli("show", key, cwd=child))
        self.cli(
            "save", "oops", "no", "private", "--task", "1", "--s", "user", fails=True
        )

    def test_validation_and_literal_search(self):
        self.cli("start", "bad\x1b[2J", fails=True)
        self.cli("start", "combine")
        self.cli("save", " ", "x", "y", "--task", "1", fails=True)
        self.cli("save", "Straße", "try 'x' %", "filtered", "--task", "1")
        self.assertIn("Straße", self.cli("find", "STRASSE"))
        self.assertEqual(self.cli("find", "_"), "")
        self.cli("log", "1", "restore", "already active", "--task", "1", fails=True)
        self.cli("show", "999", fails=True)
        self.cli("save", "Straße", "try 'x' %", "duplicate", "--task", "1", fails=True)
        self.assertEqual(self.db.stat().st_mode & 0o777, 0o600)

    def test_concurrent_sessions(self):
        self.cli("start", "initial")
        self.cli("save", "c", "m", "e", "--task", "1")

        def append(i):
            task = self.cli("start", f"work {i}", session=str(i)).split()[1]
            self.cli(
                "log", "1", "seen", f"evidence {i}", "--task", task, session=str(i)
            )

        with ThreadPoolExecutor(4) as pool:
            list(pool.map(append, range(8)))
        self.assertIn("sessions=9", self.cli("find"))
        for i in range(8):
            self.assertIn(f"work {i}", self.cli("show", "1"))

    def test_linked_worktrees_share_project_decisions(self):
        repo = self.root / "checkout"
        branch = self.root / "sibling"
        subprocess.run(["git", "init", "-q", repo], check=True)
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "-c",
                "core.hooksPath=/dev/null",
                "commit",
                "-qm",
                "fixture",
                "--allow-empty",
            ],
            cwd=repo,
            check=True,
        )
        subprocess.run(
            [
                "git",
                "-c",
                "core.hooksPath=/dev/null",
                "worktree",
                "add",
                "-q",
                "--detach",
                branch,
            ],
            cwd=repo,
            check=True,
        )
        self.cli("start", "trace consumers", cwd=repo)
        self.cli(
            "save",
            "cache change",
            "probe callers",
            "stale outer layer",
            "--task",
            "1",
            cwd=repo,
        )
        self.assertIn("cache change", self.cli("start", "debug cache", cwd=branch))
        self.assertNotIn("cache change", self.cli("find"))

    def test_preference_changes_do_not_erase_unrelated_scope(self):
        self.cli("start", "Compare release options")
        for scope in ("user", "general"):
            self.cli(
                "save",
                "Release choice",
                "Try the local build",
                "Observed compatibility",
                "--task",
                "1",
                "--scope",
                scope,
            )
        self.cli(
            "log", "1", "retire", "Preference changed", "--task", "1", "--scope", "user"
        )
        self.assertIn("general", self.cli("find"))
        self.assertNotIn("user", self.cli("find"))
        self.assertIn("user", self.cli("find", "--retired"))
