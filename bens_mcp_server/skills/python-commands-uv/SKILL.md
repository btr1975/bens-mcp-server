---
name: python-commands-uv
description: When writing Python code and packaging uses uv by Astral use this skill
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.11.001
---

# Information

It is always important to keep code human-readable. So ALWAYS use the skill called 
"[python-docstrings](../python-docstrings)". 

Always also use these skills.

* [python-preferred-libraries](../python-preferred-libraries)
* [python-pydantic](../python-pydantic)
* [python-fastapi](../python-fastapi)

## Testing

```text
uv run pytest --cov -vvv
```

## Coverage

* We want coverage at 80% at the very least but always shoot for 100%

```text
uv run pytest --cov --cov-report=html -vvv
```

## Linting Code

```text
uv run pylint <folder_name>/
```

## Format Code

```text
uv run black <folder_name>/
uv run black tests/
```

## Build

```
uv build --wheel --sdist
```

## Type Hint Validation

```text
uv run mypy <folder_name>/
```

## Complexity Checking

```text
uv run complexipy <folder_name>/
```

## Check Security

```text
uv run bandit -c pyproject.toml -r <folder_name>/
```
