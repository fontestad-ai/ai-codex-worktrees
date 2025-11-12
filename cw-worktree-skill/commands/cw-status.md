---
description: Comprehensive status report of all cw worktrees with analysis and recommendations
allowed-tools: [Bash, Read, Grep]
tags: [cw, status, analysis, worktree]
---

# CW Worktree Status Report

Generate a comprehensive status report for all cw-managed worktrees.

## Step 1: Gather Worktree Information

Run these commands in parallel:
```bash
# List all worktrees
cw list --json

# Check unfinished work
cw unfinished --json

# Get configuration
cw config
```

## Step 2: Analyze Data

From the collected information, analyze:

### Worktree Overview
- **Total worktrees**: Count active worktrees
- **Repository coverage**: Number of repositories being managed
- **Naming patterns**: Common prefixes or conventions

### Health Metrics
- **Clean worktrees**: No uncommitted changes
- **Dirty worktrees**: Have uncommitted changes (count and list)
- **Unmerged worktrees**: Not merged to main branch
- **Ahead worktrees**: Local commits not pushed

### Age Analysis
- **Recent worktrees**: Used in last 7 days
- **Stale worktrees**: No activity in 30+ days
- **Ancient worktrees**: No activity in 90+ days

### Branch Status
- **Tracking branches**: Connected to remote
- **Local branches**: No upstream configured
- **Detached HEAD**: Uncommitted to any branch

## Step 3: Generate Status Report

Create a structured report with these sections:

### 1. Executive Summary
```
CW Worktree Status Report
Generated: <timestamp>
Base Directory: <base-dir>

Quick Stats:
- Total Worktrees: X
- Repositories: Y
- Clean: A
- Needs Attention: B
- Ready for Cleanup: C
```

### 2. Active Worktrees
List recently used worktrees (last 7 days):
```
ACTIVE WORKTREES (used in last 7 days)
Name                Branch              Last Activity    Status
────────────────────────────────────────────────────────────────
feature-auth        codex/feature       2025-11-11      Clean
review-pr-123       pull/123/head       2025-11-10      Dirty
```

### 3. Worktrees Needing Attention
Highlight worktrees with issues:
```
NEEDS ATTENTION
Name                Issue               Details
────────────────────────────────────────────────────────────────
bugfix-critical     Uncommitted         3 modified files
feature-api         Not merged          12 commits ahead
old-feature         Stale (45 days)     Last used: 2025-09-28
```

### 4. Cleanup Candidates
Identify worktrees that could be cleaned up:
```
CLEANUP CANDIDATES
Name                Age      Last Activity    Reason
────────────────────────────────────────────────────────────────
experiment-old      62 days  2025-09-11      Merged & Stale
temp-debug          45 days  2025-09-28      Stale, clean
test-worktree       31 days  2025-10-12      Merged, clean
```

### 5. Repository Distribution
Show worktree count per repository:
```
REPOSITORY DISTRIBUTION
Repository               Worktrees    Clean    Dirty
───────────────────────────────────────────────────────────
my-project               5            3        2
another-repo             2            2        0
third-project            1            0        1
```

## Step 4: Provide Recommendations

Based on the analysis, suggest actions:

### Immediate Actions
- **Commit pending changes**: List dirty worktrees that need commits
- **Push local commits**: List worktrees ahead of upstream
- **Merge completed work**: List worktrees ready for merge

### Maintenance Actions
- **Cleanup stale worktrees**: Suggest `cw prune-stale` command
- **Archive old worktrees**: List candidates for manual review
- **Update tracking**: Worktrees needing upstream configuration

### Best Practices
- **Naming conventions**: Suggest consistent naming patterns
- **Branch hygiene**: Recommend regular merges
- **Automation**: Suggest cron jobs for cleanup

## Step 5: Generate Action Commands

Provide specific commands user can run:

```bash
# Commit changes in dirty worktrees
cw feature-auth
# ... then use: cw acp feature-auth

# Clean up stale worktrees (dry run)
cw prune-stale --days 30

# Actually cleanup (after review)
cw prune-stale --days 30 --yes

# Remove specific worktrees
cw remove experiment-old temp-debug

# Check detailed status of specific worktree
cw exec feature-auth git status
```

## Step 6: Visual Insights (Optional)

If appropriate, create visual representation:

```
Worktree Age Distribution:
0-7 days:    ████████████ 12
8-30 days:   ██████ 6
31-90 days:  ███ 3
90+ days:    ██ 2

Worktree Status:
Clean:       ███████████████ 15
Dirty:       █████ 5
Unmerged:    ███ 3
```

## Step 7: Health Score

Calculate overall health score (0-100):
- **+10** for each clean worktree
- **-5** for each dirty worktree
- **-10** for each stale worktree (30+ days)
- **-15** for each ancient worktree (90+ days)

Display with interpretation:
```
Overall Health Score: 75/100
Status: Good (Regular maintenance recommended)

Score Interpretation:
90-100: Excellent - Well maintained
70-89:  Good - Minor attention needed
50-69:  Fair - Maintenance required
<50:    Poor - Immediate cleanup needed
```

## Example Full Report Output

Present the complete analysis in a clear, actionable format that helps the user understand their worktree landscape and take appropriate action.
