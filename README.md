# cw — Codex Worktree Helper

`cw` keeps your Codex projects organised by wrapping Git worktrees in a light
set of automation. It creates disposable workspaces on demand, launches the
Codex CLI with sensible defaults, keeps editor integrations tidy, and now pipes
`cw unfinished` through `more -S` so long listings stay readable.

## Why developers use cw
- **Fast spin-up** – `cw <name>` creates a fresh worktree, checks out a branch
  (default `codex/<name>`), and launches Codex or any command you pass.
- **Shared state** – optional `.env` replication and `node_modules` symlinks
  keep worktrees consistent without copy/paste.
- **Team friendly hygiene** – `cw unfinished` surfaces dirty or unmerged
  worktrees and highlights why they still need attention.
- **Shell-native UX** – completions, MRU ordering, and portable wrapper script
  make `cw` feel like a built-in tool.

## Quick start
1. Clone this repository wherever you keep your tooling.
2. Make sure Python 3.9+ is available as `python3` (override with
   `CW_PYTHON_BIN` if needed).
3. Point your shell at the wrapper (usually from `~/.zprofile` or `~/.zshrc`):

   ```zsh
   source /path/to/codex-worktrees/cw.sh
   ```

4. Reload your shell or source the file manually. The `cw` function will now be
   available in that shell session.

Tip: add this repository to your `PATH` or create a symlink so `cw.py` can
always be located by the wrapper, especially if you relocate the directory.

## Everyday commands

| Command | What it does | Useful options |
| --- | --- | --- |
| `cw <name>` | Ensure a worktree exists, then launch Codex in it. | `--cmd`, `--no-defaults` |
| `cw <name> <command...>` | Run any command within the managed worktree. | `--repo` to target another repo |
| `cw create <name>` | Proactively create the worktree and branch. | `--branch-prefix` via env |
| `cw edit <name>` | Open the worktree in your preferred editor. | `CW_EDITOR_CMD` overrides detection |
| `cw list` | Show managed worktrees for the current repo. | `--all`, `--json` |
| `cw unfinished` | Audit dirty/ahead/unmerged worktrees. | `--all`, `--json`, `--no-pager` |
| `cw prune-stale` | Remove worktrees inactive for N days (dry-run first). | `--days`, `--all`, `--yes`, `--verbose` |
| `cw auto-commit-push <name>` | Launch Codex with a scripted “review → commit → sync → push” prompt. | `--target`, `--cmd`, `--feed` |

## Auto-commit-push flow

`cw auto-commit-push` prepares a Codex prompt that follows the safest fast-forward-only flow for Codetrees:

- Stage everything you intend to commit and craft a Conventional Commits message that explains the "why".
- Fetch and rebase against `origin/<target>` (defaults to `origin/main`) so the worktree stays aligned with Codetrees' mainline before you attempt to merge.
- If you are already on the target branch, the prompt sticks to `git pull --rebase` and a fast-forward push. Otherwise it checks out the target branch, fast-forward merges your feature, and pushes without ever rewriting history.
- Force pushes are explicitly disallowed; the prompt tells Codex to stop and ask instead, which mirrors how we work with Codetrees.

Because `cw` automatically fast-forward pulls `main` when the repo is clean, the prompt's `git fetch` / `git pull --ff-only` steps succeed without extra setup.

All commands accept `--repo /path/to/repo` when you need to operate outside the
current Git repository.

## Worktree hygiene with `cw unfinished`

The `unfinished` report highlights worktrees that still need attention (dirty
files, not merged to the main branch, or ahead of upstream). By default the
output now streams through `more -S`, giving you a pager with horizontal
scrolling that mirrors the manual `cw unfinished | more -S` workflow. Each row
now includes an **Updated** timestamp sourced from the newest dirty file or
commit so you can triage the oldest work first. Results are sorted by that
timestamp and cached per repository, making repeated runs (and shell
completion) fast even in large repositories.

- Use `cw unfinished --no-pager` if you prefer raw stdout.
- Set `CW_UNFINISHED_PAGER` to change or disable the pager entirely; assign an
  empty string to switch it off globally, or another command such as
  `less -FRX`.
- JSON output always bypasses the pager for easy automation.
- JSON now exposes `updated_epoch` and `updated_iso` if you want to post-process
  the timing information programmatically.

## Automated cleanup

Run `cw prune-stale` to clear out inactive worktrees. The command defaults to a
dry run so you can see what would be deleted; pass `--yes` to apply. By default
it looks for worktrees whose last activity (commit, usage, or filesystem touch)
is older than 30 days and that are clean, fully merged into `origin/main`, and
not ahead of their upstream.

For periodic cleanup across every managed repository, add a cron entry that
calls the wrapper directly. Example for a weekly sweep every Sunday at 03:30:

```
30 3 * * 0 /usr/bin/env zsh -lc 'source /path/to/codex-worktrees/cw.sh && cw prune-stale --all --yes --days 30'
```

Adjust the schedule, shell path, and base directory as needed. The cron job will
skip any worktree that is dirty, ahead of upstream, locked, or not yet merged
into the target main branch, so it remains safe to run unattended.

## Shell integration details
- The wrapper sets up a `cw` shell function, resolves `cw.py`, and passes all
  arguments through to Python.
- zsh completions are registered automatically when `compinit` has been run; we
  provide MRU ordering so the worktrees you touched most recently appear first.
- If the repo contains a top-level `node_modules`, cw symlinks it into each new
  worktree to avoid repeated installs. Set `CW_LINK_NODE_MODULES=0` to skip.

## Environment copy support

When you enter a worktree (`cw <name>`, `cw edit`, `cw exec`, etc.), cw copies
`.env` files so your auxiliary environments stay consistent:

- Set `CW_ENV_RECURSIVE=1` to scan nested folders (skips common build/vendor
  directories).
- List additional patterns with `CW_ENV_PATTERNS` (comma-separated); defaults
  to `.env,.env.*`.
- Control overwrites with `CW_ENV_OVERWRITE=1` (defaults to preserving existing
  targets).
- Exclude noisy directories by tweaking `CW_ENV_EXCLUDES` (defaults to
  `.git,node_modules,dist,build,.next,out,target,venv,.venv`).

## Configuration reference

| Variable | Purpose | Default |
| --- | --- | --- |
| `CW_BASE_DIR` | Root directory for all managed worktrees. | `~/Desktop/Development/worktrees` |
| `CW_BRANCH_PREFIX` | Branch prefix when creating new worktrees. | `codex/` |
| `CW_CODEX_CMD` | Command used when launching Codex. | `codex --dangerously-bypass-approvals-and-sandbox` |
| `CW_EDITOR_CMD` | Command template for `cw edit` (use `{path}` placeholder). | auto-detect (`cursor`, `edit`, `code`) |
| `CW_PYTHON_BIN` | Python binary the wrapper should invoke. | `python3` |
| `CW_LINK_NODE_MODULES` | Toggle automatic symlinking of `node_modules`. | `1` |
| `CW_COPY_ENV` | Toggle copying `.env` files. | `1` |
| `CW_CODEX_EXEC_STRIP` | Flags to strip when wrapping `codex exec`. | empty |

Pro tip: because the wrapper sources a function, any environment variables you
set before running `cw` (for example in `.zshrc`) are visible to both the shell
wrapper and the Python helper.

## Troubleshooting
- Run `cw config` to confirm the effective configuration and which binary the
  wrapper resolved.
- If completions do not load, ensure `autoload -Uz compinit && compinit` is in
  your shell startup before sourcing `cw.sh`.
- Use `cw list --json` or `cw unfinished --json` when scripting on top of cw.

## Contributing
Pull requests are welcome. The repo is intentionally lightweight—run
`python -m compileall cw.py` or your editor's linting to check for regressions,
and prefer small, focused changes so worktree migrations remain seamless.
