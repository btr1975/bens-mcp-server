---
name: python-commands-pip
description: When writing Python code and packaging uses pip use this skill
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.11.001
---

# Information

It is always important to keep code human-readable. So ALWAYS use the skill called 
"[python-docstrings](../python-docstrings)".  You will most likely need to source from the virtual environment in 
the directory.  Typically called ".ven" or "venv".

Always also use these skills.

* [python-preferred-libraries](../python-preferred-libraries)
* [python-pydantic](../python-pydantic)
* [python-fastapi](../python-fastapi)

## Testing

```text
pytest --cov -vvv
```

## Coverage

* We want coverage at 80% at the very least but always shoot for 100%

```text
pytest --cov --cov-report=html -vvv
```

## Linting Code

```text
pylint <folder_name>/
```

## Format Code

```text
black <folder_name>/
black tests/
```

## Build

```
python -m build
```

## Type Hint Validation

```text
mypy <folder_name>/
```

## Complexity Checking

```text
complexipy <folder_name>/
```

## Check Security

```text
bandit -c pyproject.toml -r <folder_name>/
```
