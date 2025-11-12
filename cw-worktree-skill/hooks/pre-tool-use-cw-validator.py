#!/usr/bin/env python3
"""
CW Worktree Pre-Tool-Use Hook
Validates cw operations before execution and provides safety checks.
"""

import sys
import json
import subprocess
from pathlib import Path

def run_command(cmd):
    """Run shell command and return output."""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
    except Exception as e:
        return False, "", str(e)

def validate_cw_operation(hook_data):
    """Validate cw worktree operations."""
    tool_name = hook_data.get("tool_name", "")
    tool_input = hook_data.get("tool_input", {})
    command = tool_input.get("command", "")

    # Only validate cw commands
    if not command.startswith("cw "):
        return {"allowed": True}

    # Parse cw command
    parts = command.split()
    if len(parts) < 2:
        return {"allowed": True}

    cw_subcommand = parts[1]

    # Safety checks for destructive operations
    if cw_subcommand in ["remove", "rm", "prune-stale"]:

        # Check if --yes flag is used for prune-stale
        if cw_subcommand == "prune-stale" and "--yes" in command:
            # Warn about automatic deletion
            return {
                "allowed": True,
                "message": "⚠️  Auto-cleanup enabled. Stale worktrees will be permanently deleted."
            }

        # Check if removing currently active worktree
        if cw_subcommand in ["remove", "rm"] and len(parts) >= 3:
            worktree_name = parts[2]
            success, cwd, _ = run_command("pwd")
            if success and worktree_name in cwd:
                return {
                    "allowed": False,
                    "message": f"❌ Cannot remove currently active worktree '{worktree_name}'. Please navigate out first."
                }

    # Check for force operations
    if "--force" in command:
        return {
            "allowed": True,
            "message": "⚠️  Force operation - bypassing safety checks."
        }

    # Validate worktree creation
    if cw_subcommand in ["create", "auto"]:
        # Check if git repository
        success, _, _ = run_command("git rev-parse --git-dir")
        if not success:
            return {
                "allowed": False,
                "message": "❌ Not in a git repository. Run cw from within a git repository."
            }

        # Check if repository is clean (for auto-pull)
        success, status, _ = run_command("git status --porcelain")
        if success and status:
            return {
                "allowed": True,
                "message": "ℹ️  Repository has uncommitted changes. Main branch auto-update will be skipped."
            }

    # All checks passed
    return {"allowed": True}

def main():
    """Main hook entry point."""
    try:
        # Read hook input from stdin
        hook_data = json.load(sys.stdin)

        # Validate operation
        result = validate_cw_operation(hook_data)

        # Output result as JSON
        if "message" in result:
            # Print message to stderr for visibility
            print(result["message"], file=sys.stderr)

        # Exit with appropriate code
        sys.exit(0 if result.get("allowed", True) else 1)

    except Exception as e:
        # On error, allow operation but log error
        print(f"Hook error: {e}", file=sys.stderr)
        sys.exit(0)

if __name__ == "__main__":
    main()
