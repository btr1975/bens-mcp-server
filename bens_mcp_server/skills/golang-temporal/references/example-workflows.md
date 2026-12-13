# Example Workflows

```go
package workflows

import (
	"time"

	"github.com/btr1975/temporal-private-go/pkg/activities"
	"github.com/btr1975/temporal-private-go/pkg/baseclientfactory"
	"github.com/btr1975/temporal-private-go/pkg/schemas"
	"github.com/btr1975/temporal-private-go/pkg/validation"
	"go.temporal.io/sdk/temporal"
	"go.temporal.io/sdk/workflow"
)

// HelloWorldWorkflow is the temporal workflow
//
//	:param ctx: The temporal context
//	:param params: The input parameters for the workflow
func HelloWorldWorkflow(
	ctx workflow.Context,
	params schemas.HelloWorldWorkflowInput,
) (schemas.HelloWorldWorkflowOutput, error) {

	if err := validation.ValidateStruct(params); err != nil {
		return schemas.HelloWorldWorkflowOutput{
				Result: "FAILED"},
			temporal.NewApplicationError(err.Error(),
				"ValidationError",
			)
	}
	ao := workflow.ActivityOptions{
		StartToCloseTimeout: 10 * time.Second,
		RetryPolicy: &temporal.RetryPolicy{
			InitialInterval:    10 * time.Second,
			BackoffCoefficient: 2.0,
			MaximumAttempts:    10,
		},
	}
	ctx = workflow.WithActivityOptions(ctx, ao)

	logger := workflow.GetLogger(ctx)
	logger.Info("HelloWorld workflow started", "name", params.Name)

	var result schemas.HelloWorldActivityOutput
	err := workflow.ExecuteActivity(ctx, activities.HelloWorldActivity, params).Get(ctx, &result)
	if err != nil {
		logger.Error("Activity failed.", "Error", err)
		return schemas.HelloWorldWorkflowOutput{Result: "FAILED"}, err
	}

	logger.Info("HelloWorld workflow completed.", "result", result)

	return schemas.HelloWorldWorkflowOutput{Result: result.Result}, nil
}

// HelloWorldWorkflows is all the hello world workflows
var HelloWorldWorkflows = []baseclientfactory.WorkflowRegistration{
	{
		Callable: HelloWorldWorkflow,
		Name:     "hello-world-workflow",
	},
}
```
