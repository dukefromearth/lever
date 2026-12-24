#!/usr/bin/env python3
"""Install one local skill with stable links for the selected agents."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import sqlite3
import sys
from tempfile import TemporaryDirectory


HOME = Path.home()
STORE = HOME / ".local/share/lever"
SKILL = STORE / "skill"
SHARED = HOME / ".agents/skills/lever"
HOSTS = {
    "codex": SHARED,
    "gemini": SHARED,
    "claude": Path(os.getenv("CLAUDE_CONFIG_DIR") or HOME / ".claude")
    .expanduser()
    .absolute()
    / "skills/lever",
    "antigravity": HOME / ".gemini/config/skills/lever",
}


def fingerprint(root):
    digest = hashlib.sha256()
    for item in sorted(root.rglob("*")):
        if item.is_symlink():
            raise ValueError(f"Unexpected link in skill: {item}")
        if item.is_file() and item != root / ".lever-install":
            digest.update(item.relative_to(root).as_posix().encode() + b"\0")
            digest.update(hashlib.sha256(item.read_bytes()).digest())
    return digest.hexdigest()


def install_skill():
    if SKILL.is_symlink():
        raise ValueError(f"Refusing to replace link: {SKILL}")
    source = Path(__file__).resolve().parent / "lever"
    version = fingerprint(source)
    if SKILL.exists():
        marker = SKILL / ".lever-install"
        if not marker.is_file() or marker.read_text() != fingerprint(SKILL):
            raise ValueError(f"Unmanaged or modified skill, leaving it intact: {SKILL}")
        if marker.read_text() == version:
            return
    STORE.mkdir(mode=0o700, parents=True, exist_ok=True)
    with TemporaryDirectory(dir=STORE) as tmp:
        stage, backup = Path(tmp) / "new", Path(tmp) / "old"
        shutil.copytree(source, stage)
        (stage / "scripts/lever").chmod(0o755)
        (stage / ".lever-install").write_text(version)
        if SKILL.exists():
            SKILL.rename(backup)
        try:
            stage.rename(SKILL)
        except OSError:
            if backup.exists():
                backup.rename(SKILL)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hosts", nargs="+", choices=[*HOSTS, "all"])
    args = parser.parse_args(sys.argv[1:] or ["codex"])
    if sys.version_info < (3, 9):
        sys.exit("Use Python 3.9 or newer")
    with sqlite3.connect(":memory:") as probe:
        probe.execute("CREATE VIRTUAL TABLE probe USING fts5(text)")
    hosts = HOSTS if "all" in args.hosts else args.hosts
    links = {HOSTS[name]: SKILL for name in hosts}
    links[HOME / ".local/bin/lever"] = SKILL / "scripts/lever"
    # GOTCHA: Path.exists() alone treats dangling links as free names.
    for link, target in links.items():
        if link.is_symlink() and os.readlink(link) == str(target):
            continue
        if link.exists() or link.is_symlink():
            raise ValueError(f"Already exists, leaving all destinations alone: {link}")
    install_skill()
    for link, target in links.items():
        link.parent.mkdir(parents=True, exist_ok=True)
        if not link.is_symlink():
            link.symlink_to(target, target_is_directory=target == SKILL)
        print(link)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as error:
        sys.exit(f"install: {error}")
