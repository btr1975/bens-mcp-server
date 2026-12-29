# Example Activities

```go
package activities

import (
	"context"

	"github.com/btr1975/go-ansible-aap-api-client/pkg/connection"
	"github.com/btr1975/go-ansible-aap-api-client/pkg/jobs"
	"github.com/btr1975/go-ansible-aap-api-client/pkg/jobtemplates"
	"github.com/btr1975/go-ansible-aap-api-client/pkg/organizations"
	"github.com/btr1975/go-ansible-aap-api-client/pkg/projects"
	"github.com/btr1975/temporal-private-go/pkg/baseclientfactory"
	"github.com/btr1975/temporal-private-go/pkg/integrations"
	"github.com/btr1975/temporal-private-go/pkg/schemas"
	"github.com/btr1975/temporal-private-go/pkg/validation"
	"go.temporal.io/sdk/activity"
	"go.temporal.io/sdk/temporal"
)

// Activities struct for shared activity needs
type Activities struct{}

// GetAapSecrets get the Ansible AAP secrets
//
//	:param ctx: The temporal context
func (a Activities) GetAapSecrets(ctx context.Context) (map[string]any, error) {
	logger := activity.GetLogger(ctx)
	logger.Info("GetAapSecrets getting client")

	client, err := integrations.NewHvacClient()

	if err != nil {
		return nil, err
	}

	secrets, err := client.GetAapSecrets()

	if err != nil {
		return nil, err
	}

	return secrets, nil

}

// GetAapClient get the Ansible AAP client
//
//	:param ctx: The temporal context
func (a Activities) GetAapClient(ctx context.Context) (*connection.Connection, error) {
	logger := activity.GetLogger(ctx)

	secrets, err := a.GetAapSecrets(ctx)

	if err != nil {
		return nil, err
	}

	logger.Info("GetAapClient getting client")
	client, err := connection.NewConnection(
		secrets["base_url"].(string),
		secrets["username"].(string),
		secrets["password"].(string),
		false,
		"",
	)

	if err != nil {
		return nil, err
	}

	return client, nil

}

// LaunchJobTemplateActivity activity to launch a job template in Ansible AAP
//
//	:param ctx: The temporal context
//	:param params: The activity parameters
func (a Activities) LaunchJobTemplateActivity(
	ctx context.Context,
	params schemas.LaunchJobTemplateActivityInput,
) (schemas.LaunchJobTemplateActivityOutput, error) {
	logger := activity.GetLogger(ctx)
	logger.Info("LaunchJobTemplateActivity started")

	var response = schemas.LaunchJobTemplateActivityOutput{
		JobTemplateName: params.JobTemplateName,
		InventoryName:   params.InventoryName,
	}

	if err := validation.ValidateStruct(params); err != nil {
		return schemas.LaunchJobTemplateActivityOutput{},
			temporal.NewApplicationErrorWithOptions(
				err.Error(),
				"ValidationError",
				temporal.ApplicationErrorOptions{NonRetryable: true},
			)
	}
	client, err := a.GetAapClient(ctx)

	if err != nil {
		return schemas.LaunchJobTemplateActivityOutput{}, err
	}

	jobManagementClient, err := jobtemplates.NewJobManagement(client, params.JobTemplateName, params.InventoryName)

	if err != nil {
		return schemas.LaunchJobTemplateActivityOutput{}, err
	}

	org, err := jobManagementClient.PollCompletion(false, jobtemplates.JobTemplateSimpleRequestSchema{})

	if err != nil {
		return schemas.LaunchJobTemplateActivityOutput{}, err
	}

	response.Status = org.Status
	response.JobID = org.JobID
	return response, nil
}

// AnsibleAapActivities is all the activities required to run the ansible AAP workflows
var AnsibleAapActivities = []baseclientfactory.ActivityRegistration{
	{
		Callable: Activities{}.LaunchJobTemplateActivity,
		Name:     "ansible-aap-launch-job-template-activity-go",
	},
}
```
