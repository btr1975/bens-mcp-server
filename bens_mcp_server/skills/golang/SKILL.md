---
name: golang
description: >
  Write, modify, refactor, and review GO (golang) code.
  Use when working with GO (golang) files.
  This is for functions, structs, modules, or packages.
  Provides standards for documentation, naming, and error handling.
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.13.001
---

# GO (golang) Development

## Code Rules

- Keep code human-readable

## Always Use These Skills

| SKILL | USE |
|---|---|
| golang-docstrings | When writing GO (golang) docstrings |
| golang-preferred-libraries | To decide what libraries to use |



## Keep Things Tidy

* Removes and adds dependencies

```text
go mod tidy
```

## Check Security

* Catch suspicious code

```text
go vet ./...
```
