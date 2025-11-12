# Claude Code Slash Commands Overview

## What Are Slash Commands?

Slash commands allow you to define frequently-used prompts as Markdown files that Claude Code can execute. They organize common workflows and enable team collaboration through shared command libraries.

## Command Scopes

### Project Commands
- **Location**: `.claude/commands/`
- **Scope**: Stored in repository, shared with team
- **Use Case**: Project-specific workflows, team standards

### Personal Commands
- **Location**: `~/.claude/commands/`
- **Scope**: Available across all projects
- **Use Case**: Personal workflows, individual preferences

## Creating Commands

### Basic Structure

1. Create a Markdown file in the commands directory
2. The filename becomes the command name
3. The file content becomes the prompt

```bash
# Project command
mkdir -p .claude/commands
echo "Analyze this code for performance issues and suggest optimizations" > .claude/commands/optimize.md

# Personal command
mkdir -p ~/.claude/commands
echo "Review this code for security vulnerabilities" > ~/.claude/commands/security-review.md
```

### Using Commands

```bash
/optimize           # Runs the optimize.md prompt
/security-review    # Runs the security-review.md prompt
```

## Advanced Features

### 1. Namespacing with Directories

Organize commands into subdirectories:

```
.claude/commands/
├── frontend/
│   ├── component.md
│   └── style.md
└── backend/
    ├── api.md
    └── database.md
```

Usage:
```bash
/project:frontend:component
/project:backend:api
```

### 2. YAML Frontmatter

Add metadata and configuration to commands:

```markdown
---
description: Optimize code for performance
allowed-tools: [Bash, Read, Edit]
tags: [performance, optimization]
---

Analyze the current file for performance bottlenecks.
Focus on:
1. Algorithm complexity
2. Memory usage
3. I/O operations

Suggest specific optimizations with code examples.
```

### 3. Arguments

Commands can accept arguments:

```markdown
---
description: Run tests for specific module
---

Run all tests for the $1 module.
If tests fail, analyze the errors and suggest fixes.

Additional args: $ARGUMENTS
```

Usage:
```bash
/test-module authentication --verbose
```

### 4. Bash Execution

Execute bash commands within prompts (requires `allowed-tools` in frontmatter):

```markdown
---
allowed-tools: [Bash]
---

Current git status:
!git status

Analyze the changes and suggest a commit message.
```

## Built-in Commands

### Essential Commands
- `/help` — Show all available commands
- `/exit` — End current session
- `/clear` — Clear conversation history

### Context Management
- `/compact` — Reduce context size
- `/microcompact` — Smart context cleanup

### System Information
- `/bashes` — List background processes
- `/commands` — List all slash commands
- `/hooks` — Show configured hooks
- `/skills` — List available Skills

### Development
- `/bug` — Report a bug to Anthropic
- `/feedback` — Send feedback

## Example Command Patterns

### Code Review Command
```markdown
---
description: Perform comprehensive code review
allowed-tools: [Read, Grep, Bash]
---

Perform a thorough code review of the current changes:

1. Code Quality
   - Readability and maintainability
   - Adherence to project conventions
   - Code complexity analysis

2. Potential Issues
   - Logic errors
   - Edge cases
   - Performance concerns

3. Security
   - Input validation
   - Authentication/authorization
   - Data exposure risks

4. Testing
   - Test coverage adequacy
   - Missing test cases

Provide specific, actionable feedback with line references.
```

### Feature Planning Command
```markdown
---
description: Plan implementation for new feature
---

Let's plan the implementation for: $1

Break down the feature into:
1. Technical requirements
2. Architecture decisions
3. Implementation steps
4. Testing strategy
5. Potential challenges

Create a detailed checklist for implementation.
```

### Documentation Command
```markdown
---
description: Generate comprehensive documentation
allowed-tools: [Read, Write, Grep]
---

Generate documentation for the current codebase:

1. Read relevant source files
2. Identify public APIs and functions
3. Generate markdown documentation including:
   - Overview and purpose
   - API reference
   - Usage examples
   - Configuration options

Save as DOCUMENTATION.md in the project root.
```

### Refactoring Command
```markdown
---
description: Suggest refactoring improvements
---

Analyze the selected code for refactoring opportunities:

1. Code Smells
   - Duplicated code
   - Long methods
   - Large classes
   - Complex conditionals

2. Design Patterns
   - Applicable patterns
   - Improvement opportunities

3. Refactoring Plan
   - Step-by-step approach
   - Risk assessment
   - Testing strategy

Prioritize suggestions by impact and effort.
```

## Community Command Collections

### Claude Command Suite
- **Repository**: qdhenry/Claude-Command-Suite
- **Features**: 148+ slash commands, 54 AI agents, comprehensive workflows
- **Categories**: Code review, feature creation, security auditing, architecture

### Production-Ready Commands
- **Repository**: wshobson/commands
- **Installation**: Clone into `~/.claude/`
- **Focus**: Battle-tested production workflows

### Awesome Claude Code
- **Repository**: hesreallyhim/awesome-claude-code
- **Content**: Curated list of commands, files, and workflows
- **Features**: Usage dashboard, analytics

## Best Practices

### Command Design
1. **Single Responsibility**: Each command should have one clear purpose
2. **Clear Naming**: Use descriptive, action-oriented names
3. **Documentation**: Include description in frontmatter
4. **Flexibility**: Support arguments where appropriate

### Organization
1. **Group Related Commands**: Use subdirectories for namespacing
2. **Version Control**: Track commands in git
3. **Team Alignment**: Standardize project commands across team
4. **Personal Customization**: Keep personal commands separate

### Content
1. **Imperative Language**: Use clear, direct instructions
2. **Structure**: Break complex tasks into numbered steps
3. **Context**: Provide relevant background when needed
4. **Examples**: Include example outputs when helpful

### Security
1. **Allowed Tools**: Restrict tool access in frontmatter
2. **Input Validation**: Be cautious with command arguments
3. **Sensitive Data**: Avoid hardcoding credentials
4. **Review**: Audit commands before team distribution

## SDK Integration

Slash commands can be integrated with the Claude Agent SDK:

```python
from claude_sdk import ClaudeSDKClient

client = ClaudeSDKClient()

# Execute custom command
response = client.execute_command("optimize", context={"file": "app.py"})
```

## Advanced Patterns

### Conditional Execution
```markdown
---
description: Smart test runner
allowed-tools: [Bash]
---

!git diff --name-only

Run tests for modified files:
- Python files: pytest
- JavaScript files: npm test
- Go files: go test

Report results with coverage analysis.
```

### Multi-Stage Workflows
```markdown
---
description: Deploy to production
allowed-tools: [Bash]
---

Production deployment checklist:

1. Pre-deployment
   !git status
   - Verify clean working directory
   - Check current branch

2. Build
   !npm run build
   - Ensure successful build

3. Tests
   !npm test
   - All tests must pass

4. Deploy
   - Review deployment plan
   - Execute deployment
   - Verify health checks

Pause for confirmation before each stage.
```

### Context-Aware Commands
```markdown
---
description: Smart documentation updater
allowed-tools: [Read, Write, Grep, Bash]
---

Update documentation based on code changes:

!git diff --name-only HEAD~1

For each changed file:
1. Read current documentation
2. Analyze code changes
3. Update relevant docs
4. Add migration notes if needed

Generate changelog entry.
```

## Resources

- Official Documentation: https://docs.claude.com/en/docs/claude-code/slash-commands
- SDK Reference: https://docs.claude.com/en/docs/claude-code/sdk/sdk-slash-commands
- Community Examples:
  - https://github.com/qdhenry/Claude-Command-Suite
  - https://github.com/wshobson/commands
  - https://github.com/hesreallyhim/awesome-claude-code
