# Scripts Guide for Agent Skills

## Contents
- When to use scripts
- Error handling
- Constants and configuration
- Dependencies
- Execution vs reference
- Visual analysis
- Verifiable intermediate outputs

## When to use scripts

Pre-made scripts are better than Claude-generated code when:
- **Reliability matters** — tested scripts > generated code
- **Token savings** — no need to include code in context, only output
- **Consistency** — same behavior across uses
- **Deterministic operations** — validation, formatting, data processing

## Error handling

**Solve, don't punt.** Scripts must handle errors themselves.

Good:
```python
def process_file(path):
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        print(f"File {path} not found, creating default")
        with open(path, "w") as f:
            f.write("")
        return ""
    except PermissionError:
        print(f"Cannot access {path}, using default")
        return ""
```

Bad:
```python
def process_file(path):
    return open(path).read()  # fails, Claude figures it out
```

## Constants and configuration

Every constant must be justified. No "voodoo constants."

Good:
```python
# HTTP requests typically complete within 30 seconds
# Longer timeout accounts for slow connections
REQUEST_TIMEOUT = 30

# Most intermittent failures resolve by the second retry
MAX_RETRIES = 3
```

Bad:
```python
TIMEOUT = 47  # Why 47?
RETRIES = 5   # Why 5?
```

## Dependencies

- **claude.ai runtime:** Can install from npm, PyPI, pull from GitHub
- **Claude API runtime:** No network access, no package installation

Always list required packages explicitly:
````markdown
Install required package: `pip install pypdf`

```python
from pypdf import PdfReader
reader = PdfReader("file.pdf")
```
````

Never assume packages are available.

## Execution vs reference

Make intent explicit in SKILL.md instructions:

- **Execute** (most common): "Run `analyze_form.py` to extract fields"
- **Read as reference** (for complex logic): "See `analyze_form.py` for the extraction algorithm"

Execution is preferred — more reliable, more token-efficient.

## Visual analysis

When inputs can be rendered as images, use Claude's vision:
```markdown
1. Convert PDF to images: `python scripts/pdf_to_images.py form.pdf`
2. Analyze each page image to identify form fields
3. Claude sees field locations and types visually
```

## Verifiable intermediate outputs

For batch/destructive operations, use the plan-validate-execute pattern:

1. **Analyze** — understand the inputs
2. **Create plan file** — structured format (e.g., `changes.json`)
3. **Validate plan** — run validation script against the plan
4. **Execute** — apply changes only after validation passes
5. **Verify** — confirm results

Make validation scripts verbose:
```
"Field 'signature_date' not found. Available fields: customer_name, order_total, signature_date_signed"
```

This catches errors before they become problems.

## MCP tool references

Always use fully qualified names: `ServerName:tool_name`

```markdown
Use the BigQuery:bigquery_schema tool to retrieve table schemas.
Use the GitHub:create_issue tool to create issues.
```

Without the server prefix, Claude may fail to locate the tool.
