#!/usr/bin/env python3
"""
CW Worktree Analyzer
Analyzes cw worktree usage patterns and provides insights.
"""

import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

def run_cw_command(cmd):
    """Run cw command and return JSON output."""
    try:
        result = subprocess.run(
            f"cw {cmd} --json",
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0 and result.stdout:
            return json.loads(result.stdout)
        return {}
    except Exception as e:
        print(f"Error running 'cw {cmd}': {e}", file=sys.stderr)
        return {}

def analyze_worktrees():
    """Analyze all worktrees."""
    print("CW Worktree Analysis Report")
    print("=" * 60)
    print()

    # Get all worktrees
    all_worktrees = run_cw_command("list --all")
    unfinished = run_cw_command("unfinished --all")

    if not all_worktrees:
        print("No worktrees found or cw command failed.")
        return

    # Aggregate stats
    total_worktrees = 0
    total_repos = len(all_worktrees)
    clean_count = 0
    dirty_count = 0
    unmerged_count = 0
    ahead_count = 0

    worktrees_by_age = {"0-7d": 0, "8-30d": 0, "31-90d": 0, "90d+": 0}

    print(f"Total Repositories: {total_repos}")
    print()

    # Analyze each repository
    for repo_name, repo_data in all_worktrees.items():
        worktrees = repo_data.get("worktrees", [])
        total_worktrees += len(worktrees)

        print(f"Repository: {repo_name}")
        print(f"  Worktrees: {len(worktrees)}")

        # Count statuses
        for wt in worktrees:
            # Status flags
            status = wt.get("status", "")
            if not status:
                clean_count += 1

    # Analyze unfinished worktrees
    for repo_name, repo_data in unfinished.items():
        worktrees = repo_data.get("worktrees", [])

        for wt in worktrees:
            reasons = wt.get("reasons", "").split(",")
            if "dirty" in reasons:
                dirty_count += 1
            if any("not-merged" in r for r in reasons):
                unmerged_count += 1
            if "ahead-of-upstream" in reasons:
                ahead_count += 1

            # Categorize by age
            updated_iso = wt.get("updated_iso")
            if updated_iso:
                try:
                    updated_date = datetime.fromisoformat(updated_iso.replace("Z", "+00:00"))
                    age = (datetime.now(updated_date.tzinfo) - updated_date).days

                    if age <= 7:
                        worktrees_by_age["0-7d"] += 1
                    elif age <= 30:
                        worktrees_by_age["8-30d"] += 1
                    elif age <= 90:
                        worktrees_by_age["31-90d"] += 1
                    else:
                        worktrees_by_age["90d+"] += 1
                except:
                    pass

    # Print summary statistics
    print()
    print("Summary Statistics")
    print("-" * 60)
    print(f"Total Worktrees:     {total_worktrees}")
    print(f"Clean Worktrees:     {clean_count}")
    print(f"Dirty Worktrees:     {dirty_count}")
    print(f"Unmerged Worktrees:  {unmerged_count}")
    print(f"Ahead of Upstream:   {ahead_count}")
    print()

    # Age distribution
    print("Worktree Age Distribution")
    print("-" * 60)
    for age_range, count in worktrees_by_age.items():
        bar = "█" * (count // 2 or 1) if count > 0 else ""
        print(f"{age_range:10} {bar} {count}")
    print()

    # Health score
    health_score = 100
    health_score += clean_count * 10
    health_score -= dirty_count * 5
    health_score -= worktrees_by_age["31-90d"] * 10
    health_score -= worktrees_by_age["90d+"] * 15
    health_score = max(0, min(100, health_score // (total_worktrees or 1)))

    print(f"Overall Health Score: {health_score}/100")
    if health_score >= 90:
        status = "Excellent"
        emoji = "🟢"
    elif health_score >= 70:
        status = "Good"
        emoji = "🟡"
    elif health_score >= 50:
        status = "Fair"
        emoji = "🟠"
    else:
        status = "Poor"
        emoji = "🔴"

    print(f"Status: {emoji} {status}")
    print()

    # Recommendations
    print("Recommendations")
    print("-" * 60)

    if dirty_count > 0:
        print(f"• {dirty_count} worktree(s) have uncommitted changes")
        print("  Action: Review and commit - use `cw unfinished` to see list")

    if unmerged_count > 0:
        print(f"• {unmerged_count} worktree(s) not merged to main branch")
        print("  Action: Merge completed work or continue development")

    if ahead_count > 0:
        print(f"• {ahead_count} worktree(s) have unpushed commits")
        print("  Action: Push commits or use `cw acp <name>`")

    stale_count = worktrees_by_age.get("31-90d", 0) + worktrees_by_age.get("90d+", 0)
    if stale_count > 0:
        print(f"• {stale_count} stale worktree(s) (30+ days old)")
        print("  Action: Run `cw prune-stale --days 30` to review")

    if total_worktrees > 15:
        print(f"• High worktree count ({total_worktrees})")
        print("  Action: Consider cleanup to improve organization")

    if not any([dirty_count, unmerged_count, ahead_count, stale_count, total_worktrees > 15]):
        print("✓ No immediate actions needed - keep up the good work!")

    print()

if __name__ == "__main__":
    analyze_worktrees()
