# No access keys here. Terraform finds credentials on its own:
# your Amazon Web Services CLI sign-in (AWS_PROFILE) or an IAM role. Never this file.
provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project   = var.name
      ManagedBy = "terraform"
    }
  }
}
