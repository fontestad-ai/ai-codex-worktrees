#!/bin/bash
#
# CW Worktree Session Start Hook
# Load worktree context and configuration when Claude Code starts
#

# Check if we're in a cw-managed worktree
if [[ -f .git ]] && head -n 1 .git 2>/dev/null | grep -q "gitdir:"; then
    echo "🔧 CW Worktree Context Loading..." >&2

    # Get worktree path
    WORKTREE_PATH=$(pwd)

    # Try to determine cw name
    # (Extract from path if in CW_BASE_DIR structure)
    if [[ -n "$CW_BASE_DIR" ]] && [[ "$WORKTREE_PATH" == "$CW_BASE_DIR"/* ]]; then
        # Extract: $CW_BASE_DIR/<repo-slug>/<worktree-name>
        relative_path="${WORKTREE_PATH#$CW_BASE_DIR/}"
        CW_NAME=$(basename "$relative_path")
        CW_REPO_SLUG=$(dirname "$relative_path")

        echo "   Worktree: $CW_NAME" >&2
        echo "   Repository: $CW_REPO_SLUG" >&2
    fi

    # Show current branch
    BRANCH=$(git branch --show-current 2>/dev/null)
    if [[ -n "$BRANCH" ]]; then
        echo "   Branch: $BRANCH" >&2
    fi

    # Check for uncommitted changes
    if [[ -n "$(git status --porcelain 2>/dev/null)" ]]; then
        CHANGE_COUNT=$(git status --porcelain 2>/dev/null | wc -l)
        echo "   ⚠️  $CHANGE_COUNT uncommitted change(s)" >&2
    else
        echo "   ✓ Working directory clean" >&2
    fi

    # Check if behind remote
    git fetch --quiet 2>/dev/null
    BEHIND=$(git rev-list HEAD..@{u} --count 2>/dev/null)
    if [[ -n "$BEHIND" ]] && [[ "$BEHIND" -gt 0 ]]; then
        echo "   ⚠️  $BEHIND commit(s) behind remote" >&2
    fi

    # Check if ahead of remote
    AHEAD=$(git rev-list @{u}..HEAD --count 2>/dev/null)
    if [[ -n "$AHEAD" ]] && [[ "$AHEAD" -gt 0 ]]; then
        echo "   ℹ️  $AHEAD unpushed commit(s)" >&2
    fi

    # Load worktree-specific environment if exists
    if [[ -f .cw-env ]]; then
        echo "   Loading .cw-env configuration..." >&2
        source .cw-env
    fi

    # Check for project-specific CW configuration
    if [[ -f .cwrc ]]; then
        echo "   Loading .cwrc configuration..." >&2
        source .cwrc
    fi

    echo "✓ CW Context Loaded" >&2
    echo "" >&2
fi

# Always exit successfully
exit 0
