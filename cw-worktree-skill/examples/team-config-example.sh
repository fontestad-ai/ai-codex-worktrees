#!/bin/bash
#
# Example Team CW Configuration
# Place this in your repository root as .cwrc
# Team members should source it: source .cwrc
#

# Team-wide settings
export CW_BRANCH_PREFIX="team/${USER}/"
export CW_BASE_DIR="${HOME}/team-worktrees"

# Environment file handling
export CW_COPY_ENV=1
export CW_ENV_PATTERNS=".env,.env.local,.env.test,.env.*.local"
export CW_ENV_RECURSIVE=0
export CW_ENV_OVERWRITE=0

# Node modules sharing (if applicable)
export CW_LINK_NODE_MODULES=1

# Codex command (team preference)
export CW_CODEX_CMD="codex --dangerously-bypass-approvals-and-sandbox"

# Editor (can be overridden by individual preference)
# export CW_EDITOR_CMD="cursor {path}"

echo "✓ Team CW configuration loaded"
echo "  Branch prefix: ${CW_BRANCH_PREFIX}"
echo "  Base directory: ${CW_BASE_DIR}"
