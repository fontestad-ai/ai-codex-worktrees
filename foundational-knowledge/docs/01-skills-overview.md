# Claude Code Skills Overview

## What Are Skills?

Skills represent folders containing instructions, scripts, and resources that Claude dynamically loads to enhance performance on specialized tasks. They enable Claude to handle company-specific workflows, data analysis procedures, and personal automation needs consistently.

## Key Characteristics

- **Token Efficient**: Each skill only uses 30-50 tokens until it's loaded. The full skill content only loads when Claude determines it's relevant.
- **On-Demand Loading**: Progressive disclosure manages context efficiently through three loading levels: metadata always available, SKILL.md triggered when needed, and bundled resources loaded on-demand.
- **Modular and Self-Contained**: Skills are modular packages that extend Claude's capabilities by providing specialized knowledge, workflows, and tools.

## Core Structure

Every skill requires a `SKILL.md` file with YAML frontmatter and optional bundled resources:

### Minimum Viable Structure
```
skill-name/
└── SKILL.md
```

### Full Structure
```
skill-name/
├── SKILL.md
├── scripts/          # Executable code for deterministic tasks
├── references/       # Documentation loaded into context as needed
└── assets/          # Output files like templates, images, or boilerplate
```

## SKILL.md File Format

### Required Components

1. **YAML Frontmatter** (delimited by `---`)
   - `name`: lowercase identifier with hyphens, matching the parent directory name
   - `description`: concise explanation of functionality and use cases

2. **Markdown Content**: Instructions using imperative language focusing on procedural knowledge

### Example Structure
```markdown
---
name: example-skill
description: Brief description of what the skill does and when Claude should use it
---

# Skill Instructions

[Instructions in imperative language, focusing on procedural knowledge]
```

### Optional Properties
- `license`: Identifies the skill's licensing terms
- `allowed-tools`: Specifies pre-approved tools (currently Claude Code only)
- `metadata`: Custom key-value pairs for extended properties

## Official Skill Categories

### Document Processing
- **docx**: Word document creation and analysis with tracked changes
- **pdf**: Text extraction, table processing, merging, splitting, form handling
- **pptx**: PowerPoint creation with layouts and templates
- **xlsx**: Excel spreadsheet manipulation with formulas and analysis

### Creative & Design
- **algorithmic-art**: Generative art using p5.js
- **canvas-design**: PNG and PDF visual design tools
- **slack-gif-creator**: Animated GIF optimization

### Development Tools
- **artifacts-builder**: React/Tailwind HTML artifact creation
- **mcp-builder**: Model Context Protocol server development
- **webapp-testing**: Playwright-based UI verification

### Enterprise Communication
- **brand-guidelines**: Brand standards application
- **internal-comms**: Status reports, newsletters, FAQs
- **skill-creator**: Interactive guided skill building

## Installation Methods

1. **Claude.ai**: Settings > Capabilities > Enable Skills toggle
2. **Claude Code**: `/plugin marketplace add anthropics/skills`
3. **API**: `/v1/skills` endpoint integration

## Creation Workflow (Six Steps)

1. **Concrete Examples** — Understand usage patterns through specific scenarios
2. **Planning Contents** — Identify scripts, references, and assets needed
3. **Initialize** — Generate skill directory template
4. **Edit the Skill** — Develop resources and update SKILL.md
5. **Package** — Validate and compress skill into distributable format
6. **Iterate** — Test in real workflows and refine based on results

## Best Practices

### Security
⚠️ **Critical**: Skills can execute arbitrary code. Only install from trusted sources.
- Review all SKILL.md files before enabling
- Audit scripts for suspicious permissions
- Exercise caution with sensitive data access
- Peer-review custom skills before team distribution

### Development Standards
- Maintain version control with git tags
- Document all dependencies clearly
- Provide specific usage examples
- Test across multiple scenarios
- Write concise frontmatter descriptions
- Use imperative language in instructions
- Focus on procedural knowledge beneficial to Claude

## Skills vs. Alternatives

- **Skills vs. MCP**: Skills handle task-specific expertise; MCP handles external API integration. They work together seamlessly.
- **Skills vs. System Prompts**: Skills load on-demand and stack automatically, while prompts remain static and require manual combination.

## Resources

- Official Skills Repository: https://github.com/anthropics/skills
- Agent Skills Specification: Version 1.0 (October 2025)
- License: Apache 2.0 for example skills
