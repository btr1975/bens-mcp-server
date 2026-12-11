---
name: python-fastapi
description: When writing Python code and using the FastAPI library use this skill
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.11.001
---

# Information

It is important when using FastAPI to fully form the endpoints, query params, and path params.

Always also use these skills.

* [python-pydantic](../python-pydantic)

## Endpoints

* Bad

```python
@router.get(
    "/template/{template_name}/{template_version}",
)
async def get_template(
    template_name: str,
    template_version: str,
    request: Request,
) -> dict:
    function_name = inspect.currentframe().f_code.co_name
    LOGGER.info(
        f"function: {function_name}  name: {template_name} version: {template_version} "
        f"host: {request.client.host} port: {request.client.port}"
    )

    try:
        template = request.app.state.db_client.get_template(filename=template_name, template_version=template_version)
        metadata = request.app.state.db_client.get_template_metadata(
            filename=template_name, template_version=template_version
        )

        template_response = GetTemplateResponse(template=template, metadata=metadata)

    except Exception as error:
        error_message = f"function: {function_name}  error: {error}"
        LOGGER.fatal(f"{error_message}")
        raise HTTPException(status_code=400, detail=error_message) from error

    return template_response
```

* Good

```python
@router.get(
    "/template/{template_name}/{template_version}",
    description="Get template and metadata by name and version",
    name="Get A Template",
    tags=["Read"],
)
async def get_template(
    template_name: TemplateNamePathParam,
    template_version: TemplateVersionPathParam,
    request: Request,
) -> GetTemplateResponse:
    """Get a template by name

    :param template_name: The template name
    :param template_version: The template version
    :param request: The request object

    :returns: The template and metadata

    :raises HTTPException: If there is an error
    """
    function_name = inspect.currentframe().f_code.co_name
    LOGGER.info(
        f"function: {function_name}  name: {template_name} version: {template_version} "
        f"host: {request.client.host} port: {request.client.port}"
    )

    try:
        template = request.app.state.db_client.get_template(filename=template_name, template_version=template_version)
        metadata = request.app.state.db_client.get_template_metadata(
            filename=template_name, template_version=template_version
        )

        template_response = GetTemplateResponse(template=template, metadata=metadata)

    except Exception as error:
        error_message = f"function: {function_name}  error: {error}"
        LOGGER.fatal(f"{error_message}")
        raise HTTPException(status_code=400, detail=error_message) from error

    return template_response
```
