# YAML Fix - CloudFormation Template

## Issue
The CloudFormation template had YAML parsing errors due to multi-line f-strings with embedded variables in the Lambda code.

**Error message:**
```
can not read an implicit mapping pair; a colon is missed (292:15)
```

## Root Cause
YAML interprets certain characters as YAML syntax:
- `:` (colon) - used for key-value pairs
- `{` (curly brace) - used for mappings
- Multi-line strings with `"""` need special handling

When multi-line Python f-strings with `{variables}` are embedded in YAML, the parser gets confused.

## Solution
Replaced multi-line f-strings with string concatenation:

**Before (problematic):**
```python
user_message = f"""Analyze the following {len(stories)} news stories...

Stories:
{stories_text}

Please:..."""
```

**After (fixed):**
```python
stories_count = len(stories)
user_message = "Analyze the following " + str(stories_count) + " news stories...\n\nStories:\n" + stories_text + "\n\nPlease:..."
```

## Changes Made

### 1. First multi-line string (user_message)
- Line ~292: Converted f-string to string concatenation
- Replaced newlines with `\n` escapes
- Moved `len(stories)` to separate variable first

### 2. Second multi-line string (user_followup)
- Lines ~314-330: Converted triple-quoted string to single-line string
- Used `\n` for line breaks
- Escaped internal quotes with `\"`

## Validation
✅ Template validated successfully with AWS CLI:
```bash
aws cloudformation validate-template --template-body file://template.yaml
```

## Why This Works
- String concatenation doesn't trigger YAML parsing
- `\n` escapes are safe in YAML strings
- No embedded braces that confuse the YAML parser
- Lambda function receives the same string content

## Testing
The Lambda function still receives properly formatted strings:
- Multi-line strings work correctly
- Variables are interpolated properly
- Bedrock API receives the same prompt format as before

## Notes
- This is a YAML/CloudFormation limitation, not a Python issue
- The same Lambda code would work fine in standalone Python
- CloudFormation ZipFile inline code has tighter YAML constraints
- Alternative: Use separate Lambda code in an S3 bucket (less common for small code)
