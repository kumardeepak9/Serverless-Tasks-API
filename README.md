# Serverless Tasks API Project Workspace

This workspace contains the source code, Terraform configurations, Ansible playbooks, and CI/CD pipelines for the Serverless Tasks API.

## Project Directory

All code and documentation are located inside the [serverless-api](file:///Users/deepak/Desktop/Pro/serverless-api) directory:

* [Terraform Infrastructure (IaC)](file:///Users/deepak/Desktop/Pro/serverless-api/terraform): Provisions the AWS Lambda, API Gateway, DynamoDB, and CloudWatch log groups.
* [Ansible Playbooks](file:///Users/deepak/Desktop/Pro/serverless-api/ansible): Configures the deployment package, manages state bootstrapping, runs deploy automation, and executes smoke tests.
* [Lambda Handlers](file:///Users/deepak/Desktop/Pro/serverless-api/src/tasks): Core Python implementation for the REST API.
* [CI/CD Workflows](file:///Users/deepak/Desktop/Pro/.github/workflows/terraform.yml): Automated GitHub Actions pipeline for checks, plan validation, and environment-protected deployment.

For detailed setup, testing, and deployment instructions, see the project [README.md](file:///Users/deepak/Desktop/Pro/serverless-api/README.md).
