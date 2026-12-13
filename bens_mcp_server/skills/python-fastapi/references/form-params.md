# Form Params

* Good

```python
SchemaNameFormParam = Annotated[
    str,
    Form(pattern=STRING_NO_SPACES, description="The name of the schema", min_length=2, examples=["some-schema-name"]),
]
SchemaVersionFormParam = Annotated[
    str,
    Form(pattern=STRING_SEMVER, description="The version of the schema in semVer", min_length=5, examples=["1.0.0"]),
]
```
