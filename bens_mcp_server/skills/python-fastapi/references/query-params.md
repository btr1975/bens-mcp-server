# Query Params

* Good

```python
SchemaNameRegexQueryParam = Annotated[str, Query(description="The regex for schema name search")]
SchemaVersionRegexQueryParam = Annotated[str, Query(description="The regex for schema version search")]
SkipQueryParam = Annotated[int, Query(description="Skip records", ge=0)]
LimitQueryParam = Annotated[int, Query(description="Limit Records", ge=0)]
TemplateNameRegexQueryParam = Annotated[str, Query(description="The regex for template name search")]
```
