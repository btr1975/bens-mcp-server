# Examples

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
