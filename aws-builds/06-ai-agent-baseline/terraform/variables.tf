variable "name" {
  description = "Short name used as a prefix for every resource."
  type        = string
  default     = "agent-baseline"
}

variable "region" {
  description = "Amazon Web Services Region. Pick one where your Bedrock model is available."
  type        = string
  default     = "us-east-1"
}

variable "model_id" {
  description = "Bedrock model or inference profile ID the agent may call. Check the Bedrock console for current IDs."
  type        = string
  default     = "amazon.nova-lite-v1:0"
}

variable "schedule_expression" {
  description = "When the scheduled run fires (EventBridge Scheduler syntax)."
  type        = string
  default     = "cron(0 8 * * ? *)"
}

variable "schedule_timezone" {
  description = "Time zone for the schedule."
  type        = string
  default     = "America/Los_Angeles"
}

variable "approver_email" {
  description = "Email that receives approval requests. Leave empty to skip the subscription."
  type        = string
  default     = ""
}

variable "monthly_budget_usd" {
  description = "Monthly cost alert threshold in USD. Set to 0 to skip the budget."
  type        = number
  default     = 20
}

variable "log_retention_days" {
  description = "How long to keep logs."
  type        = number
  default     = 14
}
