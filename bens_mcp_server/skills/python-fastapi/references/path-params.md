# Path Params

* Good

```python
SchemaNamePathParam = Annotated[
    str,
    Path(
        pattern=STRING_NO_SPACES,
        description="The name of the schema",
        min_length=2,
        examples=["some-template-name"],
    ),
]
SchemaVersionPathParam = Annotated[
    str,
    Path(pattern=STRING_SEMVER, description="The version of the schema in semVer", min_length=5, examples=["1.0.0"]),
]
TemplateNamePathParam = Annotated[
    str,
    Path(
        pattern=STRING_NO_SPACES,
        description="The name of the template",
        min_length=2,
        examples=["some-template-name"],
    ),
]
```
