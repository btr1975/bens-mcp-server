# Function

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
