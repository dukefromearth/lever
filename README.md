# Lever

**Remember the choice you would make differently.** Start while the original plan still looks reasonable. When the result surprises you, work backward to the first clue that could have changed that plan.

In a real CLI investigation, a newly added command stayed invisible until restart. The tempting answer was to rewrite cache invalidation. The catalog already refreshed correctly. An outer caller kept its first answer forever. The useful lesson was to compare the live caller with its source before changing either. An intentional snapshot should still stay frozen.

That distinction matters over time. A filename can move. A rule to remove caches would break other workflows. The comparison still helps.

## Install

For a personal installation on macOS or Linux, use Git and Python 3.9+ with SQLite FTS5.

```sh
git clone https://github.com/dukefromearth/lever.git
cd lever
./install.sh all
```

Or select hosts, for example `./install.sh codex claude antigravity`. Running `./install.sh` without arguments selects Codex. The installer registers the skill with existing agent tools. It doesn't install the host applications.

| Local host | Installer argument | Discovery location | Use |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `codex` | `~/.agents/skills/lever` | `$lever` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude` | `~/.claude/skills/lever` or the corresponding directory under `CLAUDE_CONFIG_DIR` | `/lever` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `gemini` | `~/.agents/skills/lever` | Ask Gemini to use Lever. Verify with `gemini skills list --all`. |
| [Antigravity](https://antigravity.google/docs/skills/) | `antigravity` | `~/.gemini/config/skills/lever` | `/lever` in the CLI, or ask the app to use Lever |

Codex and Gemini CLI share a discovery path. Other agents that read that path may also see the skill. The Antigravity registration covers its App, CLI and standalone IDE. Start a fresh session after installation. These are local registrations. Cloud sessions and Claude Cowork have their own skill settings.

The installer links each selected host and `~/.local/bin/lever` to one managed copy in `~/.local/share/lever/skill`. Keep `~/.local/bin` on PATH for `lever --help`. The checkout can be removed after installation. To update, pull the repository with `git pull --ff-only` and rerun the same installer. It checks for conflicting paths and local edits. If migrating from an earlier manual install, first move only the old skill folder and CLI link to a backup. Leave the database alone.

**Native or manual setup.** The [lever](lever/) directory is a self-contained Agent Skill. Gemini CLI can also install it directly with `gemini skills install https://github.com/dukefromearth/lever.git --path lever`. For other hosts, copy the entire folder into the host's skills directory. These methods omit the global CLI link. Run `python3 /path/to/lever/scripts/lever --help` from the target project. Use one installation method per host to avoid duplicate entries.

**Removal.** Remove only the installer-created links from the table. Removing the shared link affects both Codex and Gemini. Once no hosts use it, remove the CLI link and managed skill folder. The database stays separate.

## Dashboard

```sh
lever dashboard
```

Opens a read-only dashboard for all projects in your local store. Filter by project, agent and time. Select a row to inspect a lesson, task or call. The page refreshes every 15 seconds while visible. Stop the server with Ctrl+C. Use `--no-open` to print the private loopback URL without launching a browser, or `--port 8765` for a fixed port. No extra packages or external services are needed.

- **Calls** count starts, saves, logs and recorded lookups. A lookup is an explicit `find` or `show`. Earlier versions recorded only starts, saves and logs. Lookup recording is best effort and skips search text. Set `LEVER_NO_TRACK=1` to skip recording lookups.
- **Agents** identify the task owner for starts, saves and logs, and the caller for lookups. Antigravity is grouped with Gemini. Unidentified clients appear as Unknown. Set `LEVER_AGENT` to supply a label.
- **Helped** and **Hurt** count reported outcomes in the selection. Lessons and tasks include those with matching activity, even when created earlier. Search, scope and status refine the table.

## Use it

Try `$lever Investigate why a newly added command needs a restart.` in Codex or the same request with `/lever` in Claude Code. The [skill](lever/SKILL.md) carries the disposition and the [memory guide](lever/references/memory.md) covers the occasional write. Only an agent that uses the skill or calls the CLI participates. There is no background capture or automatic rewriting of instructions.

The first call records a short, private task description and retrieves related work. An agent can finish without saving a lesson. [Six paired examples](lever/references/lessons.md) show how to capture the judgment behind a fix. The following example uses a fresh database.

```sh
lever start 'Investigate stale commands in a running CLI by checking cache invalidation'
lever save 'Open session misses an updated command' \
  'Compare live dispatch with a fresh catalog before changing invalidation. Preserve intentional snapshots.' \
  'The catalog had refreshed. A caller held the first result.' --task 1
lever start 'Investigate an outdated command list in completion'
lever show 1
lever log 1 helped 'The comparison isolated a second stale caller without rewriting the catalog.' --task 2
```

Use the actual task and lesson IDs printed by the CLI. The last line illustrates a hypothetical later observation. Record only what happened.

| Need | Command |
| --- | --- |
| See active cues or search a constraint | `lever find` or `lever find cache dispatch` |
| Spot repeated work, even with no lesson | `lever find --tasks dispatch` |
| Read the original reasoning and contrary evidence | `lever show ID` |
| Record a recurrence, benefit, harm or change of status | `lever log ID seen 'evidence' --task T` with `seen`, `helped`, `hurt`, `retire` or `restore` |
| Recover a retired idea | `lever find --retired` |

## What travels

- **Project** is the default. The Git common directory joins linked worktrees. Outside Git the current directory is the boundary. Set `LEVER_PROJECT` to a stable, unique name to join separate folders intentionally.
- **User** holds a stated personal priority and the context where it applies. **General** holds a method that makes sense independently of a particular person or repository. Use `--scope user` or `--scope general` on both save and log. These cues and their evidence are visible across projects. Task summaries remain local to their project.
- Keep sensitive details out of all inputs, including command history. The private SQLite file defaults to `~/.local/share/lever/lessons.sqlite3` and is created at first start. Override it with `LEVER_DB` for isolation. Scopes filter recall within one account. Separate databases are appropriate for different trust boundaries. Retirement preserves history.

Startup previews up to five cues and five earlier tasks. It matches words and can include personal context. Task search uses SQLite full-text ranking. Lesson search matches any case-insensitive fragment and favors more matching terms, then recurrence and recency. Review meanings yourself. A shared word can hide opposite requirements.

`sessions` counts distinct known observation sessions, excluding retirement and restoration. Session identity comes from `LEVER_SESSION`, then `CODEX_THREAD_ID`, `CODEX_SESSION_ID` or `CLAUDE_CODE_SESSION_ID`. Unknown sessions contribute no count. Help and harm are reported observations. Neither counts nor age automatically promote or retire a lesson.

## Run and verify

Use Python 3.9+ with SQLite FTS5 on macOS or Linux. Git enables repository detection. No service, credentials or runtime packages are needed.

- `make run` shows CLI help. Run `./lever/scripts/lever` directly from this directory for local development.
- `make test` exercises the CLI in temporary databases. `make check` also runs Ruff and mypy. [CI](.github/workflows/check.yml) pins the development tools.
- `make install HOSTS='codex claude antigravity'` calls the installer for the selected hosts.

[Research and design decisions](docs/research.md) · [Behavioral trials and limitations](docs/validation.md)
