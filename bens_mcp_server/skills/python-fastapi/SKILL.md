---
name: python-fastapi
description: When writing Python code and using the FastAPI library use this skill
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.11.001
---

# Information

It is important when using FastAPI to fully form the endpoints, query params, path params, anf form params.

Always also use these skills.

* [python-pydantic](../python-pydantic)
* [python-docstrings](../python-docstrings)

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

## Path Params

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

## Query Params

* Good

```python
SchemaNameRegexQueryParam = Annotated[str, Query(description="The regex for schema name search")]
SchemaVersionRegexQueryParam = Annotated[str, Query(description="The regex for schema version search")]
SkipQueryParam = Annotated[int, Query(description="Skip records", ge=0)]
LimitQueryParam = Annotated[int, Query(description="Limit Records", ge=0)]
TemplateNameRegexQueryParam = Annotated[str, Query(description="The regex for template name search")]
```

## Form Params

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

## Example Serving Webpages from FastAPI

* Templates should be Jinja2, in the static directory is where Javascript, images, and css go in the following 
  structure. When serving pages you MUST include "jinja2" in the dependencies.

```text
static/
|-> javascript/
|-> assets/
|    |-> images/
|
|-> css/
```

* Don't forget to update the pyproject.toml to include the non Python files in the packaging.  
  If required by the packager.

```toml
# Add or remove file extensions to include the data
[tool.setuptools.package-data]
"*" = ["*.txt", "*.rst"]
```

```python
static_path = Path(__file__).parent.joinpath("static").resolve().as_posix()

# Used to config swagger UI
# Reference : https://swagger.io/docs/open-source-tools/swagger-ui/usage/configuration/
swagger_ui_parameters = {
    'docExpansion': 'none',
    'filter': 'true'
}

web_app = FastAPI(
    title="app-name",
    version=version("app-name"),
    description="A configuration rendering system",
    swagger_ui_parameters=swagger_ui_parameters,
    lifespan=lifespan,
)
web_app.include_router(v1_templates.router)
```

```python
from pathlib import Path
from starlette.templating import _TemplateResponse
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()

templates_path = Path(__file__).parent.parent.parent.joinpath("templates").as_posix()
templates = Jinja2Templates(directory=templates_path)


@router.get(
    "/",
    response_class=HTMLResponse,
    response_model=None,
    description="Vibe GUI",
    name="vibe-gui",
    include_in_schema=False,
)
async def get_vibe_gui(request: Request) -> _TemplateResponse:
    """Vibe GUI Page

    :returns: The webpage
    """
    # Starlette version 0.52.1-
    # return templates.TemplateResponse("index.html", {"request": request})
    #
    # Starlette version 1.0.0+
    return templates.TemplateResponse(request=request, name="index.html", context={})
```
