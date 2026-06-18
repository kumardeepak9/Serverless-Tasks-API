# CI/CD setup

This project includes a GitHub Actions workflow that builds the Lambda package
and performs a non-interactive Terraform deploy on push to `main`.

Files:
- [.github/workflows/ci-cd.yml](.github/workflows/ci-cd.yml)

Required repository secrets (set in GitHub Settings → Secrets):
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_REGION` (e.g. `us-east-1`)

Notes:
- The workflow runs `ansible-playbook` to build the `dist` package, then uses
  `terraform` to init/plan/apply. It assumes the AWS secrets have permissions
  to create the resources defined by the Terraform configuration (S3, DynamoDB,
  IAM, Lambda, API Gateway, CloudWatch).
- The deploy is non-interactive: `terraform apply -auto-approve` is used. Use
  caution when enabling this workflow on a production branch.
