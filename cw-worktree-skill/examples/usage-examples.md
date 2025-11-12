# CW Worktree Skill - Usage Examples

This document provides practical examples of using the CW Worktree Skill in various scenarios.

## Basic Operations

### Creating Worktrees

#### Simple Feature Development
```bash
# Create and open worktree for new feature
cw feature-auth

# Result:
# - Creates worktree at: ~/worktrees/<repo>/feature-auth/
# - Creates branch: codex/feature-auth
# - Launches Claude Code
```

#### Explicit Branch Name
```bash
# Create with specific branch name
cw my-work --branch feature/user-authentication

# Result:
# - Worktree name: my-work
# - Branch: feature/user-authentication (not codex/my-work)
```

#### From Specific Starting Point
```bash
# Create from production tag for hotfix
cw hotfix-security --start v1.2.0 --branch hotfix/security-patch

# Result:
# - Starts from v1.2.0 tag
# - Creates branch: hotfix/security-patch
```

### Listing and Status

#### List All Worktrees
```bash
# Human-readable format
cw list --all

# JSON format for scripting
cw list --all --json | jq '.[] | .worktrees[].name'
```

#### Check Unfinished Work
```bash
# Current repository only
cw unfinished

# All repositories
cw unfinished --all

# Without pager
cw unfinished --all --no-pager
```

### Cleanup Operations

#### Safe Cleanup (Dry Run)
```bash
# Preview what would be deleted
cw prune-stale --days 30

# Show detailed skip reasons
cw prune-stale --days 30 --verbose
```

#### Execute Cleanup
```bash
# Delete stale worktrees (30+ days)
cw prune-stale --days 30 --yes

# More aggressive (14+ days)
cw prune-stale --days 14 --yes

# Across all repositories
cw prune-stale --all --days 30 --yes
```

## Slash Command Examples

### /cw-create - Interactive Worktree Creation

**Scenario**: Creating a worktree for API development

```
User: /cw-create

Claude: Let's create a new cw worktree with proper configuration.

Step 1: Gather Information
1. Worktree name: What should we call this worktree?

User: api-endpoints

Claude: Great! A few more questions:
2. Branch name (optional): Use default prefix or specify?

User: feature/api-endpoints

Claude:
3. Starting point (optional): Start from HEAD?

User: HEAD

Claude:
4. Purpose: What will you be working on?

User: Implementing new REST API endpoints for user management

Claude: Perfect! Let me create the worktree...

Step 2: Validate Input
Checking existing worktrees...
[Shows cw list output]

Step 3: Execute Creation
Running: cw create api-endpoints --branch feature/api-endpoints

✓ Worktree created successfully!

Step 4: Post-Creation Setup
- Worktree location: /Users/you/worktrees/my-project/api-endpoints
- Branch: feature/api-endpoints
- Environment files copied: .env, .env.local

Suggested next steps:
1. cw api-endpoints — Launch Claude Code
2. cw edit api-endpoints — Open in editor
3. cw api-endpoints cd — Navigate to worktree

Would you like me to open it now?
```

### /cw-status - Comprehensive Status Report

**Scenario**: Weekly status check

```
User: /cw-status

Claude: [Generates comprehensive report]

CW Worktree Status Report
Generated: 2025-11-12 14:30:00

Quick Stats:
- Total Worktrees: 8
- Repositories: 2
- Clean: 5
- Needs Attention: 3
- Ready for Cleanup: 2

ACTIVE WORKTREES (used in last 7 days)
Name              Branch              Last Activity    Status
─────────────────────────────────────────────────────────────
feature-auth      feature/auth        2025-11-11      Clean
api-endpoints     feature/api         2025-11-10      Dirty
review-pr-123     pull/123/head       2025-11-09      Clean

NEEDS ATTENTION
Name              Issue               Details
─────────────────────────────────────────────────────────────
api-endpoints     Uncommitted         5 modified files
feature-old       Not merged          18 commits ahead
debug-session     Stale (35 days)     Last used: 2025-10-08

CLEANUP CANDIDATES
Name              Age      Last Activity    Reason
─────────────────────────────────────────────────────────────
experiment-1      45 days  2025-09-28      Merged & Stale
temp-fix          32 days  2025-10-11      Stale, clean

Overall Health Score: 72/100
Status: Good (Regular maintenance recommended)

Recommendations:
• Commit changes in api-endpoints: cw acp api-endpoints
• Merge or continue feature-old work
• Cleanup 2 stale worktrees: cw prune-stale --days 30 --yes
```

### /cw-cleanup - Interactive Cleanup

**Scenario**: Monthly cleanup routine

```
User: /cw-cleanup

Claude: Interactive assistant to safely clean up stale worktrees.

Step 1: Safety Check
Have you saved and committed all important work?

User: Yes

Claude: Great! Running diagnostic commands...

Step 2: Discovery Phase
[Analyzes all worktrees]

Step 3: Categorize Worktrees

CLEANUP ANALYSIS
════════════════════════════════════════════════════

[A] SAFE TO DELETE AUTOMATICALLY (3 worktrees)
───────────────────────────────────────────────
experiment-old    62d    Merged, clean, stale
temp-debug        45d    Merged, clean, stale
old-feature       38d    Merged, clean, stale

Estimated disk space to free: ~320 MB

[B] REVIEW REQUIRED (2 worktrees)
───────────────────────────────────────────────
feature-partial   21d    Uncommitted changes
api-refactor      25d    Not merged to main

[C] KEEPING (5 worktrees)
───────────────────────────────────────────────
feature-auth      2d     Active development
main-work         1d     Primary worktree
review-pr-123     5d     Recent review

Step 4: Generate Cleanup Plan

Which cleanup approach would you like to use?
1. Automatic Only (Safest) - Remove only category A
2. Interactive Review - Go through each category B
3. Aggressive Cleanup - 14+ days threshold

User: 1

Claude: Executing automatic cleanup...

Preview (dry run):
[Shows what will be deleted]

Proceed? (y/N)

User: y

Claude: [Executes cleanup]

CLEANUP COMPLETED
════════════════════════════════════════════════

Summary:
- Worktrees removed: 3
- Disk space freed: ~320 MB
- Worktrees remaining: 7

Actions Taken:
✓ Removed 3 stale worktrees (30+ days old)

Remaining Worktrees:
[Lists active and category B worktrees]

Recommendations:
- Review feature-partial and api-refactor
- Schedule next cleanup in 2 weeks
```

## Workflow Examples

### Feature Development Workflow

```bash
# 1. Start new feature
cw feature-auth

# 2. Work on feature (in Claude Code)
# ... make changes ...

# 3. Check status during development
cw unfinished

# 4. Commit and push when ready
cw acp feature-auth

# 5. After merge, remove worktree
cw remove feature-auth
```

### Code Review Workflow

```bash
# 1. Create review worktree from PR
cw review-pr-456 --branch pull/456/head --no-track

# 2. Open in editor for review
cw edit review-pr-456

# 3. Review code, add comments
# ...

# 4. Clean up when done
cw remove review-pr-456
```

### Hotfix Workflow

```bash
# 1. Create hotfix from production tag
cw hotfix-critical --start v1.2.0 --branch hotfix/critical-bug

# 2. Apply fix
cw hotfix-critical

# 3. Test fix
cw exec hotfix-critical npm test

# 4. Fast-track to production
cw acp hotfix-critical --target main
```

### Experimentation Workflow

```bash
# 1. Create experimental worktree
cw experiment-refactor

# 2. Try different approaches
# ...

# 3a. If successful, integrate
cw acp experiment-refactor

# 3b. If unsuccessful, just delete
cw remove experiment-refactor
```

## Hook Examples

### Pre-Tool-Use Validation

```bash
# Example 1: Preventing unsafe removal
$ cw remove my-feature
❌ Cannot remove currently active worktree 'my-feature'.
   Please navigate out first.

# Example 2: Warning about force operations
$ cw prune-stale --yes --force
⚠️  Force operation - bypassing safety checks.
```

### Post-Tool-Use Auto-Formatting

```bash
# After editing Python file
[Claude Code edits src/app.py]
✓ Formatted Python file with black: src/app.py

# After editing TypeScript
[Claude Code edits src/components/Button.tsx]
✓ Formatted JS/TS file with prettier: src/components/Button.tsx
```

### Session Start Context Loading

```bash
# Starting Claude Code in worktree
$ cw feature-auth

🔧 CW Worktree Context Loading...
   Worktree: feature-auth
   Repository: my-project
   Branch: feature/authentication
   ✓ Working directory clean
✓ CW Context Loaded

[Claude Code starts]
```

### Session End Summary

```bash
# Exiting Claude Code
[User exits]

════════════════════════════════
CW Worktree Session Summary
════════════════════════════════
Worktree: feature-auth
Branch: feature/authentication

⚠️  Uncommitted Changes: 3 file(s)
M  src/auth/login.py
M  src/auth/register.py
A  tests/test_auth.py

💡 Tip: Use 'cw acp feature-auth' to commit and push

Next Actions:
  • Review work: cw unfinished
  • Commit & push: cw acp feature-auth
════════════════════════════════
```

## Advanced Examples

### Team Configuration

```bash
# .cwrc in repository root
#!/bin/bash
export CW_BRANCH_PREFIX="team/${USER}/"
export CW_BASE_DIR="${HOME}/team-worktrees"
export CW_COPY_ENV=1

# Team members source it
source .cwrc

# Now creates: team/alice/feature-name
cw my-feature
```

### Automated Cleanup Cron

```bash
# Weekly cleanup on Sundays at 3:30 AM
30 3 * * 0 /usr/bin/env zsh -lc 'source ~/.zshrc && cw prune-stale --all --yes --days 30' >> ~/.cw-cleanup.log 2>&1

# Monthly comprehensive cleanup
0 4 1 * * /usr/bin/env zsh -lc 'source ~/.zshrc && python3 ~/.local/bin/cw-analyze.py' >> ~/.cw-monthly-report.log
```

### Custom Workflow Functions

```bash
# Add to ~/.zshrc
cwfeat() { cw create "feature-$1" --branch "feature/$1"; }
cwbug() { cw create "bug-$1" --branch "bugfix/$1"; }
cwrev() { cw create "review-pr-$1" --branch "pull/$1/head" --no-track; }

# Usage
cwfeat authentication      # Creates feature-authentication
cwbug 123                  # Creates bug-123
cwrev 456                  # Creates review-pr-456
```

## Troubleshooting Examples

### Issue: Worktree Creation Fails

```bash
# Check for conflicts
git worktree list
git branch --all | grep feature-name

# Solution: Use force if appropriate
cw create feature-name --force
```

### Issue: Auto-Formatting Not Working

```bash
# Check formatter installation
which black prettier ruff

# Install missing formatters
pip install black ruff
npm install -g prettier

# Verify hook configuration
cat ~/.claude/settings.json | jq '.hooks.PostToolUse'
```

### Issue: Unfinished Cache Stale

```bash
# Delete cache to force refresh
rm ~/.cache/cw/*/.*-cache.json

# Or just run unfinished (auto-refreshes)
cw unfinished
```

## Summary

This document demonstrates the comprehensive functionality of the CW Worktree Skill across various scenarios. The skill provides:

- **Interactive workflows** via slash commands
- **Automated safety checks** via hooks
- **Intelligent analysis** via helper scripts
- **Flexible configuration** for teams and individuals
- **Consistent best practices** across all operations

For more information, see the [README.md](../README.md) and [SKILL.md](../SKILL.md).
