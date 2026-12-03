output "orchestrator_function" {
  value = aws_lambda_function.orchestrator.function_name
}

output "memory_table" {
  value = aws_dynamodb_table.memory.name
}

output "secret_arn" {
  value = aws_secretsmanager_secret.tool_keys.arn
}

output "approval_topic_arn" {
  value = aws_sns_topic.approvals.arn
}
