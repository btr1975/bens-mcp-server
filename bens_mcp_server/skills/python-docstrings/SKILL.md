---
name: python-docstrings
description: >
  Write, modify, refactor, and review Python code docstrings.
  Use when working with Python files.
  This is for functions, classes, modules, or packages.
  Provides standards for documentation.
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.12.001
---

# Python Development

## Code Rules

- Use only reStructuredText docstrings
- The main ones to use are "param", "returns", and "raises"
- Never put a docstring in an __init__ in a class
- Each .py file should have a docstring that explains the main purpose of the file
- ALWAYS use type-hints
- ALWAYS have one empty line between the "param" set and "returns"
- ALWAYS have one empty line between the "returns" and "raises". Have a "returns" even if it is None, but state why it is None. Like "Nothing it reads a file"

## Reference Routing

| For | Reference |
|---|---|
| Examples | [examples.md](references/examples.md) |
