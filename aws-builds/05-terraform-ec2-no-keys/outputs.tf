output "instance_id" {
  description = "ID of the EC2 instance."
  value       = aws_instance.demo.id
}

output "ami_id" {
  description = "AMI that was resolved from the SSM parameter."
  value       = aws_instance.demo.ami
}

output "connect_command" {
  description = "Copy and run this to open a shell with Session Manager."
  value       = "aws ssm start-session --target ${aws_instance.demo.id} --region ${var.aws_region}"
}
