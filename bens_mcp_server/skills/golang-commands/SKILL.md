---
name: golang-commands
description: When writing GO (golang) code use this skill it states my preferred libraries
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.11.001
---

# Information

It is always important to keep code human-readable. So always use the skill called 
"[golang-docstrings](../golang-docstrings)"

Always also use these skills.

* [golang-preferred-libraries](../golang-preferred-libraries)

## Testing

* Test the entire application

```text
go test ./... -v
```

* Test a single package

```text
go test ./package/path
```

* Test specific tests

```text
go test ./... -run TestFoo             # any test whose name matches TestFoo
go test ./... -run '^TestFoo$'         # exact match only
go test ./... -run 'TestFoo/subcase'   # a subtest (t.Run) within TestFoo
```

## Coverage

* We want coverage at 80% at the very least but always shoot for 100%

* Test and cover entire application

```text
go test ./... -race -count=1 -covermode=atomic -coverpkg=./...
```

* Alternative to above if CGO_ENABLED=1 is not set

```text
go test ./... -count=1 -coverpkg=./...
```

* Test and cover entire application with human-readable results

```text
go test ./... -race -count=1 -covermode=atomic -coverpkg=./... -coverprofile=coverage.out
go tool cover -func=coverage.out
got tool cover -html=coverage.out -o coverage.html
```

* Alternative to above if CGO_ENABLED=1 is not set

```text
go test ./... -count=1 -coverpkg=./... -coverprofile=coverage.out
go tool cover -func=coverage.out
got tool cover -html=coverage.out -o coverage.html
```

## Format Code

* Format code in entire application

```text
gofmt -l -w .
```

## Format Code and Simplify

* Format code and simplify entire application

```text
gofmt -s -l -w .
```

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
