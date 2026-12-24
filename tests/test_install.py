"""Exercise the remote install contract without touching real agent directories."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Install(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name) / "test home"
        self.repo = Path(temp.name) / "fresh clone"
        self.home.mkdir()
        self.repo.mkdir()
        root = Path(__file__).resolve().parents[1]
        shutil.copytree(root / "lever", self.repo / "lever")
        shutil.copy(root / "install.py", self.repo)
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        for key in ("CLAUDE_CONFIG_DIR", "CODEX_HOME", "LEVER_DB", "LEVER_PROJECT"):
            self.env.pop(key, None)
        self.shared = self.home / ".agents/skills/lever"
        self.claude = self.home / ".claude/skills/lever"
        self.agy = self.home / ".gemini/config/skills/lever"
        self.bin = self.home / ".local/bin/lever"

    def install(self, *hosts, fails=False):
        p = subprocess.run(
            [sys.executable, self.repo / "install.py", *hosts],
            cwd=self.home,
            env=self.env,
            text=True,
            capture_output=True,
        )
        self.assertEqual(p.returncode == 0, not fails, p.stdout + p.stderr)
        if fails:
            self.assertNotIn("Traceback", p.stderr)

    def test_discovery_reinstall_and_shared_memory(self):
        self.install("codex", "claude", "antigravity")
        self.install("all")
        shutil.rmtree(self.repo)
        for target in (self.shared, self.claude, self.agy):
            self.assertTrue((target / "SKILL.md").is_file())
            self.assertTrue((target / "references/memory.md").is_file())

        def run(exe, *args):
            return subprocess.check_output(
                [exe, *args], cwd=self.home, env=self.env, text=True
            )

        self.assertIn("task 1", run(self.bin, "start", "Review exports"))
        self.assertIn(
            "Review exports", run(self.claude / "scripts/lever", "find", "--tasks")
        )
        self.assertIn(
            "Review exports", run(self.agy / "scripts/lever", "find", "--tasks")
        )

    def test_gemini_and_custom_claude_paths(self):
        self.install("gemini")
        self.assertTrue((self.shared / "SKILL.md").is_file())
        self.assertFalse(self.claude.exists())
        self.env["CLAUDE_CONFIG_DIR"] = str(self.home / "custom")
        self.install("claude")
        self.assertTrue((self.home / "custom/skills/lever/SKILL.md").is_file())

    def test_unrelated_install_and_broken_links_are_preserved(self):
        self.claude.mkdir(parents=True)
        marker = self.claude / "SKILL.md"
        marker.write_text("mine")
        self.install("all", fails=True)
        self.assertEqual(marker.read_text(), "mine")
        self.assertFalse(self.shared.exists())
        self.bin.parent.mkdir(parents=True, exist_ok=True)
        self.bin.symlink_to("other-program")
        self.install("codex", fails=True)
        self.assertEqual(os.readlink(self.bin), "other-program")

    def test_update_preserves_database_and_rejects_local_edits(self):
        self.install("claude")
        db = self.home / ".local/share/lever/lessons.sqlite3"
        db.parent.mkdir(parents=True, exist_ok=True)
        db.write_bytes(b"do not touch")
        source = self.repo / "lever/SKILL.md"
        source.write_text(source.read_text() + "\nNew behavior.\n")
        self.install("claude")
        self.assertIn("New behavior.", (self.claude / "SKILL.md").read_text())
        self.assertEqual(db.read_bytes(), b"do not touch")
        (self.claude / "SKILL.md").write_text("local changes")
        self.install("claude", fails=True)
        self.assertEqual((self.claude / "SKILL.md").read_text(), "local changes")
