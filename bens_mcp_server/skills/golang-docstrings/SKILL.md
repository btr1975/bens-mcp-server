---
name: golang-docstrings
description: When writing GO code use this skill for how to create GO docstrings
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.11.001
---

## Package

* Always have a go file in the package with the name of the pacakge for the "Package" docstring

```text
app-library-name/
|-> pkg/
|    |-> helpers/
|          |- helpers.go
```

* Bad

```go
package helpers
```

* Good

```go
/*
Package helpers holds important helpers for the application
*/
package helpers
```

