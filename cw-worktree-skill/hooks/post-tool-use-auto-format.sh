#!/bin/bash
#
# CW Worktree Post-Tool-Use Hook
# Auto-format code after file edits in worktrees
#

# Read JSON input from stdin
input=$(cat)

# Extract file path from tool input
file=$(echo "$input" | jq -r '.tool_input.file_path // empty')

# Only process if we have a file path
if [[ -z "$file" ]] || [[ ! -f "$file" ]]; then
    exit 0
fi

# Check if file is in a cw-managed worktree
# (Look for .git file indicating worktree)
dir=$(dirname "$file")
if [[ ! -f "$dir/.git" ]]; then
    # Not in a worktree, check parent directories
    current_dir="$dir"
    is_worktree=false

    for i in {1..5}; do
        if [[ -f "$current_dir/.git" ]] && [[ -r "$current_dir/.git" ]]; then
            # Check if .git is a file (worktree) or directory (main repo)
            if head -n 1 "$current_dir/.git" 2>/dev/null | grep -q "gitdir:"; then
                is_worktree=true
                break
            fi
        fi
        current_dir=$(dirname "$current_dir")
        if [[ "$current_dir" == "/" ]]; then
            break
        fi
    done

    if [[ "$is_worktree" == "false" ]]; then
        exit 0
    fi
fi

# Auto-format based on file extension
case "$file" in
    *.py)
        # Python: Try black, fallback to ruff
        if command -v black >/dev/null 2>&1; then
            black "$file" >/dev/null 2>&1 && \
                echo "✓ Formatted Python file with black: $file" >&2
        elif command -v ruff >/dev/null 2>&1; then
            ruff format "$file" >/dev/null 2>&1 && \
                echo "✓ Formatted Python file with ruff: $file" >&2
        fi
        ;;

    *.ts|*.tsx|*.js|*.jsx)
        # TypeScript/JavaScript: Try biome, fallback to prettier
        if command -v biome >/dev/null 2>&1; then
            biome format --write "$file" >/dev/null 2>&1 && \
                echo "✓ Formatted JS/TS file with biome: $file" >&2
        elif command -v prettier >/dev/null 2>&1; then
            prettier --write "$file" >/dev/null 2>&1 && \
                echo "✓ Formatted JS/TS file with prettier: $file" >&2
        fi
        ;;

    *.go)
        # Go: Use goimports and gofmt
        if command -v goimports >/dev/null 2>&1; then
            goimports -w "$file" >/dev/null 2>&1 && \
                echo "✓ Formatted Go file with goimports: $file" >&2
        elif command -v gofmt >/dev/null 2>&1; then
            gofmt -w "$file" >/dev/null 2>&1 && \
                echo "✓ Formatted Go file with gofmt: $file" >&2
        fi
        ;;

    *.rs)
        # Rust: Use rustfmt
        if command -v rustfmt >/dev/null 2>&1; then
            rustfmt "$file" >/dev/null 2>&1 && \
                echo "✓ Formatted Rust file with rustfmt: $file" >&2
        fi
        ;;

    *.md)
        # Markdown: Use prettier if available
        if command -v prettier >/dev/null 2>&1; then
            prettier --write "$file" >/dev/null 2>&1 && \
                echo "✓ Formatted Markdown file with prettier: $file" >&2
        fi
        ;;

    *.json)
        # JSON: Use jq for formatting
        if command -v jq >/dev/null 2>&1; then
            temp_file=$(mktemp)
            jq '.' "$file" > "$temp_file" 2>/dev/null && \
                mv "$temp_file" "$file" && \
                echo "✓ Formatted JSON file with jq: $file" >&2
        fi
        ;;

    *.sh)
        # Shell scripts: Use shfmt if available
        if command -v shfmt >/dev/null 2>&1; then
            shfmt -w "$file" >/dev/null 2>&1 && \
                echo "✓ Formatted shell script with shfmt: $file" >&2
        fi
        ;;
esac

# Always exit successfully (formatting failures shouldn't block operations)
exit 0
