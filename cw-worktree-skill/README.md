# CW Worktree Skill for Claude Code

> **Comprehensive skill and plugin for managing git worktrees using the cw (Codex Worktree) helper tool**

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-green.svg)](https://github.com/yourusername/ai-codex-worktrees)

## Overview

The CW Worktree Skill is a comprehensive Claude Code skill that provides deep integration with the `cw` (Codex Worktree) helper tool. It combines custom slash commands, automated hooks, helper scripts, and specialized prompts to create a seamless, intelligent worktree management experience.

### What's Included

- **📚 Master Skill**: Comprehensive SKILL.md with complete cw documentation
- **🔧 5 Custom Slash Commands**: Interactive workflows for common operations
- **🪝 4 Smart Hooks**: Automation for validation, formatting, and context management
- **🛠️ 2 Helper Scripts**: Analysis and health monitoring tools
- **📦 Plugin Configuration**: Ready-to-use Claude Code plugin
- **📖 Documentation**: Examples, guides, and best practices

## Features

### Slash Commands

- **`/cw-create`**: Create new worktree with interactive guidance
- **`/cw-status`**: Generate comprehensive status report with analysis
- **`/cw-cleanup`**: Interactive cleanup assistant with safety checks
- **`/cw-migrate`**: Migrate existing projects to cw workflow
- **`/cw-workflow`**: Optimize workflow with personalized recommendations

### Automated Hooks

- **PreToolUse**: Validates cw operations before execution, prevents unsafe actions
- **PostToolUse**: Auto-formats code after edits (Python, TypeScript, Go, Rust, etc.)
- **SessionStart**: Loads worktree context and configuration automatically
- **SessionEnd**: Generates session summary with actionable next steps

### Helper Scripts

- **cw-analyze.py**: Analyzes worktree usage patterns and provides insights
- **cw-health-check.sh**: Quick health assessment with recommendations

## Installation

### Prerequisites

- Python 3.9 or higher
- Git 2.15 or higher
- jq 1.6 or higher (for JSON processing)
- Claude Code CLI

### Install CW Tool

1. Clone the repository:
```bash
git clone https://github.com/yourusername/ai-codex-worktrees.git ~/tools/cw
```

2. Add to your shell configuration (`~/.zshrc` or `~/.zprofile`):
```bash
source ~/tools/cw/cw.sh
```

3. Reload your shell:
```bash
source ~/.zshrc
```

4. Verify installation:
```bash
cw config
```

### Install Skill

#### Option 1: As a Skill (Recommended)

Copy the skill directory to your skills location:

```bash
# For Claude Code
cp -r cw-worktree-skill ~/.claude/skills/

# Or use Claude Code plugin system
claude plugin install /path/to/cw-worktree-skill
```

#### Option 2: Manual Installation

1. **Copy Slash Commands**:
```bash
mkdir -p ~/.claude/commands
cp cw-worktree-skill/commands/*.md ~/.claude/commands/
```

2. **Install Hooks**:
```bash
mkdir -p ~/.claude/hooks
cp cw-worktree-skill/hooks/* ~/.claude/hooks/
chmod +x ~/.claude/hooks/*
```

3. **Configure Hooks** in `~/.claude/settings.json`:
```json
{
  "hooks": {
    "PreToolUse": {
      "command": "python3 ~/.claude/hooks/pre-tool-use-cw-validator.py"
    },
    "PostToolUse": {
      "command": "bash ~/.claude/hooks/post-tool-use-auto-format.sh",
      "async": true
    },
    "SessionStart": {
      "command": "bash ~/.claude/hooks/session-start-cw-context.sh",
      "async": true
    },
    "SessionEnd": {
      "command": "bash ~/.claude/hooks/session-end-cw-summary.sh",
      "async": true
    }
  }
}
```

4. **Install Helper Scripts**:
```bash
mkdir -p ~/.local/bin
cp cw-worktree-skill/scripts/* ~/.local/bin/
chmod +x ~/.local/bin/cw-*.{py,sh}
```

## Quick Start

### Basic Usage

1. **Create a worktree**:
```bash
cw my-feature
# or use the interactive command
/cw-create
```

2. **Check status**:
```bash
cw unfinished
# or use the comprehensive report
/cw-status
```

3. **Cleanup old worktrees**:
```bash
cw prune-stale --days 30
# or use the interactive assistant
/cw-cleanup
```

### Example Workflows

#### Feature Development
```bash
# Start new feature
cw feature-auth

# Work in the worktree (Claude Code launches automatically)
# ... make changes ...

# Commit and push when ready
cw acp feature-auth
```

#### Code Review
```bash
# Create review worktree from PR
cw review-pr-123 --branch pull/123/head --no-track

# Review in editor
cw edit review-pr-123

# Clean up when done
cw remove review-pr-123
```

#### Experimentation
```bash
# Create experimental worktree
cw experiment-refactor

# Try different approaches
# ...

# If successful, merge
cw acp experiment-refactor

# If not, just delete
cw remove experiment-refactor
```

## Configuration

### Environment Variables

Add to your `~/.zshrc` or `~/.zprofile`:

```bash
# Core Configuration
export CW_BASE_DIR="${HOME}/worktrees"
export CW_BRANCH_PREFIX="codex/"
export CW_CODEX_CMD="codex --dangerously-bypass-approvals-and-sandbox"

# Editor Integration
export CW_EDITOR_CMD="cursor {path}"  # or "code {path}"

# Features
export CW_COPY_ENV=1                   # Copy .env files to worktrees
export CW_LINK_NODE_MODULES=1          # Symlink node_modules
export CW_UNFINISHED_PAGER="more -S"   # Pager for unfinished command

# Environment File Handling
export CW_ENV_PATTERNS=".env,.env.local,.env.*.local"
export CW_ENV_RECURSIVE=0              # Don't search nested directories
export CW_ENV_OVERWRITE=0              # Preserve existing .env files

# Source cw
source ~/tools/cw/cw.sh
```

### Recommended Aliases

```bash
# Add to ~/.zshrc
alias cws='cw unfinished'              # Status check
alias cwc='cw create'                  # Quick create
alias cwe='cw edit'                    # Quick edit
alias cwl='cw list --all'              # List all
alias cwclean='cw prune-stale --yes'   # Quick cleanup
alias cwacp='cw acp'                   # Auto commit-push
```

## Usage Examples

### Using Slash Commands

#### Create New Worktree
```
/cw-create

# Claude will ask:
# 1. Worktree name?
# 2. Branch name (optional)?
# 3. Starting point (optional)?
# 4. Purpose?

# Then guide you through the creation process
```

#### Comprehensive Status Report
```
/cw-status

# Generates:
# - Executive summary
# - Active worktrees list
# - Worktrees needing attention
# - Cleanup candidates
# - Repository distribution
# - Recommendations
# - Health score
```

#### Interactive Cleanup
```
/cw-cleanup

# Guides you through:
# 1. Safety check
# 2. Worktree categorization
# 3. Cleanup plan
# 4. Execution with confirmation
# 5. Post-cleanup report
```

### Using Helper Scripts

#### Analyze Usage Patterns
```bash
python3 ~/.local/bin/cw-analyze.py

# Outputs:
# - Total worktrees and repositories
# - Health metrics
# - Age distribution
# - Overall health score
# - Specific recommendations
```

#### Health Check
```bash
bash ~/.local/bin/cw-health-check.sh

# Checks:
# - cw installation
# - Python and Git versions
# - Configuration
# - Worktree counts
# - Unfinished work
# - Stale worktrees
# - Formatters
# - Disk space
# - Shell integration
```

## Hooks in Action

### PreToolUse Hook

Validates cw operations:
```bash
# Example: Trying to remove active worktree
cw remove my-feature
# ❌ Cannot remove currently active worktree 'my-feature'. Please navigate out first.

# Example: Using force flag
cw prune-stale --yes --force
# ⚠️  Force operation - bypassing safety checks.
```

### PostToolUse Hook

Auto-formats after edits:
```bash
# After editing a Python file
# ✓ Formatted Python file with black: src/app.py

# After editing TypeScript
# ✓ Formatted JS/TS file with prettier: src/components/Button.tsx
```

### SessionStart Hook

Loads context automatically:
```bash
# When starting Claude Code in a worktree
# 🔧 CW Worktree Context Loading...
#    Worktree: feature-auth
#    Repository: my-project
#    Branch: feature/authentication
#    ✓ Working directory clean
# ✓ CW Context Loaded
```

### SessionEnd Hook

Generates session summary:
```bash
# When exiting Claude Code
# ════════════════════════════════
# CW Worktree Session Summary
# ════════════════════════════════
# Worktree: feature-auth
# Branch: feature/authentication
# ⚠️  Uncommitted Changes: 3 file(s)
# ...
# Next Actions:
#   • Commit & push: cw acp feature-auth
# ════════════════════════════════
```

## Advanced Usage

### Team Collaboration

Create shared configuration (`.cwrc` in repository root):

```bash
#!/bin/bash
# Team CW Configuration

export CW_BRANCH_PREFIX="team/"
export CW_BASE_DIR="${HOME}/team-worktrees"
export CW_COPY_ENV=1
export CW_ENV_PATTERNS=".env,.env.local,.env.*.local"
export CW_LINK_NODE_MODULES=1
```

Team members source this file:
```bash
source .cwrc
```

### Automated Cleanup

Set up weekly cleanup with cron:

```bash
# Add to crontab (crontab -e)
30 3 * * 0 /usr/bin/env zsh -lc 'source ~/.zshrc && cw prune-stale --all --yes --days 30' >> ~/.cw-cleanup.log 2>&1
```

### Custom Workflow Templates

Create workflow templates:

```bash
# ~/.cw/templates/feature.sh
#!/bin/bash
FEATURE_NAME=$1
cw create "feature-${FEATURE_NAME}" --branch "feature/${FEATURE_NAME}"

# Usage
bash ~/.cw/templates/feature.sh authentication
```

## Troubleshooting

### Common Issues

#### Hooks not executing
```bash
# Check permissions
ls -la ~/.claude/hooks/
chmod +x ~/.claude/hooks/*

# Check hook configuration
cat ~/.claude/settings.json
```

#### Slash commands not found
```bash
# Verify commands directory
ls ~/.claude/commands/

# Check if Claude Code can access them
claude commands list
```

#### cw command not found
```bash
# Check shell integration
type cw

# Re-source shell configuration
source ~/.zshrc

# Verify cw.sh path
echo $PATH
```

## Contributing

Contributions are welcome! Please see:
- [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community standards

## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built for the Claude Code CLI
- Inspired by the git worktree workflow
- Thanks to all contributors and users

## Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/ai-codex-worktrees/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/ai-codex-worktrees/discussions)
- **Documentation**: [Full Documentation](docs/)

## Roadmap

- [ ] Additional specialized agents
- [ ] Integration with CI/CD systems
- [ ] Web dashboard for worktree management
- [ ] VS Code extension integration
- [ ] Team analytics and reporting
- [ ] Custom worktree templates
- [ ] GitHub Actions integration

---

**Made with ❤️ for the Claude Code community**
