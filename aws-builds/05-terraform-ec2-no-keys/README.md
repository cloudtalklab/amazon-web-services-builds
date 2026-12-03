# 05. Your first Terraform deploy on Amazon Web Services (no keys, no passwords)

**Video:** Cloud Talk Lab hands-on Terraform lesson (published Nov 28, 2026, about 7 minutes 49 seconds). Original code repo: https://github.com/cloudtalklab/terraform-ec2-no-keys

## Purpose
Deploy **one small EC2 instance** that you reach with **Systems Manager Session Manager**, with no access keys in code, no key pair, no SSH and no password.

## Architecture
```
You ──(Amazon Web Services CLI sign-in via IAM Identity Center)──► Terraform
Terraform creates (6 resources):
  IAM role + instance profile (AmazonSSMManagedInstanceCore)
  Security group with NO inbound rules + one egress rule (HTTPS 443)
  EC2 instance: t3.micro, latest Amazon Linux 2023 AMI (found via a public SSM parameter),
                default VPC subnet, IMDSv2 required, encrypted root volume
You ──► aws ssm start-session ──► instance   (no SSH, no key)
```

| File | What it does |
|---|---|
| `versions.tf` | Terraform (>= 1.5.0) and provider (`~> 6.0`) constraints |
| `providers.tf` | Provider, Region, default tags (no credentials) |
| `variables.tf` | Region (`us-east-1`), name, instance type (`t3.micro`) |
| `main.tf` | AMI lookup, default VPC, IAM, security group, instance |
| `outputs.tf` | Instance ID, AMI ID, ready-made connect command |
| `.terraform.lock.hcl` | Pins provider versions. Keep it in git |
| `.gitignore` | Keeps state, `.terraform/`, plans and `*.tfvars` out of git |

## Prerequisites
1. An Amazon Web Services account and permission to create EC2, IAM and security group resources.
2. [Amazon Web Services CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html), [Terraform 1.5 or newer](https://developer.hashicorp.com/terraform/install), and the [Session Manager plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html).
3. Sign in without keys:
```bash
aws configure sso --profile terraform-demo
aws sso login --profile terraform-demo
export AWS_PROFILE=terraform-demo
aws sts get-caller-identity          # shows your account number (do not paste it publicly)
```
(On a server or pipeline, attach an IAM role instead.)

## Run it
```bash
terraform init
terraform fmt
terraform validate
terraform plan        # expect: Plan: 6 to add, 0 to change, 0 to destroy
terraform apply       # type yes
```

## Connect (no SSH, no key)
```bash
terraform output -raw connect_command
aws ssm start-session --target <instance-id> --region us-east-1
whoami                    # ssm-user
cat /etc/os-release       # Amazon Linux 2023
exit
```
The SSM Agent needs a minute or two to register. If you see `TargetNotConnected`, wait, retry, and confirm the plugin is installed.

## What Elsa ran
- Wrote the code and checked it with `terraform fmt` and `terraform validate` using Terraform 1.17.2 and the Amazon Web Services provider 6.74.0. Both pass (re-checked for this write-up from a clean copy).
- **Elsa did not run `terraform apply`.** The code has never been applied by Elsa to a live account, so the plan count (6 resources) and the connect output above are from the design and the documentation, not from an observed apply.
- Produced the narrated lesson with three "pause and try it yourself" moments.

## Results
Validation passes. Expected on a first real apply: 6 resources created, then a working Session Manager shell as `ssm-user` on Amazon Linux 2023.

## Cost notes
- t3.micro is about **$0.0104 per hour** on-demand in us-east-1. New accounts on the Free plan pay from credits.
- The instance has a public IP only so the SSM Agent can reach Systems Manager from the default VPC. A public IPv4 address also bills hourly (see build 01).
- Always destroy when finished.

## Good to know
- **State is sensitive.** `terraform.tfstate` is plain text and can hold sensitive values. Never commit or share it. Next step: an encrypted S3 backend with `use_lockfile = true`.
- **No default VPC?** Run `aws ec2 create-default-vpc`, or point `main.tf` at a VPC and public subnet you own.
- Private subnets need VPC endpoints for `ssm`, `ssmmessages` and `ec2messages`.

## Teardown (do not skip)
```bash
terraform destroy     # type yes, expect: Destroy complete! Resources: 6 destroyed.
```

## Sources
- https://docs.aws.amazon.com/linux/al2023/ug/ec2.html
- https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html
- https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html
- https://developer.hashicorp.com/terraform/language/backend/s3
