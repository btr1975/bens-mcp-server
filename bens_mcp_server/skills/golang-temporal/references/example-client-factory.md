# Example Client Factory

```go
/*
Package baseclientfactory holds the client factory for Temporal
*/
package baseclientfactory

import (
	"context"
	"fmt"
	"sync"

	"github.com/btr1975/temporal-private-go/pkg/enumerations"
	"github.com/btr1975/temporal-private-go/pkg/validation"
	"go.temporal.io/api/workflowservice/v1"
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
	host string

	// The TCP port
	port int

	// The host and port
	hostPort string

	// The Temporal namespace
	Namespace string

	// Mutex to lock client
	syncMutex sync.Mutex

	// Shared client
	client client.Client
}

// NewBaseClientFactory create a new client factory
//
//	:param host: The host IP address
//	:param port: The TCP port
//	:param namespace: The temporal namespace
func NewBaseClientFactory(host string, port int, namespace string) *BaseClientFactory {
	return &BaseClientFactory{
		host:      host,
		port:      port,
		hostPort:  fmt.Sprintf("%s:%d", host, port),
		Namespace: namespace,
	}
}

// GetClient to get a client
func (bcf *BaseClientFactory) GetClient() (thisClient client.Client, err error) {
	bcf.syncMutex.Lock()
	defer bcf.syncMutex.Unlock()

	if bcf.client != nil {
		return bcf.client, nil
	}

	thisClient, err = client.Dial(client.Options{HostPort: bcf.hostPort, Namespace: bcf.Namespace})

	if err != nil {
		return nil, err
	}

	bcf.client = thisClient

	return bcf.client, nil
}

// Close closes the client
func (bcf *BaseClientFactory) Close() {
	bcf.syncMutex.Lock()
	defer bcf.syncMutex.Unlock()

	if bcf.client != nil {
		bcf.client.Close()
		bcf.client = nil
	}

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

// GetWorkflowHandle get the workflow handle
//
//	:param ctx: The context
//	:param workflowID: The workflow ID
//	:param runID: The run ID can be ""
func (bcf *BaseClientFactory) GetWorkflowHandle(
	ctx context.Context,
	workflowID string,
	runID string,
) (thisWorkflowHandle client.WorkflowRun, err error) {
	thisClient, err := bcf.GetClient()

	if err != nil {
		return nil, err
	}

	thisWorkflowHandle = thisClient.GetWorkflow(ctx, workflowID, runID)

	return thisWorkflowHandle, nil

}

// GetQuery query a workflow
//
//	:param ctx: The context
//	:param workflowID: The workflow ID
//	:param runID: The run ID can be ""
//	:param query: The query name
//	:param responseStruct: Pointer to the response struct
//	:param args: The query arguments
func (bcf *BaseClientFactory) GetQuery(
	ctx context.Context,
	workflowID string,
	runID string,
	query string,
	responseStruct any,
	args ...any,
) (err error) {
	if !validation.IsPointer(responseStruct) {
		return fmt.Errorf("responseStruct must be a pointer")
	}

	thisClient, err := bcf.GetClient()

	if err != nil {
		return err
	}

	response, err := thisClient.QueryWorkflow(ctx, workflowID, runID, query, args...)

	if err != nil {
		return err
	}

	err = response.Get(responseStruct)

	return nil
}

// GetResult get a workflow result
//
//	:param ctx: The context
//	:param workflowID: The workflow ID
//	:param runID: The run ID can be ""
//	:param responseStruct: Pointer to the response struct
func (bcf *BaseClientFactory) GetResult(
	ctx context.Context,
	workflowID string,
	runID string,
	responseStruct any,
) (err error) {
	if !validation.IsPointer(responseStruct) {
		return fmt.Errorf("responseStruct must be a pointer")
	}

	thisWorkflowHandle, err := bcf.GetWorkflowHandle(ctx, workflowID, runID)

	if err != nil {
		return err
	}

	err = thisWorkflowHandle.Get(ctx, responseStruct)

	return nil
}

// SendSignal send a signal to a workflow
//
//	:param ctx: The context
//	:param workflowID: The workflow ID
//	:param runID: The run ID can be ""
//	:param signal: The signal name
//	:param arg: The data to send
func (bcf *BaseClientFactory) SendSignal(
	ctx context.Context,
	workflowID string,
	runID string,
	signal string,
	arg any,
) (err error) {
	thisClient, err := bcf.GetClient()

	if err != nil {
		return err
	}

	err = thisClient.SignalWorkflow(ctx, workflowID, runID, signal, arg)

	if err != nil {
		return err
	}
	return nil
}

// SendUpdate send an update to the workflow
//
//	:param ctx: The context
//	:param workflowID: The workflow ID
//	:param runID: The run ID can be ""
//	:param update: The update name
//	:param responseStruct: Pointer to the response struct
//	:param args: The query arguments
func (bcf *BaseClientFactory) SendUpdate(
	ctx context.Context,
	workflowID string,
	runID string,
	update string,
	responseStruct any,
	args ...any,
) (err error) {
	if !validation.IsPointer(responseStruct) {
		return fmt.Errorf("responseStruct must be a pointer")
	}

	thisClient, err := bcf.GetClient()

	if err != nil {
		return err
	}

	thisWorkflowHandle, err := thisClient.UpdateWorkflow(
		ctx,
		client.UpdateWorkflowOptions{
			WorkflowID: workflowID,
			RunID:      runID,
			UpdateName: update,
			Args:       args,
		},
	)

	if err != nil {
		return err
	}

	err = thisWorkflowHandle.Get(ctx, responseStruct)

	return nil

}

// GetWorkflowData get workflow data
func (bcf *BaseClientFactory) GetWorkflowData(
	ctx context.Context,
	status string,
	limit int32,
) (response *workflowservice.ListWorkflowExecutionsResponse, err error) {
	err = enumerations.WorkflowStatusEnum(status).IsValid()

	if err != nil {
		return nil, err

	}

	thisClient, err := bcf.GetClient()

	if err != nil {
		return nil, err
	}

	var listWorkflowExecutionsRequest = workflowservice.ListWorkflowExecutionsRequest{
		PageSize: limit,
		Query:    fmt.Sprintf("ExecutionStatus='%s'", status),
	}

	response, err = thisClient.ListWorkflow(ctx, &listWorkflowExecutionsRequest)

	if err != nil {
		return nil, err
	}

	return response, nil
}
```
