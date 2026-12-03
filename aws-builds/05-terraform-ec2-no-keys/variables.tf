variable "aws_region" {
  description = "Amazon Web Services Region to deploy into."
  type        = string
  default     = "us-east-1"
}

variable "name" {
  description = "Name used for the instance and related resources."
  type        = string
  default     = "ctl-terraform-demo"
}

variable "instance_type" {
  description = "EC2 instance type. t3.micro is Free Tier eligible for new accounts."
  type        = string
  default     = "t3.micro"
}
