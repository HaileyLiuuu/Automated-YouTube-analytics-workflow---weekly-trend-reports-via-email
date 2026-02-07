# Tools

This directory contains Python scripts for deterministic execution.

## Purpose

Tools handle the actual work:
- API calls
- Data transformations
- File operations
- Database queries
- Web scraping
- Cloud service interactions

## Guidelines

1. **One tool, one job**: Each script should do one thing well
2. **Use environment variables**: Load API keys from `.env` using `python-dotenv`
3. **Handle errors gracefully**: Return clear error messages
4. **Make tools testable**: Accept inputs as arguments, not hardcoded values
5. **Document usage**: Include docstrings and usage examples

## Example Tool Structure

```python
#!/usr/bin/env python3
"""
Brief description of what this tool does.
"""

import os
from dotenv import load_dotenv

load_dotenv()

def main(arg1, arg2):
    """
    Main function description.

    Args:
        arg1: Description
        arg2: Description

    Returns:
        Description of return value
    """
    # Implementation
    pass

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python script_name.py <arg1> <arg2>")
        sys.exit(1)

    result = main(sys.argv[1], sys.argv[2])
    print(result)
```

## Best Practices

- Keep tools simple and focused
- Validate inputs early
- Log important steps for debugging
- Make output formats consistent
- Test with edge cases before deploying
