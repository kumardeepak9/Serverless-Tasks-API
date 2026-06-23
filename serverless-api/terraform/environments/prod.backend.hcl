bucket         = "serverless-tasks-tf-state-prod"
key            = "prod/serverless-tasks/terraform.tfstate"
region         = "us-east-1"
dynamodb_table = "serverless-tasks-tf-lock"
encrypt        = true
