# Claude Code Plugins Overview

## What Are Plugins?

Claude Code plugins are extensions that enhance Claude Code with custom slash commands, specialized agents, hooks, and MCP servers. They enable teams to establish consistent development practices across projects and can be installed with a single command.

## Plugin Components

A plugin can include any combination of:
1. **Slash Commands** — Custom prompts and workflows
2. **Specialized Agents** — Task-specific AI agents
3. **Hooks** — Lifecycle event handlers
4. **MCP Servers** — External tool integrations

## Standard Plugin Structure

```
plugin-name/
├── .claude-plugin/
│   └── plugin.json          # Plugin metadata
├── commands/                 # Optional: Slash commands
│   ├── command1.md
│   └── command2.md
├── agents/                   # Optional: Specialized agents
│   ├── agent1.json
│   └── agent2.json
├── hooks/                    # Optional: Hook scripts
│   ├── pre-tool-use.py
│   └── post-tool-use.sh
├── scripts/                  # Optional: Helper scripts
│   └── utility.py
└── README.md                 # Documentation
```

## Plugin Metadata (plugin.json)

```json
{
  "name": "plugin-name",
  "version": "1.0.0",
  "description": "Brief description of plugin functionality",
  "author": "Author Name",
  "repository": "github.com/user/plugin-name",
  "license": "MIT",
  "dependencies": {
    "python": ">=3.9",
    "node": ">=18.0.0"
  },
  "hooks": {
    "PreToolUse": "hooks/pre-tool-use.py",
    "PostToolUse": "hooks/post-tool-use.sh"
  },
  "commands": {
    "custom-command": "commands/custom-command.md"
  },
  "agents": {
    "custom-agent": "agents/custom-agent.json"
  }
}
```

## Official Plugins

### Agent SDK Development Plugin
**Purpose**: Build Claude Agent SDK applications
**Features**:
- `/new-sdk-app` command for project scaffolding
- SDK validation tools
- Development workflow automation

### Git Workflow Automation
**Purpose**: Streamline version control operations
**Features**:
- `/commit` — Smart commit with conventional commits
- `/commit-push-pr` — Complete git workflow automation
- Reduces context switching during development

### Automated Code Review
**Purpose**: AI-powered pull request reviews
**Features**:
- Multiple specialized review agents
- Confidence-based scoring
- False positive filtering
- Comprehensive feedback

### Feature Development Workflow
**Purpose**: Systematic feature implementation
**Features**:
- Seven-phase development approach
- Specialized agents for each phase:
  - Exploration agent
  - Architecture agent
  - Implementation agent
  - Testing agent
  - Quality assessment agent

## Installing Plugins

### NPM Installation (Required)
```bash
npm install -g @anthropic-ai/claude-code
```

### Plugin Installation
```bash
# Install from marketplace
claude plugin install plugin-name

# Install from URL
claude plugin install https://github.com/user/plugin-name

# Install from local directory
claude plugin install ./path/to/plugin
```

### Plugin Management
```bash
# List installed plugins
claude plugin list

# Update plugin
claude plugin update plugin-name

# Remove plugin
claude plugin remove plugin-name

# Enable/disable plugin
claude plugin enable plugin-name
claude plugin disable plugin-name
```

## Creating Custom Plugins

### Step 1: Initialize Plugin Structure
```bash
mkdir my-plugin
cd my-plugin
mkdir -p .claude-plugin commands agents hooks scripts
```

### Step 2: Create Plugin Metadata
Create `.claude-plugin/plugin.json`:
```json
{
  "name": "my-plugin",
  "version": "1.0.0",
  "description": "My custom plugin for Claude Code",
  "author": "Your Name"
}
```

### Step 3: Add Commands
Create `commands/my-command.md`:
```markdown
---
description: Description of what this command does
allowed-tools: [Bash, Read, Edit, Write]
---

Instructions for Claude to execute when command is called.
```

### Step 4: Add Hooks (Optional)
Create `hooks/post-tool-use.py`:
```python
#!/usr/bin/env python3
import sys
import json

# Read hook input
hook_data = json.load(sys.stdin)

# Process hook logic
# ...

# Return response
sys.exit(0)
```

### Step 5: Add Agents (Optional)
Create `agents/my-agent.json`:
```json
{
  "name": "my-agent",
  "description": "Specialized agent for specific task",
  "system_prompt": "You are an expert in...",
  "tools": ["Bash", "Read", "Edit", "Write"],
  "temperature": 0.7
}
```

### Step 6: Document Your Plugin
Create `README.md`:
```markdown
# My Plugin

## Overview
Brief description of plugin purpose

## Installation
\`\`\`bash
claude plugin install github.com/user/my-plugin
\`\`\`

## Commands
- `/my-command` — Description

## Hooks
- PostToolUse — Description

## Requirements
- Python 3.9+
- Dependencies...
```

## Plugin Best Practices

### Design Principles
1. **Single Responsibility**: Each plugin should solve one problem well
2. **Composability**: Plugins should work together seamlessly
3. **Documentation**: Clear, comprehensive documentation
4. **Versioning**: Use semantic versioning
5. **Dependencies**: Declare all dependencies explicitly

### Development Standards
1. **Standard Structure**: Follow the canonical plugin layout
2. **Metadata**: Complete plugin.json with all required fields
3. **Testing**: Test all commands and hooks thoroughly
4. **Examples**: Provide usage examples in README
5. **Error Handling**: Graceful error handling with helpful messages

### Security
1. **Input Validation**: Validate all user inputs
2. **Permissions**: Minimize required permissions
3. **Secrets**: Never hardcode credentials
4. **Audit**: Review all executable code
5. **Trust**: Only install plugins from trusted sources

### Distribution
1. **Version Control**: Use git for version tracking
2. **Releases**: Tag releases with version numbers
3. **Changelog**: Maintain CHANGELOG.md
4. **License**: Include LICENSE file
5. **Contributing**: Add CONTRIBUTING.md for contributors

## Plugin Integration Patterns

### Command + Hook Integration
```json
{
  "commands": {
    "deploy": "commands/deploy.md"
  },
  "hooks": {
    "PreToolUse": "hooks/deployment-guard.py"
  }
}
```

The hook can validate deployment preconditions before the command executes.

### Multi-Agent Workflow
```json
{
  "commands": {
    "feature": "commands/feature-workflow.md"
  },
  "agents": {
    "planner": "agents/planner.json",
    "implementer": "agents/implementer.json",
    "reviewer": "agents/reviewer.json"
  }
}
```

The command orchestrates multiple specialized agents for complex workflows.

### Tool Integration via MCP
```json
{
  "mcp_servers": {
    "custom-api": {
      "command": "python",
      "args": ["scripts/mcp-server.py"],
      "env": {
        "API_KEY": "${API_KEY}"
      }
    }
  }
}
```

Expose external APIs through MCP for Claude to use.

## Advanced Features

### Dynamic Configuration
Plugins can read configuration from:
- Environment variables
- `.claude/settings.json`
- Project-specific config files

### Context Sharing
Plugins can share state through:
- Environment variables
- Temporary files
- Database connections (for persistent state)

### Conditional Activation
Plugins can activate based on:
- Project type detection
- File patterns
- Git repository settings
- Environment detection

## Community Plugins

### Notable Examples
1. **TDD Workflow** — Test-driven development automation
2. **API Documentation Generator** — Auto-generate API docs
3. **Database Migration Manager** — Handle schema changes
4. **CI/CD Integration** — Continuous integration workflows
5. **Code Analysis Suite** — Static analysis and linting

### Plugin Repositories
- Official Plugins: https://github.com/anthropics/claude-code/tree/main/plugins
- Community Hub: https://github.com/hesreallyhim/awesome-claude-code
- Plugin Registry: (Coming soon)

## Debugging Plugins

### Enable Debug Mode
```bash
# Run Claude Code with debug logging
claude --debug

# Check plugin logs
tail -f ~/.claude/logs/plugins.log
```

### Common Issues
1. **Plugin Not Loading**
   - Check plugin.json syntax
   - Verify file permissions
   - Check dependency installation

2. **Commands Not Working**
   - Verify command file location
   - Check markdown syntax
   - Review allowed-tools

3. **Hooks Failing**
   - Test hook script independently
   - Check input/output format
   - Verify executable permissions

## Publishing Plugins

### Preparation
1. Complete documentation
2. Add usage examples
3. Include comprehensive tests
4. Tag release version
5. Update CHANGELOG

### Distribution Channels
1. **GitHub**: Primary distribution method
2. **NPM**: For npm-based plugins
3. **Plugin Marketplace**: Official registry (future)
4. **Team Repository**: Internal enterprise distribution

## Resources

- Plugin Development Guide: https://docs.claude.com/en/docs/claude-code/plugins
- Plugin Examples: https://github.com/anthropics/claude-code/tree/main/plugins
- Community Plugins: https://github.com/hesreallyhim/awesome-claude-code
- Plugin Template: https://github.com/anthropics/claude-plugin-template (example URL)
