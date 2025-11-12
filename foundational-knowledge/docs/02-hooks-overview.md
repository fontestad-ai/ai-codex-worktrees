# Claude Code Hooks Overview

## What Are Hooks?

Hooks are user-defined shell commands that execute at various points in Claude Code's lifecycle, providing deterministic control over Claude Code's behavior. They intercept Claude's operations at specific points and can examine actions to approve, modify, or block them.

## Hook Event Types

### 1. UserPromptSubmit
**When**: Triggered when you send a message
**Use Cases**:
- Prompt validation
- Custom pre-processing of user input
- Adding context or metadata to prompts

### 2. PreToolUse
**When**: Before Claude Code runs any tool/command
**Use Cases**:
- Blocking dangerous commands
- Permission checks
- Command validation
- Logging command attempts

### 3. PostToolUse
**When**: After file edits or command executions complete
**Use Cases**:
- Automatic formatting (prettier, black, gofmt)
- Validation and linting
- Git operations
- File processing

### 4. SessionStart
**When**: When Claude Code session begins
**Use Cases**:
- Environment setup
- Loading project-specific configuration
- Initial health checks

### 5. SessionEnd
**When**: When Claude Code session ends
**Use Cases**:
- Cleanup operations
- Session logging
- Report generation

### 6. Stop
**When**: When the main agent stops
**Use Cases**:
- Intermediate checkpoints
- State saving

### 7. SubagentStop
**When**: When a subagent completes
**Use Cases**:
- Subagent result processing
- Aggregation of parallel work

### 8. PreCompact
**When**: Before context compaction
**Use Cases**:
- Preserving important context
- Custom compaction logic

### 9. SessionCrash
**When**: When session crashes unexpectedly
**Use Cases**:
- Error reporting
- Recovery operations

## Hook Configuration

### Location
Hooks are configured in settings files:
- User settings: `~/.claude/settings.json`
- Project settings: `.claude/settings.json`
- Local settings: `.claude/settings.local.json`

### Configuration Format

```json
{
  "hooks": {
    "PreToolUse": {
      "command": "python .claude/hooks/validate_command.py",
      "async": false
    },
    "PostToolUse": {
      "command": "bash .claude/hooks/format.sh",
      "async": true
    }
  }
}
```

## Hook Response Modes

### 1. Simple Exit Codes
- `exit 0`: Allow the operation to proceed
- `exit 1` (or any non-zero): Block the operation

### 2. Advanced JSON Control
Return JSON on stdout for fine-grained control:

```json
{
  "allowed": true,
  "message": "Operation approved with modifications",
  "modified_input": {...}
}
```

## Hook Input Format

Hooks receive JSON input via stdin containing:
- Event type
- Tool information
- Input parameters
- Context data

Example for PreToolUse:
```json
{
  "event": "PreToolUse",
  "tool_name": "Bash",
  "tool_input": {
    "command": "rm -rf /",
    "description": "Clean up files"
  }
}
```

## Implementation Patterns

### Python Example: Command Logger
```python
#!/usr/bin/env python3
import sys
import json
from datetime import datetime

# Read hook input
hook_data = json.load(sys.stdin)

# Log the command
with open(".claude/command-log.txt", "a") as f:
    timestamp = datetime.now().isoformat()
    command = hook_data.get("tool_input", {}).get("command", "")
    f.write(f"{timestamp}: {command}\n")

# Allow operation
sys.exit(0)
```

### Bash Example: Auto-formatter
```bash
#!/bin/bash
# Read JSON from stdin
input=$(cat)

# Extract file path
file=$(echo "$input" | jq -r '.tool_input.file_path // empty')

# Format Python files with Black
if [[ "$file" == *.py ]]; then
    black "$file" 2>/dev/null
fi

# Allow operation
exit 0
```

### Multi-Language Formatter
```bash
#!/bin/bash
input=$(cat)
file=$(echo "$input" | jq -r '.tool_input.file_path // empty')

case "$file" in
    *.ts|*.tsx|*.js|*.jsx)
        biome format --write "$file" 2>/dev/null || prettier --write "$file" 2>/dev/null
        ;;
    *.py)
        ruff format "$file" 2>/dev/null || black "$file" 2>/dev/null
        ;;
    *.go)
        goimports -w "$file" 2>/dev/null && gofmt -w "$file" 2>/dev/null
        ;;
    *.md)
        prettier --write "$file" 2>/dev/null
        ;;
esac

exit 0
```

## Common Use Cases

### 1. Notifications
Customize how you get notified when Claude Code is awaiting input:
- Desktop notifications
- Slack/Discord messages
- Email alerts

### 2. Automatic Formatting
Run formatters on specific file types:
- prettier for TypeScript/JavaScript
- black/ruff for Python
- gofmt for Go

### 3. Logging
Track and count all executed commands:
- Command history
- Usage analytics
- Audit trails

### 4. Custom Permissions
Block modifications to specific files or directories:
- Production files
- Configuration files
- Sensitive data

### 5. Validation
Ensure code quality before commits:
- Linting
- Type checking
- Security scans

## Best Practices

### Performance
- Use `async: true` for non-blocking operations
- Keep hook execution time minimal
- Cache results when possible

### Security
- Validate all inputs
- Use absolute paths
- Avoid executing untrusted code
- Log security-relevant operations

### Debugging
- Log to separate files for troubleshooting
- Include timestamps in logs
- Return meaningful error messages
- Test hooks independently

### Organization
- Store hook scripts in `.claude/hooks/` or `.claude/scripts/`
- Version control your hooks
- Document hook behavior
- Share hooks with team via git

## SDK Support

The Claude Agent SDK supports hooks defined as Python functions:

```python
from claude_sdk import ClaudeSDKClient

def pre_tool_use_hook(event_data):
    # Custom processing
    return {"allowed": True}

client = ClaudeSDKClient(hooks={"PreToolUse": pre_tool_use_hook})
```

## Resources

- Official Hooks Documentation: https://docs.claude.com/en/docs/claude-code/hooks
- Hooks Guide: https://docs.claude.com/en/docs/claude-code/hooks-guide
- Example Repositories:
  - https://github.com/disler/claude-code-hooks-mastery
  - https://github.com/GowayLee/cchooks
  - https://github.com/decider/claude-hooks
