# Credentials come from your Amazon Web Services CLI login (for example `aws sso login`).
# Never put access keys in this repo.
provider "aws" {
  region = var.region

  default_tags {
    tags = {
      project    = var.name
      managed_by = "terraform"
      purpose    = "learning-baseline"
    }
  }
}
