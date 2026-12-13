# Coverage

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
