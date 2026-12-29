# Testing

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
