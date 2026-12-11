---
name: python-pydantic
description: When writing Python code and using the Pydantic library use this skill
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.11.001
---

# Information

It is important when using Pydantic to fully form the models

## Examples

* Bad

```python
class TemplateMetaData(AllDocuments):

    file_type: TemplateFileTypes
    template_name: str
    template_version: str
    template_md5_hash: Optional[str]
    template_sha256_hash: Optional[str]
    template_sha512_hash: Optional[str]
    schema_name: str
    schema_version:
```

* Good

```python
class TemplateMetaData(AllDocuments):
    """Template Metadata Schema"""

    model_config = ConfigDict(use_enum_values=True)

    file_type: TemplateFileTypes = Field(description="The type of file", default="jinja2")
    template_name: str = Field(description="The template name", pattern=STRING_NO_SPACES, examples=["ntp", "syslog"])
    template_version: str = Field(description="The template version", pattern=STRING_SEMVER, examples=["1.0.0"])
    template_md5_hash: Optional[str] = Field(description="MD5 hash of the template", default=None)
    template_sha256_hash: Optional[str] = Field(description="SHA256 hash of the template", default=None)
    template_sha512_hash: Optional[str] = Field(description="SHA512 hash of the template", default=None)
    schema_name: str = Field(
        description="The variables schema name", pattern=STRING_NO_SPACES, examples=["ntp", "syslog"]
    )
    schema_version: str = Field(description="The variables schema version", pattern=STRING_SEMVER, examples=["1.0.0"])
```
