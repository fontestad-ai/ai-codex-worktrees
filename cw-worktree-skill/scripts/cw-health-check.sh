#!/bin/bash
#
# CW Worktree Health Check
# Quick health assessment of cw worktree environment
#

set -eo pipefail

echo "════════════════════════════════════════════════════════"
echo "CW Worktree Health Check"
echo "════════════════════════════════════════════════════════"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check marks
CHECK="✓"
CROSS="✗"
WARN="⚠"

# Track overall health
issues=0

# 1. Check cw installation
echo "Checking cw installation..."
if command -v cw >/dev/null 2>&1; then
    echo -e "${GREEN}${CHECK}${NC} cw command found"
else
    echo -e "${RED}${CROSS}${NC} cw command not found"
    issues=$((issues + 1))
fi

# 2. Check Python version
echo "Checking Python version..."
if command -v python3 >/dev/null 2>&1; then
    python_version=$(python3 --version | awk '{print $2}')
    echo -e "${GREEN}${CHECK}${NC} Python $python_version"
else
    echo -e "${RED}${CROSS}${NC} Python3 not found"
    issues=$((issues + 1))
fi

# 3. Check git version
echo "Checking Git version..."
if command -v git >/dev/null 2>&1; then
    git_version=$(git --version | awk '{print $3}')
    echo -e "${GREEN}${CHECK}${NC} Git $git_version"
else
    echo -e "${RED}${CROSS}${NC} Git not found"
    issues=$((issues + 1))
fi

# 4. Check cw configuration
echo ""
echo "Checking cw configuration..."
if cw config >/dev/null 2>&1; then
    base_dir=$(cw config 2>/dev/null | jq -r '.base_dir')
    if [[ -d "$base_dir" ]]; then
        echo -e "${GREEN}${CHECK}${NC} Base directory exists: $base_dir"
    else
        echo -e "${YELLOW}${WARN}${NC} Base directory doesn't exist: $base_dir"
        issues=$((issues + 1))
    fi

    branch_prefix=$(cw config 2>/dev/null | jq -r '.branch_prefix')
    echo -e "${GREEN}${CHECK}${NC} Branch prefix: $branch_prefix"
else
    echo -e "${RED}${CROSS}${NC} Cannot read cw configuration"
    issues=$((issues + 1))
fi

# 5. Check worktree count
echo ""
echo "Checking worktrees..."
if command -v cw >/dev/null 2>&1 && command -v jq >/dev/null 2>&1; then
    total=$(cw list --all --json 2>/dev/null | jq '[.[] | .worktrees[]] | length' 2>/dev/null || echo "0")
    if [[ "$total" -gt 0 ]]; then
        echo -e "${GREEN}${CHECK}${NC} Total worktrees: $total"

        if [[ "$total" -gt 20 ]]; then
            echo -e "${YELLOW}${WARN}${NC} High worktree count - consider cleanup"
        fi
    else
        echo -e "${GREEN}${CHECK}${NC} No worktrees yet (this is fine)"
    fi
fi

# 6. Check unfinished work
echo ""
echo "Checking unfinished work..."
if command -v cw >/dev/null 2>&1 && command -v jq >/dev/null 2>&1; then
    unfinished=$(cw unfinished --all --json 2>/dev/null | jq '[.[] | .worktrees[]] | length' 2>/dev/null || echo "0")
    if [[ "$unfinished" -gt 0 ]]; then
        echo -e "${YELLOW}${WARN}${NC} Unfinished worktrees: $unfinished"
        echo "  Run 'cw unfinished' for details"
    else
        echo -e "${GREEN}${CHECK}${NC} All worktrees clean"
    fi
fi

# 7. Check for stale worktrees
echo ""
echo "Checking for stale worktrees..."
if command -v cw >/dev/null 2>&1; then
    stale_output=$(cw prune-stale --days 30 2>&1 || echo "")
    stale_count=$(echo "$stale_output" | grep -c "would remove" || echo "0")
    if [[ "$stale_count" -gt 0 ]]; then
        echo -e "${YELLOW}${WARN}${NC} Stale worktrees: $stale_count"
        echo "  Run 'cw prune-stale --days 30 --yes' to cleanup"
    else
        echo -e "${GREEN}${CHECK}${NC} No stale worktrees"
    fi
fi

# 8. Check formatters (optional but helpful)
echo ""
echo "Checking optional formatters..."
formatters=("black" "prettier" "ruff" "biome" "gofmt" "rustfmt")
found_formatters=0
for formatter in "${formatters[@]}"; do
    if command -v "$formatter" >/dev/null 2>&1; then
        echo -e "${GREEN}${CHECK}${NC} $formatter"
        found_formatters=$((found_formatters + 1))
    fi
done

if [[ $found_formatters -eq 0 ]]; then
    echo -e "${YELLOW}${WARN}${NC} No formatters found (optional)"
    echo "  Install formatters for auto-formatting support"
fi

# 9. Check disk space
echo ""
echo "Checking disk space..."
if [[ -d "$base_dir" ]]; then
    disk_usage=$(du -sh "$base_dir" 2>/dev/null | cut -f1)
    echo -e "${GREEN}${CHECK}${NC} Worktrees using: $disk_usage"

    # Warn if over 10GB
    disk_bytes=$(du -sb "$base_dir" 2>/dev/null | cut -f1)
    if [[ -n "$disk_bytes" ]] && [[ "$disk_bytes" -gt 10737418240 ]]; then
        echo -e "${YELLOW}${WARN}${NC} High disk usage - consider cleanup"
    fi
fi

# 10. Check shell integration
echo ""
echo "Checking shell integration..."
if declare -f cw >/dev/null 2>&1; then
    echo -e "${GREEN}${CHECK}${NC} Shell function loaded"
else
    echo -e "${YELLOW}${WARN}${NC} Shell function not loaded"
    echo "  Add to ~/.zshrc: source /path/to/cw.sh"
fi

# Final summary
echo ""
echo "════════════════════════════════════════════════════════"
if [[ $issues -eq 0 ]]; then
    echo -e "${GREEN}Health Status: Excellent${NC}"
    echo "All checks passed! Your cw environment is properly configured."
else
    echo -e "${YELLOW}Health Status: Needs Attention${NC}"
    echo "Found $issues issue(s). Review messages above for details."
fi
echo "════════════════════════════════════════════════════════"
echo ""

exit 0
