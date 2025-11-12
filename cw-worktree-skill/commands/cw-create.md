---
description: Create new cw worktree with interactive guidance and best practices
allowed-tools: [Bash, Read]
tags: [cw, worktree, git, workflow]
---

# Create New CW Worktree

Let's create a new cw worktree with proper configuration.

## Step 1: Gather Information

Ask the user:
1. **Worktree name**: What should we call this worktree?
2. **Branch name** (optional): Explicit branch name, or use default prefix?
3. **Starting point** (optional): Start from HEAD, a tag, or another branch?
4. **Purpose**: What will you be working on in this worktree?

## Step 2: Validate Input

Before creating:
- Check if worktree name is valid (alphanumeric, hyphens, underscores)
- Verify starting point exists if specified
- Check for naming conflicts with existing worktrees

Run: `cw list` to see existing worktrees

## Step 3: Determine Best Approach

Based on user's needs:

**Quick Start** (most common):
```bash
cw <name>
```

**Explicit Branch**:
```bash
cw create <name> --branch <branch-name>
```

**From Specific Point**:
```bash
cw create <name> --start <tag-or-branch>
```

**Multiple Worktrees** (batch creation):
```bash
cw create <name1> <name2> <name3>
```

## Step 4: Execute Creation

Run the determined command and verify success.

## Step 5: Post-Creation Setup

After successful creation:

1. **Show worktree location**: `cw path <name>`
2. **Verify branch**: Check which branch was created/checked out
3. **Check configuration**: Confirm environment files were copied
4. **Suggest next steps**:
   - `cw <name>` — Launch Claude Code
   - `cw edit <name>` — Open in editor
   - `cw <name> cd` — Navigate to worktree

## Step 6: Best Practices Reminder

Remind user:
- Use descriptive names for worktrees
- Consider branch naming conventions
- Check `cw unfinished` before starting work
- Clean up old worktrees with `cw prune-stale`

## Error Handling

If creation fails:
- Check if branch already exists: `git branch --all | grep <name>`
- Verify repository is clean: `git status`
- Try with `--force` flag if appropriate
- Check for git worktree limitations

## Example Scenarios

**Feature Development**:
```bash
cw feature-authentication
# Creates: worktree with branch codex/feature-authentication
```

**Bug Fix from Specific Version**:
```bash
cw create bugfix-123 --start v1.2.0 --branch hotfix/bug-123
# Creates: worktree from v1.2.0 tag with explicit branch name
```

**Code Review**:
```bash
cw create review-pr-456 --branch pull/456/head --no-track
# Creates: worktree from PR branch without tracking
```

**Experimentation**:
```bash
cw experiment-refactor
# Creates: disposable worktree for trying new approaches
```

Execute the creation and provide clear feedback on success or any issues encountered.
