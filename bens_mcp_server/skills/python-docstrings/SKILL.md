---
name: python-docstrings
description: When writing Python code use this skill for how to create Python docstrings
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.10.002
---

# Information

Use only reStructuredText docstrings.  The main ones to use are "param", "returns", and "raises". Never put a 
docstring in a "__init__" in a class.  Each .py file should have a docstring that explains the main purpose of the
file.

* ALWAYS use type-hints.
* ALWAYS have one empty line between the "param" set and "returns"
* ALWAYS have one empty line between the "returns" and "raises". Have a "returns" even if it is None, but state 
  why it is None. Like "Nothing it reads a file"

## Examples

* Bad

```python
def validate_json_against_schema(values_data, json_schema):
    try:
        validate(instance=values_data, schema=json_schema, format_checker=Draft202012Validator.FORMAT_CHECKER)

    except ValidationError as err:
        readable_error = (
            f"Error in validating compose file!\nArgument Error: {err.args}\n"
            f"In Schema Path: {'.'.join(err.absolute_path)}"
        )
        raise ValueError(readable_error) from err
```

* Good

```python
def validate_json_against_schema(values_data: dict, json_schema: dict) -> None:
    """Validate a data set against a JSON schema

    :param values_data: The data to validate
    :param json_schema: The schema to validate against

    :returns: Nothing

    :raises: ValueError: If the validation fails
    """
    try:
        validate(instance=values_data, schema=json_schema, format_checker=Draft202012Validator.FORMAT_CHECKER)

    except ValidationError as err:
        readable_error = (
            f"Error in validating compose file!\nArgument Error: {err.args}\n"
            f"In Schema Path: {'.'.join(err.absolute_path)}"
        )
        raise ValueError(readable_error) from err
```
