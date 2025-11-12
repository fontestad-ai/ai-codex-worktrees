---
description: Interactive cleanup assistant for cw worktrees with safety checks and recommendations
allowed-tools: [Bash, Read]
tags: [cw, cleanup, maintenance, worktree]
---

# CW Worktree Cleanup Assistant

Interactive assistant to safely clean up stale and unused worktrees.

## Step 1: Safety Check

Before any cleanup, verify:
- User is not in a worktree directory: `pwd`
- No active Claude Code sessions in worktrees
- Critical work is committed and pushed

Ask user: "Have you saved and committed all important work?"

## Step 2: Discovery Phase

Run diagnostic commands:

```bash
# List all worktrees
cw list --all --json

# Check unfinished work
cw unfinished --all --json

# Preview stale worktrees (dry run)
cw prune-stale --all --days 30 --verbose
```

## Step 3: Categorize Worktrees

Organize worktrees into categories:

### A. Safe to Delete (Auto-cleanup candidates)
- Clean (no uncommitted changes)
- Merged to main branch
- Not ahead of upstream
- Older than threshold (default: 30 days)
- Not in active use

### B. Review Required (Manual decision)
- Stale but has uncommitted changes
- Not merged to main
- Ahead of upstream
- Between 14-30 days old

### C. Keep (Active or recent)
- Used in last 14 days
- Contains important work
- Locked or marked for preservation

## Step 4: Present Findings

Show categorized worktrees with details:

```
CLEANUP ANALYSIS
═══════════════════════════════════════════════════════

[A] SAFE TO DELETE AUTOMATICALLY (7 worktrees)
────────────────────────────────────────────────
Name              Age    Last Activity    Reason
────────────────────────────────────────────────
temp-test         45d    2025-09-28      Merged, clean, stale
experiment-old    62d    2025-09-11      Merged, clean, stale
debug-session     38d    2025-10-05      Merged, clean, stale
...

Estimated disk space to free: ~850 MB

[B] REVIEW REQUIRED (3 worktrees)
────────────────────────────────────────────────
Name              Age    Issue              Action Needed
────────────────────────────────────────────────────────
feature-partial   21d    Uncommitted        Review and commit or discard
api-refactor      25d    Not merged         Merge or archive branch
hotfix-old        33d    Ahead (3 commits)  Push or abandon
...

[C] KEEPING (8 worktrees)
────────────────────────────────────────────────
Name              Age    Last Activity    Reason
────────────────────────────────────────────────
feature-auth      2d     2025-11-10      Active development
review-pr-123     5d     2025-11-07      Recent review
main-work         1d     2025-11-11      Primary worktree
...
```

## Step 5: Generate Cleanup Plan

Create a detailed cleanup plan:

### Automatic Cleanup (Category A)
```bash
# Remove all safe-to-delete worktrees
cw prune-stale --all --days 30 --yes
```

### Manual Review (Category B)
For each worktree requiring review:

**Uncommitted Changes:**
```bash
# Review the changes
cw exec <name> git status
cw exec <name> git diff

# Option 1: Commit and push
cw acp <name>

# Option 2: Discard changes
cw remove <name> --force
```

**Not Merged:**
```bash
# Check merge status
cw exec <name> git log origin/main..HEAD

# Option 1: Merge to main
cw acp <name>

# Option 2: Archive branch for later
git push origin <branch>:refs/archived/<branch>
cw remove <name>

# Option 3: Abandon if not needed
cw remove <name> --force
```

**Ahead of Upstream:**
```bash
# Review unpushed commits
cw exec <name> git log origin/<branch>..HEAD

# Option 1: Push commits
cw exec <name> git push

# Option 2: Discard if experimental
cw remove <name> --force
```

## Step 6: Execute Cleanup

Present cleanup options:

**Option 1: Automatic Only (Safest)**
```bash
cw prune-stale --all --days 30 --yes
```
- Removes only category A worktrees
- Safest option
- Recommended for first run

**Option 2: Interactive Review**
- Go through each category B worktree
- User decides action for each
- More control, takes more time

**Option 3: Aggressive Cleanup**
```bash
cw prune-stale --all --days 14 --yes --force
```
- More aggressive age threshold
- Use --force to remove locked worktrees
- Only if user is confident

Ask user: "Which cleanup approach would you like to use?"

## Step 7: Execution with Confirmation

For each cleanup action:

1. **Show what will be deleted**
   ```bash
   # Dry run first
   cw prune-stale --all --days 30 --verbose
   ```

2. **Get confirmation**
   - Display count of worktrees to remove
   - Show disk space to be freed
   - Ask for explicit confirmation

3. **Execute cleanup**
   ```bash
   cw prune-stale --all --days 30 --yes --verbose
   ```

4. **Verify results**
   ```bash
   cw list --all
   ```

## Step 8: Handle Category B Worktrees

For each worktree needing review:

```bash
# Show detailed information
echo "Reviewing: <worktree-name>"
cw exec <worktree-name> git status
cw exec <worktree-name> git log --oneline -5

# Ask user for action
echo "What would you like to do?"
echo "  1. Commit and push (cw acp)"
echo "  2. Just push existing commits"
echo "  3. Archive branch and remove"
echo "  4. Force remove (discard work)"
echo "  5. Keep for now"
echo "  6. Open in editor to review"
```

Based on user choice, execute appropriate command.

## Step 9: Post-Cleanup Report

After cleanup, generate report:

```
CLEANUP COMPLETED
════════════════════════════════════════════════

Summary:
- Worktrees removed: X
- Disk space freed: ~Y MB
- Worktrees remaining: Z

Actions Taken:
✓ Removed X stale worktrees (30+ days old)
✓ Committed and pushed Y worktrees
✓ Archived Z branches
✗ Kept W worktrees for review

Remaining Worktrees:
[List active worktrees]

Recommendations:
- Schedule regular cleanup (weekly/monthly)
- Set up cron job: cw prune-stale --all --days 30 --yes
- Review remaining worktrees in 2 weeks
```

## Step 10: Setup Automated Cleanup (Optional)

Offer to set up automated cleanup:

```bash
# Add to crontab for weekly cleanup
# Runs every Sunday at 3:30 AM
30 3 * * 0 /usr/bin/env zsh -lc 'source /path/to/cw.sh && cw prune-stale --all --yes --days 30' >> ~/.cw-cleanup.log 2>&1
```

Guide user through:
1. Choose frequency (weekly/monthly)
2. Choose age threshold (days)
3. Set up cron job or reminder
4. Configure logging

## Safety Reminders

Always remind users:
- ✓ Backup important work before cleanup
- ✓ Review dry-run output carefully
- ✓ Start with conservative age threshold (30+ days)
- ✓ Check unfinished work first: `cw unfinished --all`
- ✗ Never force-remove without reviewing
- ✗ Don't cleanup worktrees currently in use

## Error Handling

If cleanup fails:
- Show error message
- Suggest manual inspection: `cw list <name>`
- Offer --force option if appropriate
- Recommend checking disk space and permissions

Execute the cleanup process interactively, ensuring user is comfortable with each step and understands the actions being taken.
