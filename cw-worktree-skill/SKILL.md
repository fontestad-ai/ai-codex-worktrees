---
name: cw-worktree-skill
description: Comprehensive skill for managing git worktrees using the cw (Codex Worktree) helper tool. Provides commands, automation, and workflows for efficient worktree management, cleanup, and git operations.
version: 1.0.0
author: Claude Code Skill System
license: Apache-2.0
allowed-tools: [Bash, Read, Write, Edit, Grep, Glob]
---

# cw — Codex Worktree Helper Skill

This skill provides comprehensive support for the `cw` (Codex Worktree) helper tool, which manages git worktrees with automation, sensible defaults, and team-friendly hygiene practices.

## Overview

The `cw` tool keeps Codex/Claude Code projects organized by wrapping Git worktrees in a light set of automation. It creates disposable workspaces on demand, launches Claude Code with sensible defaults, and maintains clean worktree hygiene.

## Core Capabilities

### 1. Worktree Management
- **Fast Spin-up**: Create fresh worktrees with automatic branch creation
- **Shared State**: Optional `.env` replication and `node_modules` symlinks
- **Team Hygiene**: Surface dirty or unmerged worktrees
- **Shell Integration**: Completions, MRU ordering, portable wrapper

### 2. Key Features
- Centralized worktree organization under configurable base directory
- Automatic branch creation with customizable prefixes (default: `codex/`)
- Smart main branch updates (auto-pull when clean)
- Usage tracking for recency-sorted completions
- Comprehensive unfinished worktree auditing with caching
- Automated stale worktree pruning with safety checks

## Command Reference

### Creating and Managing Worktrees

#### `cw <name>` or `cw auto <name>`
**Purpose**: Ensure a worktree exists, then launch Claude Code inside it.

**Behavior**:
- Creates worktree if it doesn't exist
- Checks out branch (default: `codex/<name>`)
- Launches Claude Code with default flags
- Updates main branch if repo is clean

**Options**:
- `--branch <name>`: Explicit branch name
- `--start <point>`: Starting point for new branch
- `--force`: Pass --force to git worktree add
- `--no-track`: Disable automatic tracking of origin/<branch>
- `--cmd <command>`: Override Codex command
- `--no-defaults`: Ignore default Codex options

**Examples**:
```bash
# Create/open worktree for feature work
cw feature-auth

# Create with explicit branch name
cw my-work --branch feature/authentication

# Create from specific starting point
cw bugfix --start v1.2.0

# Launch with custom command
cw review --cmd "codex --readonly"
```

#### `cw create <name> [<name>...]`
**Purpose**: Proactively create one or more worktrees without launching.

**Use Cases**:
- Batch worktree creation
- CI/CD pipeline preparation
- Team workspace setup

**Examples**:
```bash
# Create single worktree
cw create feature-x

# Create multiple worktrees
cw create feature-a feature-b feature-c

# Create with explicit branch
cw create hotfix --branch hotfix/critical-bug
```

#### `cw edit <name>` or `cw cursor <name>`
**Purpose**: Open worktree in preferred editor (cursor, edit, or code).

**Behavior**:
- Creates worktree if needed
- Opens in auto-detected or configured editor
- Records usage for recency tracking

**Configuration**:
```bash
export CW_EDITOR_CMD="cursor {path}"
export CW_EDITOR_CMD="code {path} --new-window"
```

**Examples**:
```bash
# Open in default editor
cw edit my-feature

# Open with custom editor
cw edit my-feature --cmd "code {path}"
```

#### `cw exec <name> <command...>`
**Purpose**: Run any command within a managed worktree.

**Examples**:
```bash
# Run tests in worktree
cw exec feature-x npm test

# Check worktree status
cw exec feature-x git status

# Build in worktree
cw exec feature-x npm run build
```

#### `cw cd <name>`
**Purpose**: Change directory to worktree (shell wrapper feature).

**Note**: This must be used through the shell wrapper, not the Python script directly.

```bash
# Navigate to worktree
cw cd feature-x

# Alternative: `cw <name> cd`
cw feature-x cd
```

### Listing and Discovery

#### `cw list`
**Purpose**: Show managed worktrees for the current repository.

**Output Columns**:
- NAME: Worktree identifier
- BRANCH: Git branch name
- HEAD: Short commit SHA
- PATH: Filesystem location
- STATUS: Flags (detached, locked, prunable)

**Options**:
- `--all`: List worktrees across all repositories
- `--json`: Output in JSON format
- `--repo <path>`: Target specific repository

**Examples**:
```bash
# List current repo worktrees
cw list

# List all managed worktrees
cw list --all

# JSON output for scripting
cw list --json
```

#### `cw unfinished`
**Purpose**: Audit dirty, ahead, or unmerged worktrees.

**Reasons Tracked**:
- `dirty`: Uncommitted changes
- `not-merged-to-origin/main`: Not merged to main branch
- `ahead-of-upstream`: Local commits not pushed
- `no-origin-main`: Cannot determine merge status

**Output Columns**:
- NAME, BRANCH, HEAD, UPDATED, PATH, REASONS

**Features**:
- Results sorted by last activity (oldest first)
- Cached per repository for performance
- Pipes through `more -S` by default for horizontal scrolling

**Options**:
- `--all`: Check all repositories
- `--json`: JSON output
- `--main <branch>`: Override default main branch
- `--no-pager`: Disable pager, print to stdout

**Configuration**:
```bash
# Disable pager globally
export CW_UNFINISHED_PAGER=""

# Use different pager
export CW_UNFINISHED_PAGER="less -FRX"
```

**Examples**:
```bash
# Check unfinished work in current repo
cw unfinished

# Check all repositories
cw unfinished --all

# Target specific main branch
cw unfinished --main master

# Raw output without pager
cw unfinished --no-pager
```

### Cleanup and Maintenance

#### `cw prune-stale`
**Purpose**: Remove inactive worktrees older than N days.

**Safety Features**:
- Dry-run by default (must use `--yes` to actually delete)
- Only removes worktrees that are:
  - Clean (no uncommitted changes)
  - Fully merged into main branch
  - Not ahead of upstream
  - Not locked
  - Not in current use
  - Older than threshold

**Options**:
- `--days <N>`: Minimum age in days (default: 30)
- `--yes`: Actually remove (otherwise dry-run)
- `--all`: Scan all repositories
- `--main <branch>`: Override default main branch
- `--verbose`: Show skip reasons and details
- `--force`: Pass --force to git worktree remove

**Examples**:
```bash
# Dry-run: see what would be deleted
cw prune-stale

# Dry-run with 60-day threshold
cw prune-stale --days 60

# Actually delete stale worktrees
cw prune-stale --days 30 --yes

# Prune across all repos with details
cw prune-stale --all --yes --verbose

# Force removal of locked worktrees
cw prune-stale --yes --force
```

**Cron Setup** (weekly cleanup on Sundays at 03:30):
```bash
30 3 * * 0 /usr/bin/env zsh -lc 'source /path/to/codex-worktrees/cw.sh && cw prune-stale --all --yes --days 30'
```

#### `cw remove <name> [<name>...]`
**Purpose**: Remove one or more specific worktrees.

**Options**:
- `--force`: Force remove the worktree directory

**Examples**:
```bash
# Remove single worktree
cw remove old-feature

# Remove multiple worktrees
cw remove feature-a feature-b feature-c

# Force removal
cw remove stuck-worktree --force
```

### Advanced Workflows

#### `cw auto-commit-push <name>` or `cw acp <name>`
**Purpose**: Launch Claude Code with prepared prompt for automated commit-push workflow.

**Workflow Steps**:
1. **Review**: Inspect status and staged changes
2. **Stage**: Add intended changes (typically all)
3. **Commit**: Craft Conventional Commits message
4. **Sync**: Fetch and rebase against origin/main
5. **Push**: Fast-forward merge to main and push (no force pushes)
6. **Verify**: Show post-push summary

**Safety Policies**:
- No force pushes allowed
- No history rewrites (git reset --hard)
- Fast-forward only merges
- Asks before conflicts or non-FF pushes

**Options**:
- `--target <branch>`: Target main branch (default: auto-detect)
- `--feed`: Feed prompt via stdin (interactive mode)
- `--cmd <command>`: Override Codex command
- `--no-defaults`: Minimal command options

**Prompt Location**: Saved to `.cw-acp-prompt.txt` in worktree

**Examples**:
```bash
# Standard auto-commit-push
cw acp my-feature

# Target specific main branch
cw acp my-feature --target develop

# Interactive mode with stdin feed
cw acp my-feature --feed

# Alternative: direct invocation from worktree
cw my-feature acp
```

#### `cw launch <name>` or `cw codex <name>`
**Purpose**: Launch Claude Code in an existing worktree.

**Difference from `cw auto`**: Only works with existing worktrees, doesn't create new ones.

**Examples**:
```bash
# Launch in existing worktree
cw launch my-feature

# Launch with custom command
cw launch my-feature --cmd "codex --readonly"
```

#### `cw path <name>`
**Purpose**: Resolve and print the filesystem path for a worktree.

**Use Cases**:
- Scripting and automation
- Shell integration
- External tool integration

**Examples**:
```bash
# Get worktree path
cw path my-feature

# Use in scripts
WORKTREE_PATH=$(cw path my-feature)
cd "$WORKTREE_PATH"

# Open in external tool
code "$(cw path my-feature)"
```

#### `cw config`
**Purpose**: Show effective cw configuration.

**Output**:
```json
{
  "base_dir": "/Users/you/Desktop/Development/worktrees",
  "branch_prefix": "codex/",
  "codex_cmd": "codex --dangerously-bypass-approvals-and-sandbox",
  "codex_exec_strip": ""
}
```

## Configuration

### Environment Variables

#### Core Configuration
- `CW_BASE_DIR`: Root directory for all managed worktrees
  - Default: `~/Desktop/Development/worktrees`

- `CW_BRANCH_PREFIX`: Branch prefix when creating new worktrees
  - Default: `codex/`

- `CW_CODEX_CMD`: Command used when launching Codex
  - Default: `codex --dangerously-bypass-approvals-and-sandbox`

#### Editor Configuration
- `CW_EDITOR_CMD`: Command template for `cw edit` (use `{path}` placeholder)
  - Default: auto-detect (`cursor`, `edit`, `code`)
  - Example: `cursor {path}`, `code {path} --new-window`

#### Execution
- `CW_PYTHON_BIN`: Python binary the wrapper should invoke
  - Default: `python3`

- `CW_CODEX_EXEC_STRIP`: Flags to strip when wrapping `codex exec`
  - Default: empty

#### Features
- `CW_LINK_NODE_MODULES`: Toggle automatic symlinking of `node_modules`
  - Default: `1` (enabled)

- `CW_COPY_ENV`: Toggle copying `.env` files
  - Default: `1` (enabled)

#### Environment File Handling
- `CW_ENV_PATTERNS`: CSV patterns for env files
  - Default: `.env,.env.*`

- `CW_ENV_RECURSIVE`: Search nested folders for env files
  - Default: `0` (disabled)

- `CW_ENV_OVERWRITE`: Overwrite existing env files in worktrees
  - Default: `0` (preserve existing)

- `CW_ENV_EXCLUDES`: CSV directories to skip when recursive
  - Default: `.git,node_modules,dist,build,.next,out,target,venv,.venv`

#### Unfinished Command
- `CW_UNFINISHED_PAGER`: Pager for unfinished command output
  - Default: `more -S`
  - Set to empty string to disable

#### Maintenance
- `CW_SKIP_AUTO_PULL`: Skip automatic main branch updates
  - Default: unset (auto-pull enabled)
  - Set to `1`, `true`, `yes`, or `on` to disable

## Shell Integration

### Setup (zsh)

Add to `~/.zprofile` or `~/.zshrc`:

```bash
source /path/to/codex-worktrees/cw.sh
```

### Completions

The shell wrapper provides:
- Command name completion
- Worktree name completion (MRU ordered)
- Option/flag completion
- Subcommand completion

### Configuration Example

```bash
# ~/.zshrc or ~/.zprofile

# Custom base directory
export CW_BASE_DIR="~/projects/worktrees"

# Custom branch prefix
export CW_BRANCH_PREFIX="claude/"

# Custom editor
export CW_EDITOR_CMD="cursor {path}"

# Enable recursive env file search
export CW_ENV_RECURSIVE=1
export CW_ENV_OVERWRITE=1

# Disable node_modules symlinking
export CW_LINK_NODE_MODULES=0

# Source the cw wrapper
source ~/tools/codex-worktrees/cw.sh
```

## Best Practices

### Workflow Patterns

#### 1. Feature Development
```bash
# Start new feature
cw feature-auth

# ... work on feature ...

# Review unfinished work
cw unfinished

# Commit and push when ready
cw acp feature-auth
```

#### 2. Code Review
```bash
# Create review worktree from PR branch
cw review-pr-123 --branch pull/123/head --no-track

# Open in editor for review
cw edit review-pr-123

# Clean up when done
cw remove review-pr-123
```

#### 3. Hotfix
```bash
# Create hotfix from production tag
cw hotfix-critical --start v1.2.0 --branch hotfix/critical-bug

# ... apply fix ...

# Fast-track to production
cw acp hotfix-critical --target main
```

#### 4. Experimentation
```bash
# Create experimental worktree
cw experiment-refactor

# ... try different approaches ...

# If successful, integrate
cw acp experiment-refactor

# If unsuccessful, just delete
cw remove experiment-refactor
```

#### 5. Maintenance
```bash
# Daily: check unfinished work
cw unfinished

# Weekly: list all worktrees
cw list --all

# Monthly: cleanup stale worktrees
cw prune-stale --days 30 --yes --verbose
```

### Team Collaboration

#### Shared Configuration
Create `.cw-config.sh` in repository root:

```bash
#!/bin/bash
# Team-wide cw configuration

export CW_BRANCH_PREFIX="team/"
export CW_BASE_DIR="${HOME}/team-worktrees"
export CW_COPY_ENV=1
export CW_ENV_PATTERNS=".env,.env.local,.env.*.local"

# Source in team member shells
# Add to README: "source .cw-config.sh before using cw"
```

#### Branch Naming Convention
```bash
# Set team prefix
export CW_BRANCH_PREFIX="team/${USER}/"

# Now cw creates: team/alice/feature-name
cw my-feature
```

#### Automated Cleanup
Team-wide cron job for shared systems:

```bash
# /etc/cron.weekly/cw-cleanup
#!/bin/bash
/usr/bin/env zsh -lc 'source /opt/cw/cw.sh && cw prune-stale --all --yes --days 14 --verbose' 2>&1 | logger -t cw-cleanup
```

## Troubleshooting

### Common Issues

#### Issue: Worktree creation fails
```bash
# Check repository status
git worktree list

# Check for existing branch conflicts
git branch --all | grep <name>

# Use --force if needed
cw create <name> --force
```

#### Issue: Editor not detected
```bash
# Check configured editor
cw config

# Set explicit editor
export CW_EDITOR_CMD="cursor {path}"
cw edit <name>

# Or use --cmd flag
cw edit <name> --cmd "code {path}"
```

#### Issue: Completions not working
```bash
# Ensure compinit is loaded first
autoload -Uz compinit && compinit

# Then source cw.sh
source /path/to/cw.sh

# Verify function is loaded
type cw
```

#### Issue: Main branch auto-update failing
```bash
# Check for uncommitted changes
git status

# Check remote connectivity
git fetch origin

# Disable auto-update if needed
export CW_SKIP_AUTO_PULL=1
```

#### Issue: Unfinished cache stale
```bash
# Cache location
~/.cache/cw/<repo-slug>/.cw-unfinished-cache.json

# Force refresh by deleting cache
rm ~/.cache/cw/*/.*-cache.json

# Or just run unfinished command (auto-refreshes)
cw unfinished
```

## Integration with Claude Code

### Custom Slash Commands

The cw tool integrates seamlessly with Claude Code custom slash commands. Example commands are provided in the `commands/` directory:

- `/cw-create`: Create new worktree with interactive prompts
- `/cw-list`: List and analyze worktrees
- `/cw-unfinished`: Check for unfinished work with analysis
- `/cw-prune`: Smart cleanup with recommendations
- `/cw-acp`: Automated commit-push workflow
- `/cw-status`: Comprehensive worktree status report

### Hooks Integration

Custom hooks in `hooks/` directory:

- **PreToolUse**: Validate worktree operations before execution
- **PostToolUse**: Auto-format code after edits
- **SessionStart**: Load worktree context and configuration
- **SessionEnd**: Save work state and generate summary

### Agent Integration

Specialized agents in `agents/` directory:

- **Worktree Planner**: Design worktree organization strategies
- **Cleanup Advisor**: Analyze and recommend cleanup actions
- **Workflow Optimizer**: Suggest workflow improvements

## Advanced Topics

### Repository Structure

```
$CW_BASE_DIR/
└── <repo-slug>/           # One directory per repo
    ├── .cw-meta.json      # Repository metadata
    ├── .cw-usage.json     # Usage tracking for MRU
    ├── .cw-unfinished-cache.json  # Unfinished audit cache
    ├── worktree-1/        # Managed worktrees
    ├── worktree-2/
    └── worktree-3/
```

### Metadata Files

#### .cw-meta.json
```json
{
  "repo_root": "/path/to/original/repo",
  "remote": "git@github.com:user/repo.git",
  "slug": "github.com__user__repo",
  "updated": "2025-11-12T08:00:00Z"
}
```

#### .cw-usage.json
```json
{
  "worktree-name": {
    "last_used": "2025-11-12T08:00:00Z",
    "count": 42
  }
}
```

### Slug Generation

Repository slugs are generated from remote URL or local path:
- Remote: `git@github.com:user/repo.git` → `github.com__user__repo`
- Path: `/Users/you/project` → `Users__you__project`

### Branch Tracking

New branches automatically track `origin/<branch>` if remote branch exists:
```bash
# If origin/feature-x exists, creates tracking branch
cw feature-x

# Disable tracking
cw feature-x --no-track
```

## Additional Resources

### Documentation
- Repository: `/path/to/codex-worktrees/`
- README: `README.md`
- Python Script: `cw.py`
- Shell Wrapper: `cw.sh`

### Support
- Check configuration: `cw config`
- List worktrees: `cw list --all --json`
- Audit unfinished: `cw unfinished --all --json`

### Related Skills
- **git-workflow**: Advanced git operations
- **code-review**: PR review workflows
- **project-management**: Project organization

## Skill Usage Notes

When helping users with cw operations:

1. **Always check current context**: Use `cw list` to see existing worktrees
2. **Verify configuration**: Use `cw config` to check settings
3. **Suggest cleanup**: Remind about `cw unfinished` and `cw prune-stale`
4. **Promote best practices**: Encourage team conventions and automation
5. **Use appropriate commands**: Match command to use case (create vs auto vs edit)
6. **Leverage shell integration**: Use tab completion and `cw cd` for navigation
7. **Check for issues**: Run `cw unfinished` before starting new work
8. **Automate workflows**: Suggest `cw acp` for streamlined git operations

## Version History

- **1.0.0** (2025-11-12): Initial comprehensive skill release
  - Complete command coverage
  - Custom slash commands
  - Hook integration
  - Automated workflows
  - Team collaboration features
