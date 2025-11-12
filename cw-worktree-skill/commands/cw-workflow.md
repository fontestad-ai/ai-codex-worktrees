---
description: Optimize cw worktree workflow with best practices and automation suggestions
allowed-tools: [Bash, Read, Write]
tags: [cw, workflow, optimization, best-practices]
---

# Optimize CW Worktree Workflow

Analyze current worktree usage and suggest workflow optimizations.

## Step 1: Analyze Current Usage

Gather workflow data:

```bash
# Get worktree statistics
cw list --all --json > /tmp/cw-worktrees.json
cw unfinished --all --json > /tmp/cw-unfinished.json

# Check configuration
cw config > /tmp/cw-config.json

# Check shell configuration
cat ~/.zshrc | grep -A5 "CW_"
```

## Step 2: Identify Usage Patterns

Analyze patterns:

### Frequency Analysis
- How many worktrees created per week?
- Average worktree lifespan
- Most common naming patterns
- Branch prefix consistency

### Workflow Analysis
- Manual vs automated operations
- Cleanup frequency
- Environment file usage
- Editor integration

### Pain Points
- Stale worktrees count
- Unfinished work backlog
- Naming inconsistencies
- Configuration gaps

## Step 3: Benchmark Against Best Practices

Compare current workflow to ideal patterns:

**Ideal Workflow Checklist:**
- [ ] Consistent naming convention
- [ ] Regular cleanup (weekly/monthly)
- [ ] Automated environment setup
- [ ] Shell integration configured
- [ ] Team documentation exists
- [ ] Cleanup automation (cron)
- [ ] Editor integration configured
- [ ] Branch tracking setup
- [ ] Unfinished work monitoring
- [ ] Clear worktree purposes

## Step 4: Generate Optimization Recommendations

Provide specific, actionable recommendations:

### Priority 1: Critical Improvements

**Naming Convention**
```bash
# Current: Inconsistent naming
# Fix: Establish convention
export CW_BRANCH_PREFIX="dev/${USER}/"

# Document in team README
echo "Branch naming: dev/username/feature-description" >> CONTRIBUTING.md
```

**Cleanup Automation**
```bash
# Setup weekly cleanup
cat >> ~/.zshrc <<'EOF'
# CW Weekly Cleanup (runs on shell start, max once per week)
CW_CLEANUP_MARKER=~/.cw-last-cleanup
if [ ! -f "$CW_CLEANUP_MARKER" ] || [ $(find "$CW_CLEANUP_MARKER" -mtime +7 2>/dev/null) ]; then
    cw prune-stale --all --days 30 --yes >/dev/null 2>&1 && touch "$CW_CLEANUP_MARKER"
fi
EOF
```

### Priority 2: Quality of Life

**Shell Aliases**
```bash
# Add convenient aliases
cat >> ~/.zshrc <<'EOF'
# CW Aliases
alias cws='cw unfinished'              # Status check
alias cwc='cw create'                  # Quick create
alias cwe='cw edit'                    # Quick edit
alias cwl='cw list --all'              # List all
alias cwclean='cw prune-stale --yes'   # Quick cleanup
alias cwacp='cw acp'                   # Quick auto-commit-push
EOF
```

**Worktree Templates**
```bash
# Create worktree creation templates
mkdir -p ~/.cw/templates

# Feature template
cat > ~/.cw/templates/feature.sh <<'EOF'
#!/bin/bash
FEATURE_NAME=$1
cw create "feature-${FEATURE_NAME}" --branch "feature/${FEATURE_NAME}"
EOF
chmod +x ~/.cw/templates/feature.sh

# Quick command
alias cwf='~/.cw/templates/feature.sh'
```

**Smart Naming**
```bash
# Function for semantic worktree names
cat >> ~/.zshrc <<'EOF'
cwbug() { cw create "bug-$1" --branch "bugfix/$1"; }
cwfeat() { cw create "feature-$1" --branch "feature/$1"; }
cwrev() { cw create "review-pr-$1" --branch "pull/$1/head" --no-track; }
cwexp() { cw create "exp-$1" --branch "experiment/$1"; }
EOF
```

### Priority 3: Team Collaboration

**Shared Configuration**
```bash
# Create .cwrc in repository root
cat > .cwrc <<'EOF'
# Team CW Configuration
export CW_BRANCH_PREFIX="team/"
export CW_BASE_DIR="${HOME}/team-worktrees"
export CW_COPY_ENV=1
export CW_ENV_PATTERNS=".env,.env.local,.env.*.local"
export CW_LINK_NODE_MODULES=1

# Source this file: source .cwrc
EOF

# Add to README
echo "Before using cw: \`source .cwrc\`" >> README.md
```

**Team Workflow Guide**
Create `docs/CW_WORKFLOW.md` with:
- Team naming conventions
- Branch lifecycle
- Cleanup policies
- Integration with CI/CD
- Troubleshooting

### Priority 4: Advanced Automation

**Pre-commit Hook Integration**
```bash
# Install pre-commit in all worktrees
cat > .claude/hooks/PostToolUse <<'EOF'
#!/bin/bash
# Auto-format code after edits
input=$(cat)
file=$(echo "$input" | jq -r '.tool_input.file_path // empty')

if [[ -n "$file" ]]; then
    case "$file" in
        *.py) black "$file" 2>/dev/null ;;
        *.ts|*.tsx|*.js|*.jsx) prettier --write "$file" 2>/dev/null ;;
        *.go) gofmt -w "$file" 2>/dev/null ;;
    esac
fi
exit 0
EOF
chmod +x .claude/hooks/PostToolUse
```

**Worktree Health Monitor**
```bash
# Daily health check
cat > ~/.local/bin/cw-health-check <<'EOF'
#!/bin/bash
echo "CW Worktree Health Check - $(date)"
echo "=================================="

# Count worktrees
total=$(cw list --all --json | jq '[.[].worktrees[]] | length')
echo "Total worktrees: $total"

# Count unfinished
unfinished=$(cw unfinished --all --json | jq '[.[].worktrees[]] | length')
echo "Needs attention: $unfinished"

# Cleanup candidates
stale=$(cw prune-stale --days 30 2>&1 | grep "would remove" | wc -l)
echo "Cleanup candidates: $stale"

# Recommendation
if [ $unfinished -gt 5 ]; then
    echo "⚠️  High unfinished work count - review needed"
fi
if [ $stale -gt 10 ]; then
    echo "⚠️  Many stale worktrees - run: cw prune-stale --yes"
fi
EOF
chmod +x ~/.local/bin/cw-health-check

# Add to .zshrc for periodic reminders
echo 'alias cwhealth="~/.local/bin/cw-health-check"' >> ~/.zshrc
```

## Step 5: Create Personalized Workflow Plan

Based on analysis, create custom workflow:

```markdown
# Your Optimized CW Workflow

## Daily Routine
Morning:
1. Check unfinished work: `cws`
2. Start new work: `cwfeat <name>` or `cw <name>`

During day:
3. Switch contexts freely: `cw <worktree-name>`
4. Quick reviews: `cwrev <pr-number>`

Evening:
5. Check status: `cws`
6. Commit work: `cw acp <name>` for completed features

## Weekly Maintenance
Friday EOD:
1. Review all work: `cw unfinished --all`
2. Cleanup: `cw prune-stale --days 30 --yes`
3. Verify: `cw list --all`

## Monthly Review
First Monday:
1. Run health check: `cwhealth`
2. Review workflow effectiveness
3. Adjust cleanup policies if needed
4. Update team documentation

## Emergency Procedures
Stuck worktree:
```bash
cw remove <name> --force
```

Lost work location:
```bash
cw path <name>
cd "$(cw path <name>)"
```

Disk space issues:
```bash
cw prune-stale --days 14 --yes
```

## Metrics to Track
- Worktrees created per week
- Average cleanup rate
- Unfinished work count
- Disk space used

## Continuous Improvement
- Review workflow monthly
- Gather team feedback
- Adjust automation
- Update documentation
```

## Step 6: Implementation Roadmap

Prioritized implementation plan:

**Week 1: Foundation**
- [ ] Configure consistent naming
- [ ] Set up shell aliases
- [ ] Configure editor integration
- [ ] Document team conventions

**Week 2: Automation**
- [ ] Set up cleanup cron job
- [ ] Configure hooks for auto-formatting
- [ ] Create worktree templates
- [ ] Add health monitoring

**Week 3: Team Rollout**
- [ ] Share workflow guide
- [ ] Conduct team training
- [ ] Set team standards
- [ ] Establish cleanup policies

**Week 4: Optimization**
- [ ] Gather feedback
- [ ] Refine workflows
- [ ] Update documentation
- [ ] Measure improvements

## Step 7: Quick Wins

Implement these immediately:

```bash
# 1. Add essential aliases
cat >> ~/.zshrc <<'EOF'
alias cws='cw unfinished'
alias cwl='cw list --all'
EOF

# 2. Set consistent prefix
export CW_BRANCH_PREFIX="codex/"

# 3. Enable env copying
export CW_COPY_ENV=1

# 4. Reload shell
source ~/.zshrc

# 5. Run first cleanup
cw prune-stale --days 30 --yes
```

## Step 8: Measure Success

Track these metrics monthly:

```bash
# Generate workflow report
cat > ~/cw-metrics.sh <<'EOF'
#!/bin/bash
echo "CW Workflow Metrics - $(date +%Y-%m)"
echo "===================================="

# Worktree count
echo "Worktrees: $(cw list --all --json | jq '[.[].worktrees[]] | length')"

# Unfinished work
echo "Unfinished: $(cw unfinished --all --json | jq '[.[].worktrees[]] | length')"

# Cleanup rate
echo "Stale worktrees: $(cw prune-stale --days 30 2>&1 | grep -c 'would remove')"

# Disk usage
echo "Disk used: $(du -sh $CW_BASE_DIR | cut -f1)"

echo ""
echo "Trends to track:"
echo "- Are worktree counts stable?"
echo "- Is unfinished work decreasing?"
echo "- Is cleanup effective?"
EOF
chmod +x ~/cw-metrics.sh
```

Execute the optimization plan progressively, measuring impact and adjusting based on results.
