#!/bin/bash
#
# CW Worktree Session End Hook
# Generate summary of work done in this session
#

# Check if we're in a cw-managed worktree
if [[ -f .git ]] && head -n 1 .git 2>/dev/null | grep -q "gitdir:"; then
    echo "" >&2
    echo "════════════════════════════════" >&2
    echo "CW Worktree Session Summary" >&2
    echo "════════════════════════════════" >&2

    # Worktree info
    WORKTREE_PATH=$(pwd)
    BRANCH=$(git branch --show-current 2>/dev/null)

    echo "Worktree: $(basename "$WORKTREE_PATH")" >&2
    echo "Branch: $BRANCH" >&2

    # Check for uncommitted changes
    CHANGES=$(git status --porcelain 2>/dev/null)
    if [[ -n "$CHANGES" ]]; then
        CHANGE_COUNT=$(echo "$CHANGES" | wc -l)
        echo "" >&2
        echo "⚠️  Uncommitted Changes: $CHANGE_COUNT file(s)" >&2
        echo "$CHANGES" | head -10 >&2
        if [[ $CHANGE_COUNT -gt 10 ]]; then
            echo "   ... and $((CHANGE_COUNT - 10)) more" >&2
        fi
        echo "" >&2
        echo "💡 Tip: Use 'cw acp $(basename "$WORKTREE_PATH")' to commit and push" >&2
    else
        echo "✓ Working directory clean" >&2
    fi

    # Check for unpushed commits
    AHEAD=$(git rev-list @{u}..HEAD --count 2>/dev/null)
    if [[ -n "$AHEAD" ]] && [[ "$AHEAD" -gt 0 ]]; then
        echo "" >&2
        echo "📤 Unpushed Commits: $AHEAD" >&2
        git log @{u}..HEAD --oneline --max-count=5 2>/dev/null | sed 's/^/   /' >&2
        echo "" >&2
        echo "💡 Tip: Push with 'git push' or use 'cw acp $(basename "$WORKTREE_PATH")'" >&2
    fi

    # Suggest next actions
    echo "" >&2
    echo "Next Actions:" >&2

    # If changes exist
    if [[ -n "$CHANGES" ]] || [[ -n "$AHEAD" ]] && [[ "$AHEAD" -gt 0 ]]; then
        echo "  • Review work: cw unfinished" >&2
        echo "  • Commit & push: cw acp $(basename "$WORKTREE_PATH")" >&2
    fi

    # Check other unfinished worktrees
    OTHER_UNFINISHED=$(cw unfinished --json 2>/dev/null | jq -r '.[] | .worktrees[]? | .name' 2>/dev/null | grep -v "^$(basename "$WORKTREE_PATH")$" | wc -l)
    if [[ "$OTHER_UNFINISHED" -gt 0 ]]; then
        echo "  • Check other work: cw unfinished (${OTHER_UNFINISHED} other worktree(s))" >&2
    fi

    # Suggest cleanup if many worktrees
    TOTAL_WORKTREES=$(cw list --all --json 2>/dev/null | jq '[.[] | .worktrees[]] | length' 2>/dev/null)
    if [[ -n "$TOTAL_WORKTREES" ]] && [[ "$TOTAL_WORKTREES" -gt 10 ]]; then
        echo "  • Cleanup old worktrees: cw prune-stale --days 30" >&2
    fi

    echo "════════════════════════════════" >&2
    echo "" >&2
fi

# Always exit successfully
exit 0
