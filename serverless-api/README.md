# Serverless Tasks API

Small Serverless Tasks REST API implemented with AWS Lambda, DynamoDB and
API Gateway. Terraform manages infrastructure; Ansible playbooks build,
deploy and test the service.

Quick start

Prerequisites: `terraform`, `ansible`, `python3`, `aws` CLI configured.

Build:

```bash
cd serverless-api
make build
```

Deploy (dev):

```bash
make deploy ENV=dev
```

Run smoke tests:

```bash
make test ENV=dev
```

Destroy:

```bash
make destroy ENV=dev
```

CI/CD

A GitHub Actions workflow is provided at `.github/workflows/ci-cd.yml`.
Set repository secrets: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`.

Useful files

- `ansible/playbooks/` — build, deploy, test and bootstrap playbooks
- `terraform/` — Terraform configurations and environments
- `src/tasks` — Lambda handler and requirements

Notes

- The deploy process requires IAM permissions to create roles and log groups
  (see `terraform/iam.tf`). For quick testing, attach elevated rights to the
  deploy principal, then tighten policies later.
# Serverless REST API

A production-grade serverless REST API for managing tasks, built with Terraform, Ansible, and GitHub Actions.

## Architecture

```text
                     +---------------------------------------+
                     |                Client                 |
                     +-------------------+-------------------+
                                         |
                                         | HTTP Requests
                                         v
                     +-------------------+-------------------+
                     |       API Gateway (HTTP API)          |
                     +-------------------+-------------------+
                                         |
                                         | Triggers
                                         v
                     +-------------------+-------------------+
                     |         AWS Lambda Function           |
                     |         (Python 3.12 Handler)         |
                     +---+-------------------------------+---+
                         |                               |
                         | Reads/Writes                  | Logs
                         v                               v
             +-----------+-----------+       +-----------+-----------+
             |    Amazon DynamoDB    |       |  Amazon CloudWatch    |
             |     (Tasks Table)     |       |     (Log Group)       |
             +-----------------------+       +-----------------------+
```

Ansible orchestrates the deployment pipeline: packaging dependencies, bootstrapping remote backend state, applying Terraform plans, and running post-deploy smoke tests.

---

## Prerequisites

Ensure you have the following installed and configured locally:
* **AWS CLI v2** configured with your IAM credentials (`aws configure`)
* **Terraform** `>= 1.6`
* **Python** `3.12`
* **Ansible** `>= 2.15`
* **Make**

---

## Setup & Deployment Steps

Follow these steps to deploy the infrastructure and set up the CI/CD pipeline:

### 1. Run Bootstrap Manually
Run the Ansible playbook to provision the S3 bucket and DynamoDB lock table for the Terraform remote state:
```bash
make bootstrap ENV=dev
```

### 2. Update Backend Configuration & Bucket Names
Verify or update the backend configuration files located at:
* Development: `serverless-api/terraform/environments/dev.backend.hcl`
* Production: `serverless-api/terraform/environments/prod.backend.hcl`

*Note: In `serverless-api/terraform/main.tf`, the backend block is configured dynamically as `backend "s3" {}`. The actual bucket and configuration are passed during initialization using `-backend-config` (e.g. `-backend-config=environments/dev.backend.hcl`). Ensure your bucket names in the `.backend.hcl` files match the S3 buckets created during step 1.*

### 3. Add GitHub Secrets
To authorize the GitHub Actions workflow, add the following secrets to your GitHub repository under **Settings > Secrets and variables > Actions**:
* `AWS_ACCESS_KEY_ID`: Your AWS Access Key ID.
* `AWS_SECRET_ACCESS_KEY`: Your AWS Secret Access Key.
* `AWS_REGION`: Your deployment region (e.g. `us-east-1`).

### 4. Push to Trigger Pipeline
Commit and push your changes to the repository:
```bash
git add .
git commit -m "feat: configure CI/CD pipeline"
git push origin main
```
This triggers the CI/CD pipeline. Pull Requests will trigger validation and plans, while merges/pushes to `main` will trigger deployment (subject to manual approval for production).

---

## Testing the API

Once deployed, the `terraform-apply` job will output the invoking API Gateway URL. You can also retrieve it manually:
```bash
cd terraform && terraform output -raw api_url
```

Use the following `curl` commands to test the 5 CRUD endpoints:

### 1. Create a Task (POST)
```bash
curl -X POST https://<API_URL>/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Implement GitHub Actions", "description": "Configure CI/CD workflow for Terraform"}'
```

### 2. List All Tasks (GET)
```bash
curl -X GET https://<API_URL>/tasks
```

### 3. Get Task by ID (GET)
```bash
curl -X GET https://<API_URL>/tasks/<TASK_ID>
```

### 4. Update a Task (PUT)
```bash
curl -X PUT https://<API_URL>/tasks/<TASK_ID> \
  -H "Content-Type: application/json" \
  -d '{"title": "Implement GitHub Actions", "description": "Configure CI/CD workflow for Terraform", "completed": true}'
```

### 5. Delete a Task (DELETE)
```bash
curl -X DELETE https://<API_URL>/tasks/<TASK_ID>
```

---

## How to Destroy

To tear down all resources managed by Terraform for a specific environment:
```bash
cd terraform
terraform init -backend-config=environments/dev.backend.hcl
terraform destroy -var-file=environments/dev.tfvars -auto-approve
```
*Alternatively, you can run the make shortcut:*
```bash
make destroy ENV=dev
```

---

## Cost Estimate

This serverless architecture is optimized to fit entirely within the **AWS Free Tier** for low volumes, resulting in **$0.00** monthly cost. 

### Monthly Cost Breakdown (Estimated at 100,000 requests/month)

| Service | Metric / Usage | Unit Price | Estimated Monthly Cost |
|---------|----------------|------------|------------------------|
| **Amazon API Gateway (HTTP)** | 100,000 Requests | $1.00 / million | $0.10 (Free Tier: 1M requests free) |
| **AWS Lambda** | 100,000 Runs (128MB, 200ms) | $0.20 / million | $0.02 (Free Tier: 1M runs free) |
| **Amazon DynamoDB** | 100,000 R/W operations | $1.25 / million (writes) | $0.08 (Free Tier: 25GB & 25 RCU/WCU free) |
| **Amazon CloudWatch Logs** | ~500 MB Log Ingestion | $0.50 / GB | $0.25 (Free Tier: 5GB ingestion free) |
| **Amazon S3** | State files storage (<10MB) | $0.023 / GB | $0.00 (Free Tier: 5GB free) |
| **Total** | | | **<$0.50 (or $0.00 under Free Tier)** |

## License

MIT
