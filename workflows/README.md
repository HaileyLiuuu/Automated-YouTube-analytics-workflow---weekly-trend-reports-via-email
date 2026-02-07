# Workflows

This directory contains workflow definitions - markdown SOPs that define what needs to be done and how.

## Workflow Template

Each workflow should include:

1. **Objective**: What this workflow accomplishes
2. **Required Inputs**: What information is needed to start
3. **Tools Used**: Which scripts from `tools/` are executed
4. **Expected Outputs**: What gets delivered and where
5. **Edge Cases**: Known issues, rate limits, error handling
6. **Steps**: The actual procedure to follow

## Example Structure

```markdown
# Workflow Name

## Objective
Brief description of what this workflow does.

## Required Inputs
- Input 1: Description
- Input 2: Description

## Tools Used
- `tools/script_name.py` - What it does

## Expected Outputs
- Output location and format

## Edge Cases
- Known issues and how to handle them

## Steps
1. First step
2. Second step
3. ...
```

## Best Practices

- Keep workflows focused on a single objective
- Update workflows when you learn better approaches
- Document rate limits, timing constraints, and quirks
- Include example inputs/outputs when helpful
