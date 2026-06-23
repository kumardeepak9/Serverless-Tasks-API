resource "aws_lambda_function" "tasks" {
  function_name                  = "${var.project_name}-tasks-${var.environment}"
  description                    = "Task API router — handles all HTTP routes"
  runtime                        = "python3.12"
  handler                        = "handler.lambda_handler"
  role                           = aws_iam_role.lambda.arn
  filename                       = "${path.module}/../src/tasks/tasks.zip"
  source_code_hash               = fileexists("${path.module}/../src/tasks/tasks.zip") ? filebase64sha256("${path.module}/../src/tasks/tasks.zip") : ""
  reserved_concurrent_executions = var.lambda_concurrent_executions

  environment {
    variables = {
      TABLE_NAME  = aws_dynamodb_table.tasks.name
      ENVIRONMENT = var.environment
      LOG_LEVEL   = "INFO"
    }
  }

  depends_on = [
    aws_cloudwatch_log_group.lambda,
    aws_iam_role_policy.lambda,
  ]

  tags = {
    Environment = var.environment
    Project     = var.project_name
    ManagedBy   = "Terraform"
  }
}
