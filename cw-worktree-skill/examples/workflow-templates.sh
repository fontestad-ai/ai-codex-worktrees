#!/bin/bash
#
# CW Workflow Templates
# Convenient functions for common worktree patterns
# Add to ~/.zshrc or ~/.zprofile
#

# Feature development workflow
cwfeat() {
    local feature_name="$1"
    if [[ -z "$feature_name" ]]; then
        echo "Usage: cwfeat <feature-name>"
        return 1
    fi
    cw create "feature-${feature_name}" --branch "feature/${feature_name}"
}

# Bug fix workflow
cwbug() {
    local bug_id="$1"
    if [[ -z "$bug_id" ]]; then
        echo "Usage: cwbug <bug-id>"
        return 1
    fi
    cw create "bug-${bug_id}" --branch "bugfix/${bug_id}"
}

# Code review workflow
cwreview() {
    local pr_number="$1"
    if [[ -z "$pr_number" ]]; then
        echo "Usage: cwreview <pr-number>"
        return 1
    fi
    cw create "review-pr-${pr_number}" --branch "pull/${pr_number}/head" --no-track
}

# Experiment workflow (temporary, disposable)
cwexp() {
    local exp_name="$1"
    if [[ -z "$exp_name" ]]; then
        echo "Usage: cwexp <experiment-name>"
        return 1
    fi
    cw create "exp-${exp_name}" --branch "experiment/${exp_name}"
}

# Hotfix workflow (from production tag)
cwhotfix() {
    local tag="$1"
    local hotfix_name="$2"
    if [[ -z "$tag" ]] || [[ -z "$hotfix_name" ]]; then
        echo "Usage: cwhotfix <tag> <hotfix-name>"
        return 1
    fi
    cw create "hotfix-${hotfix_name}" --start "$tag" --branch "hotfix/${hotfix_name}"
}

# Quick status check
cwcheck() {
    echo "═══════════════════════════════════════════"
    echo "CW Quick Status Check"
    echo "═══════════════════════════════════════════"
    echo ""

    # Total worktrees
    total=$(cw list --all --json 2>/dev/null | jq '[.[] | .worktrees[]] | length' 2>/dev/null)
    echo "Total worktrees: ${total:-0}"

    # Unfinished work
    unfinished=$(cw unfinished --all --json 2>/dev/null | jq '[.[] | .worktrees[]] | length' 2>/dev/null)
    if [[ "${unfinished:-0}" -gt 0 ]]; then
        echo "⚠️  Unfinished: ${unfinished}"
    else
        echo "✓ All clean"
    fi

    # Stale worktrees
    stale=$(cw prune-stale --days 30 2>&1 | grep -c "would remove" || echo "0")
    if [[ "${stale}" -gt 0 ]]; then
        echo "🧹 Stale worktrees: ${stale}"
    fi

    echo ""
}

# Smart cleanup
cwsmartclean() {
    echo "Running smart cleanup..."
    echo ""

    # First, show what would be deleted
    echo "Preview (dry run):"
    cw prune-stale --days 30 --verbose

    echo ""
    read -p "Proceed with cleanup? (y/N): " confirm
    if [[ "$confirm" == "y" ]] || [[ "$confirm" == "Y" ]]; then
        cw prune-stale --days 30 --yes
        echo ""
        echo "✓ Cleanup complete"
    else
        echo "Cleanup cancelled"
    fi
}

echo "✓ CW workflow templates loaded"
echo "  Available: cwfeat, cwbug, cwreview, cwexp, cwhotfix, cwcheck, cwsmartclean"
