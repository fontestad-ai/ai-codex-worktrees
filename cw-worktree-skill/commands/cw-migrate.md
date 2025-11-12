---
description: Migrate existing projects to use cw worktree management with guided setup
allowed-tools: [Bash, Read, Write, Grep]
tags: [cw, migration, setup, onboarding]
---

# Migrate Project to CW Worktree Management

Guide user through migrating an existing project to use cw worktree management.

## Step 1: Assess Current Situation

Gather information about current setup:

```bash
# Check if in git repository
git rev-parse --show-toplevel

# Check existing worktrees
git worktree list

# Check current branch
git branch --show-current

# Check for uncommitted changes
git status --porcelain
```

Ask user:
1. Is this your main repository location?
2. Do you have other clones of this repository?
3. Are you currently working on multiple features?
4. Do you use git worktrees already?

## Step 2: Explain CW Benefits

Present migration benefits:

**Before (Traditional Workflow)**:
- Single working directory
- Branch switching loses context
- Stashing/committing required to switch tasks
- Risk of mixing work from different branches
- IDE/editor state lost on branch changes

**After (CW Workflow)**:
- Multiple isolated workspaces
- Work on multiple branches simultaneously
- No stashing needed
- Each worktree has its own environment
- Editor/IDE can stay open per worktree

**Additional Benefits**:
- Automated cleanup of old work
- Team-friendly hygiene tracking
- Integrated Claude Code launch
- Shared `.env` and `node_modules`

## Step 3: Check Prerequisites

Verify requirements:

```bash
# Check Python version
python3 --version  # Need 3.9+

# Check git version
git --version  # Need 2.15+

# Check cw installation
which cw || echo "CW not installed"

# Check cw configuration
cw config
```

If cw not installed, guide through installation:

```bash
# Clone repository
git clone https://github.com/yourusername/ai-codex-worktrees.git ~/tools/cw

# Add to shell config (~/.zshrc or ~/.zprofile)
echo 'source ~/tools/cw/cw.sh' >> ~/.zshrc

# Reload shell
source ~/.zshrc

# Verify installation
cw config
```

## Step 4: Configure CW for Project

Set up project-specific configuration:

```bash
# Determine base directory
export CW_BASE_DIR="${HOME}/worktrees"  # Or custom location
mkdir -p "$CW_BASE_DIR"

# Set branch prefix (if team convention exists)
export CW_BRANCH_PREFIX="your-prefix/"  # e.g., "codex/", "dev/", etc.

# Configure environment file handling
export CW_COPY_ENV=1
export CW_ENV_PATTERNS=".env,.env.local,.env.*.local"

# Add to project .envrc or README
cat > .cw-config.sh <<'EOF'
#!/bin/bash
# CW Configuration for this project
export CW_BASE_DIR="${HOME}/worktrees"
export CW_BRANCH_PREFIX="codex/"
export CW_COPY_ENV=1
EOF

chmod +x .cw-config.sh
```

## Step 5: Migration Strategy

Choose migration approach based on current state:

### Strategy A: Fresh Start (Recommended)
**When**: Current directory is clean, no ongoing work
**Steps**:
1. Keep current directory as-is
2. Create new worktrees for active work
3. Gradually move to worktree-based workflow

```bash
# Current directory remains unchanged
# Create worktrees for new work
cw create feature-new
cw create review-pr-123
```

### Strategy B: Convert Current Work
**When**: Have uncommitted work or active branches
**Steps**:
1. Commit or stash current work
2. Create worktree for current work
3. Continue in new worktree

```bash
# Save current work
CURRENT_BRANCH=$(git branch --show-current)

# Commit work
git add -A
git commit -m "WIP: Migrate to cw workflow"

# Create worktree for this work
cw create "migrate-${CURRENT_BRANCH}" --branch "$CURRENT_BRANCH"

# Continue work in new worktree
cw "migrate-${CURRENT_BRANCH}"
```

### Strategy C: Preserve Multiple Branches
**When**: Currently juggling multiple branches
**Steps**:
1. List all active branches
2. Create worktree for each
3. Migrate work to respective worktrees

```bash
# List local branches with recent commits
git for-each-ref --sort=-committerdate refs/heads/ \
  --format='%(refname:short)' | head -5

# Create worktree for each active branch
for branch in $(cat active-branches.txt); do
    cw create "${branch}" --branch "${branch}"
done
```

## Step 6: Execute Migration

Based on chosen strategy:

**For Strategy A:**
```bash
# No migration needed, just start using cw
echo "Continue working in current directory"
echo "Create worktrees as needed: cw create <name>"
```

**For Strategy B:**
```bash
# 1. Ensure work is committed
git add -A
git commit -m "WIP: Save before migration"

# 2. Create worktree with same branch
BRANCH=$(git branch --show-current)
cw create "work-${BRANCH}" --branch "$BRANCH"

# 3. Verify worktree
cw list

# 4. Open in editor
cw edit "work-${BRANCH}"
```

**For Strategy C:**
```bash
# For each branch, create worktree
git branch --format='%(refname:short)' | while read branch; do
    # Skip main/master
    if [[ "$branch" != "main" && "$branch" != "master" ]]; then
        echo "Creating worktree for: $branch"
        cw create "${branch}" --branch "${branch}"
    fi
done

# Verify all worktrees created
cw list
```

## Step 7: Migrate Environment

Transfer environment and configuration:

```bash
# Copy .env files to worktrees (automatic with CW_COPY_ENV=1)
# Verify in new worktrees
for name in $(cw list --json | jq -r '.[].worktrees[].name'); do
    path=$(cw path "$name")
    echo "Checking $name..."
    ls -la "$path"/.env* 2>/dev/null || echo "  No .env files"
done

# Link node_modules (automatic with CW_LINK_NODE_MODULES=1)
# Verify symlinks
for name in $(cw list --json | jq -r '.[].worktrees[].name'); do
    path=$(cw path "$name")
    if [ -L "$path/node_modules" ]; then
        echo "✓ $name has node_modules symlink"
    fi
done
```

## Step 8: Team Onboarding

If migrating team project:

```bash
# Create team documentation
cat > WORKTREE_GUIDE.md <<'EOF'
# CW Worktree Workflow

## Setup
1. Install cw: `git clone ... && source ~/.zshrc`
2. Configure: `source .cw-config.sh`
3. Verify: `cw config`

## Daily Workflow
# Start new feature
cw feature-name

# Review PR
cw review-pr-123 --branch pull/123/head --no-track

# Check status
cw unfinished

# Cleanup
cw prune-stale --days 30

## Team Conventions
- Branch prefix: codex/
- Naming: descriptive-kebab-case
- Cleanup: Weekly on Fridays
EOF

# Add to README
echo "" >> README.md
echo "## Development Workflow" >> README.md
echo "This project uses cw for worktree management. See [WORKTREE_GUIDE.md](WORKTREE_GUIDE.md)" >> README.md

# Commit documentation
git add WORKTREE_GUIDE.md README.md .cw-config.sh
git commit -m "docs: Add cw worktree workflow documentation"
```

## Step 9: Verify Migration

Run verification checks:

```bash
# 1. List worktrees
echo "=== Current Worktrees ==="
cw list

# 2. Check configuration
echo "=== CW Configuration ==="
cw config

# 3. Test basic operations
echo "=== Testing Operations ==="
# Create test worktree
cw create migration-test
# Verify creation
[ -d "$(cw path migration-test)" ] && echo "✓ Test worktree created"
# Clean up test
cw remove migration-test
echo "✓ Test cleanup successful"

# 4. Check environment
echo "=== Environment Check ==="
cw create env-test
ENV_PATH=$(cw path env-test)
ls -la "$ENV_PATH"/.env* && echo "✓ Environment files copied" || echo "ℹ No .env files"
cw remove env-test

echo "=== Migration Verification Complete ==="
```

## Step 10: Post-Migration Workflow

Establish new workflow patterns:

### Daily Operations
```bash
# Start workday
cw unfinished  # Check what needs attention

# Start new work
cw new-feature  # Creates and opens worktree

# Switch context
cw other-feature  # Opens different worktree

# End of day
cw unfinished  # Review open work
```

### Weekly Maintenance
```bash
# Friday cleanup routine
cw unfinished --all  # Review all work
cw prune-stale --days 30  # Dry run preview
cw prune-stale --days 30 --yes  # Execute cleanup
cw list --all  # Verify remaining worktrees
```

### Monthly Review
```bash
# Comprehensive review
cw list --all --json > worktree-audit.json
# Analyze patterns
# Adjust cleanup policies
# Update team documentation
```

## Step 11: Advanced Configuration

Optional advanced setup:

### Automated Cleanup Cron
```bash
# Add to crontab
crontab -e

# Add line (weekly Sunday 3:30 AM):
30 3 * * 0 /usr/bin/env zsh -lc 'source ~/.zshrc && cw prune-stale --all --yes --days 30' >> ~/.cw-cleanup.log 2>&1
```

### Custom Aliases
```bash
# Add to ~/.zshrc
alias cws='cw unfinished'  # Status check
alias cwc='cw prune-stale --days 30 --yes'  # Cleanup
alias cwl='cw list --all'  # List all
alias cwa='cw acp'  # Auto commit-push

# Reload shell
source ~/.zshrc
```

### IDE Integration
```bash
# VS Code: Open worktree
cw edit <name> --cmd "code {path} --new-window"

# Cursor: Open worktree
cw edit <name> --cmd "cursor {path}"

# Set default
export CW_EDITOR_CMD="cursor {path}"
```

## Step 12: Migration Complete

Provide summary and next steps:

```
╔═══════════════════════════════════════════════╗
║     MIGRATION COMPLETE                        ║
╚═══════════════════════════════════════════════╝

✓ CW installed and configured
✓ Worktrees created: X
✓ Environment migrated
✓ Documentation added
✓ Team onboarding ready

Next Steps:
1. Review cw unfinished output
2. Set up automated cleanup (optional)
3. Share WORKTREE_GUIDE.md with team
4. Start using worktree workflow

Helpful Commands:
- cw <name>          → Start work in worktree
- cw unfinished      → Check pending work
- cw list            → See all worktrees
- cw prune-stale     → Cleanup old worktrees

Questions? Run: cw config
```

## Troubleshooting Common Migration Issues

### Issue: Existing Worktrees Conflict
```bash
# List existing git worktrees
git worktree list

# Remove if needed
git worktree remove <path>

# Or migrate existing to cw management
# (Move to CW_BASE_DIR and update tracking)
```

### Issue: Branch Naming Conflicts
```bash
# Check existing branches
git branch --all

# Rename if needed
git branch -m old-name new-name

# Or use explicit branch names
cw create <name> --branch explicit/branch/name
```

### Issue: Environment Files Not Copying
```bash
# Enable env copying
export CW_COPY_ENV=1
export CW_ENV_PATTERNS=".env,.env.local"

# Manually copy if needed
cp .env "$(cw path <name>)/"
```

Execute migration with clear guidance and verification at each step.
