# Example Client Factory

```go
/*
Package baseclientfactory holds the client factory for Temporal
*/
package baseclientfactory

import (
	"fmt"

	"go.temporal.io/sdk/activity"
	"go.temporal.io/sdk/client"
	"go.temporal.io/sdk/contrib/sysinfo"
	"go.temporal.io/sdk/worker"
	"go.temporal.io/sdk/workflow"
)

// WorkflowRegistration is a single workflow registration
type WorkflowRegistration struct {
	// The workflow function
	Callable any

	// The workflow name
	Name string
}

// ActivityRegistration is a single activity registration
type ActivityRegistration struct {
	// The activity function
	Callable any

	// The activity function
	Name string
}

// BaseClientFactory is a struct to hold basic connectivity details
type BaseClientFactory struct {
	// The host IP address
	Host string

	// The TCP port
	Port int

	// The Temporal namespace
	Namespace string
}

// NewBaseClientFactory create a new client factory
//
//	:param host: The host IP address
//	:param port: The TCP port
//	:param namespace: The temporal namespace
func NewBaseClientFactory(host string, port int, namespace string) *BaseClientFactory {
	return &BaseClientFactory{
		Host:      host,
		Port:      port,
		Namespace: namespace,
	}
}

// GetClient to get a client
func (bcf *BaseClientFactory) GetClient() (thisClient client.Client, err error) {
	hostPort := fmt.Sprintf("%s:%d", bcf.Host, bcf.Port)
	thisClient, err = client.Dial(client.Options{HostPort: hostPort, Namespace: bcf.Namespace})

	if err != nil {
		return nil, err
	}

	return thisClient, nil
}

// GetWorker to get a worker
//
//	:param taskQueue: The task queue name
//	:param workflows: The workflows this worker will work
//	:param activities: The activities this worker will use
func (bcf *BaseClientFactory) GetWorker(
	taskQueue string,
	workflows []WorkflowRegistration,
	activities []ActivityRegistration,
) (thisClient client.Client, thisWorker worker.Worker, err error) {
	thisClient, err = bcf.GetClient()

	if err != nil {
		return thisClient, nil, err
	}

	thisWorker = worker.New(
		thisClient,
		taskQueue,
		worker.Options{
			SysInfoProvider: sysinfo.SysInfoProvider(),
		},
	)

	for _, thisWorkflow := range workflows {
		thisWorker.RegisterWorkflowWithOptions(
			thisWorkflow.Callable,
			workflow.RegisterOptions{
				Name: thisWorkflow.Name,
			},
		)
	}

	for _, thisActivity := range activities {
		thisWorker.RegisterActivityWithOptions(
			thisActivity.Callable,
			activity.RegisterOptions{
				Name: thisActivity.Name,
			},
		)
	}
	return thisClient, thisWorker, nil
}
```
