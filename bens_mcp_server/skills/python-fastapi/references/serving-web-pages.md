# Serving Webpages from FastAPI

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
