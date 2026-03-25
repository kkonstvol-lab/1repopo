---
name: writing-skills
description: Creates and refines Agent Skills (SKILL.md files) following official best practices. Use when the user asks to create, improve, review, or refactor a Skill, or when generating SKILL.md files for any purpose.
---

# Writing Agent Skills

## Core principles

1. **Conciseness is key.** Context window is a shared resource. Only add what Claude doesn't already know. Challenge every paragraph: "Does this justify its token cost?"
2. **Match freedom to fragility.** High freedom for flexible tasks (text instructions), medium for preferred patterns (pseudocode), low for fragile operations (exact scripts).
3. **Progressive disclosure.** SKILL.md is a table of contents. Heavy details go in separate files loaded on demand.
4. **Evaluation-driven.** Build evaluations BEFORE writing docs. Test on real tasks, not imagined scenarios.

## YAML frontmatter rules

```yaml
---
name: my-skill-name
description: Does X and Y. Use when the user asks about Z or mentions W.
---
```

### `name` constraints
- Max 64 characters
- Only lowercase letters, numbers, hyphens
- No XML tags
- No reserved words: "anthropic", "claude"

### `description` constraints
- Non-empty, max 1024 characters
- No XML tags
- **Always third person** ("Processes files", NOT "I process files" or "You can process files")
- Must include BOTH what the skill does AND when to use it
- Include specific trigger terms for discovery among 100+ skills

## SKILL.md body rules

- **Max 500 lines.** Split into separate files if approaching this limit.
- Reference files **one level deep** from SKILL.md only. No chains: SKILL.md → a.md → b.md.
- Files >100 lines need a table of contents at the top.
- Use forward slashes in paths always: `reference/guide.md`, never `reference\guide.md`.

## Naming conventions

Prefer **gerund form** (verb + -ing):
- `processing-pdfs`, `analyzing-spreadsheets`, `managing-databases`

Acceptable alternatives:
- Noun phrases: `pdf-processing`
- Action-oriented: `process-pdfs`

Avoid: `helper`, `utils`, `tools`, `documents`, `data`

## Structuring content

### Simple skill — everything in SKILL.md

For small skills (<100 lines of instructions), keep it all in one file.

### Complex skill — progressive disclosure

```text
my-skill/
├── SKILL.md              # Overview + navigation (loaded when triggered)
├── reference.md          # Detailed reference (loaded as needed)
├── examples.md           # Usage examples (loaded as needed)
└── scripts/
    └── validate.py       # Utility script (executed, not loaded)
```

In SKILL.md, link to files explicitly:
```markdown
**Advanced features**: See [reference.md](reference.md)
**Examples**: See [examples.md](examples.md)
```

### Domain-specific organization

For multi-domain skills, organize by domain so Claude loads only what's relevant:
```text
├── SKILL.md
└── reference/
    ├── finance.md
    ├── sales.md
    └── product.md
```

## Writing instructions

### Degrees of freedom

**High freedom** — multiple valid approaches, context-dependent:
```markdown
1. Analyze the code structure
2. Check for potential bugs
3. Suggest improvements
```

**Medium freedom** — preferred pattern with variation:
````markdown
Use this template and customize as needed:
```python
def generate_report(data, format="markdown"):
    ...
```
````

**Low freedom** — fragile, must be exact:
````markdown
Run exactly this script:
```bash
python scripts/migrate.py --verify --backup
```
Do not modify the command or add additional flags.
````

### Workflows for complex tasks

Provide checklists Claude can track:
```markdown
Task Progress:
- [ ] Step 1: Analyze input
- [ ] Step 2: Create plan
- [ ] Step 3: Validate plan
- [ ] Step 4: Execute
- [ ] Step 5: Verify output
```

### Feedback loops

Always include validation cycles for quality-critical work:
```markdown
1. Make changes
2. Validate: `python scripts/validate.py`
3. If fails → fix → validate again
4. Only proceed when validation passes
```

### Plan-validate-execute for batch operations

For complex/destructive tasks, create verifiable intermediate output:
1. Analyze → create `changes.json`
2. Validate `changes.json` with script
3. Execute only after validation passes

## Content guidelines

- **No time-sensitive info.** Use "old patterns" `<details>` section for deprecated approaches.
- **Consistent terminology.** Pick one term, use it everywhere. Not "endpoint" + "URL" + "route".
- **One default approach.** Don't list 5 libraries. Give one recommended default + escape hatch for edge cases.
- **Concrete examples > abstract descriptions.** Use input/output pairs.

## Scripts best practices

See [scripts-guide.md](scripts-guide.md) for detailed guidance on writing utility scripts.

Key rules:
- **Solve, don't punt.** Handle errors in scripts, don't fail and let Claude figure it out.
- **No magic numbers.** Document every constant with reasoning.
- **Make execution intent clear:** "Run `script.py`" (execute) vs "See `script.py`" (read as reference).
- **List dependencies explicitly.** Don't assume packages are installed.
- **MCP tools: use fully qualified names.** Format: `ServerName:tool_name`.

## Quality checklist

Before finalizing any skill, verify:

### Core quality
- [ ] Description is specific, third person, includes triggers
- [ ] `name` follows constraints (lowercase, hyphens, ≤64 chars)
- [ ] `description` ≤1024 chars, no XML tags, no reserved words
- [ ] Body ≤500 lines
- [ ] References one level deep
- [ ] No time-sensitive information
- [ ] Consistent terminology
- [ ] Concrete examples provided
- [ ] Progressive disclosure where needed
- [ ] Workflows have clear steps + checklists

### Scripts (if applicable)
- [ ] Scripts handle errors explicitly
- [ ] No magic constants
- [ ] Dependencies listed
- [ ] Forward slashes in all paths
- [ ] Validation/feedback loops included

### Testing
- [ ] At least 3 evaluation scenarios created
- [ ] Tested with target models (Haiku needs more detail, Opus less)
- [ ] Tested with real usage, not just imagined scenarios
