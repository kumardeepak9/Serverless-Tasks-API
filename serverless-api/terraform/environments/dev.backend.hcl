bucket         = "serverless-tasks-tf-state-dev"
key            = "dev/serverless-tasks/terraform.tfstate"
region         = "us-east-1"
dynamodb_table = "serverless-tasks-tf-lock"
encrypt        = true
