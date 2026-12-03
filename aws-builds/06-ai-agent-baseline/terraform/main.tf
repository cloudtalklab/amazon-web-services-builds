# Learning baseline: one orchestrator Lambda, a schedule, a memory table,
# a secrets placeholder, an approval topic, logs, and a budget alarm.

data "aws_caller_identity" "current" {}
data "aws_partition" "current" {}

locals {
  account_id = data.aws_caller_identity.current.account_id
  partition  = data.aws_partition.current.partition
}

# ---------- Memory: short-term history + pending approvals ----------
resource "aws_dynamodb_table" "memory" {
  name         = "${var.name}-memory"
  billing_mode = "PAY_PER_REQUEST" # pay only for what you use
  hash_key     = "pk"
  range_key    = "sk"

  attribute {
    name = "pk"
    type = "S"
  }

  attribute {
    name = "sk"
    type = "S"
  }

  ttl {
    attribute_name = "ttl"
    enabled        = true
  }

  point_in_time_recovery {
    enabled = true
  }

  server_side_encryption {
    enabled = true
  }
}

# ---------- Secrets: a placeholder only. Add the value outside Terraform. ----------
resource "aws_secretsmanager_secret" "tool_keys" {
  name                    = "${var.name}/tool-api-keys"
  description             = "API keys for agent tools. Set the value with the CLI or console, never in code."
  recovery_window_in_days = 7
}

# ---------- Approvals: a human gets notified before anything is sent ----------
resource "aws_sns_topic" "approvals" {
  name              = "${var.name}-approvals"
  kms_master_key_id = "alias/aws/sns"
}

resource "aws_sns_topic_subscription" "approver" {
  count     = var.approver_email == "" ? 0 : 1
  topic_arn = aws_sns_topic.approvals.arn
  protocol  = "email"
  endpoint  = var.approver_email
}

# ---------- Orchestrator: the agent loop ----------
data "archive_file" "agent" {
  type        = "zip"
  source_dir  = "${path.module}/../agent"
  output_path = "${path.module}/build-artifacts/agent.zip"
  excludes    = ["__pycache__", "requirements.txt"]
}

resource "aws_cloudwatch_log_group" "orchestrator" {
  name              = "/aws/lambda/${var.name}-orchestrator"
  retention_in_days = var.log_retention_days
}

resource "aws_lambda_function" "orchestrator" {
  function_name    = "${var.name}-orchestrator"
  role             = aws_iam_role.orchestrator.arn
  runtime          = "python3.12"
  handler          = "handler.lambda_handler"
  filename         = data.archive_file.agent.output_path
  source_code_hash = data.archive_file.agent.output_base64sha256
  timeout          = 120
  memory_size      = 512

  # Cost and blast-radius control: never more than 2 copies running at once.
  reserved_concurrent_executions = 2

  environment {
    variables = {
      MEMORY_TABLE       = aws_dynamodb_table.memory.name
      MODEL_ID           = var.model_id
      SECRET_ARN         = aws_secretsmanager_secret.tool_keys.arn
      APPROVAL_TOPIC_ARN = aws_sns_topic.approvals.arn
      GUARDRAIL_ID       = aws_bedrock_guardrail.agent.guardrail_id
      GUARDRAIL_VERSION  = aws_bedrock_guardrail_version.agent.version
    }
  }

  tracing_config {
    mode = "Active"
  }

  depends_on = [aws_cloudwatch_log_group.orchestrator]
}

# ---------- Scheduler: wake the agent on a timer ----------
resource "aws_scheduler_schedule" "daily" {
  name                         = "${var.name}-daily"
  schedule_expression          = var.schedule_expression
  schedule_expression_timezone = var.schedule_timezone

  flexible_time_window {
    mode = "OFF"
  }

  target {
    arn      = aws_lambda_function.orchestrator.arn
    role_arn = aws_iam_role.scheduler.arn
    input = jsonencode({
      text       = "Give me a short daily summary."
      session_id = "scheduled"
    })

    retry_policy {
      maximum_retry_attempts = 1
    }
  }
}

# ---------- Cost control: email alert when spend passes the budget ----------
resource "aws_budgets_budget" "monthly" {
  count        = var.monthly_budget_usd > 0 && var.approver_email != "" ? 1 : 0
  name         = "${var.name}-monthly"
  budget_type  = "COST"
  limit_amount = tostring(var.monthly_budget_usd)
  limit_unit   = "USD"
  time_unit    = "MONTHLY"

  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "FORECASTED"
    subscriber_email_addresses = [var.approver_email]
  }
}
