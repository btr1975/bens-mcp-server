# Struct

* Bad

```go
type Job struct {
	URI            string
	connection     connection.BasicConnection
	DataConversion dataconversion.DataConverterInterface
}
```


* Good

```go
// Job represents an AAP job
type Job struct {
    // The URI
	URI            string
	
	// The connection
	connection     connection.BasicConnection
	
	// The data converter
	DataConversion dataconversion.DataConverterInterface
}
```
