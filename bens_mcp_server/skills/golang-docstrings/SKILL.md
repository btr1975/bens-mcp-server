---
name: golang-docstrings
description: When writing GO (golang) code use this skill for how to create GO docstrings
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

## Function

* Always document functions like the following using "param" to state what the param is

* Bad

```go
func (job *Job) GetJob(id int32) (schemaResponse JobResponseSingleSchema, err error) {
	schemaResponse = JobResponseSingleSchema{}

	uri := fmt.Sprintf("%s%d/", job.URI, id)
	response, err := job.connection.Get(uri, nil)

	if err != nil {
		return schemaResponse, err
	}

	err = job.DataConversion.ResponseBodyToStruct(&schemaResponse, *response)

	if err != nil {
		return schemaResponse, err
	}

	return schemaResponse, nil
}
```


* Good

```go
// GetJob gets a job by ID
//
//	:param id: The ID of the job to get
func (job *Job) GetJob(id int32) (schemaResponse JobResponseSingleSchema, err error) {
	schemaResponse = JobResponseSingleSchema{}

	uri := fmt.Sprintf("%s%d/", job.URI, id)
	response, err := job.connection.Get(uri, nil)

	if err != nil {
		return schemaResponse, err
	}

	err = job.DataConversion.ResponseBodyToStruct(&schemaResponse, *response)

	if err != nil {
		return schemaResponse, err
	}

	return schemaResponse, nil
}
```

## Structs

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
