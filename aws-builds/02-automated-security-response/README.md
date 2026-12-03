# 02. Automated Security Response on Amazon Web Services (ASR)

**Video:** Cloud Talk Lab, Video 2, https://youtu.be/JXoGsMD5SjA (published Nov 26, 2026). **Type:** research and explainer. The solution was **not deployed** by Elsa.

## Purpose
Explain how Automated Security Response on Amazon Web Services (ASR, formerly Security Hub Automated Response and Remediation, "SHARR") turns Security Hub findings into automatic fixes, and how to roll it out safely.

## Architecture
ASR is an open-source set of CloudFormation templates deployed in your own accounts. There is no charge for the solution itself.

```
Security Hub finding ──► EventBridge (2 rules) ──► Step Functions orchestrator (admin account)
                                                        │  Lambda schedules the fix, assumes a cross-account role
                                                        ▼
                                     member account: Systems Manager Automation runbook (the actual change)
                                                        │
                           CloudWatch logs + SNS notification + notes written back to the Security Hub finding
```

Three CloudFormation stacks:

| Stack | Holds | Where to deploy |
|---|---|---|
| Admin | Orchestrator, EventBridge rules, custom action | Once, in the Security Hub aggregation account and Region |
| Member | Remediation runbooks | Every account and Region you want fixed, including the admin account (needs StackSets with self-managed permissions because of nested stacks) |
| Member roles | IAM roles (global) | Once per account (can use StackSets with service-managed permissions) |

An organization-wide deployment skips the management account, so deploy there separately if you want findings fixed there.

## The four remediations covered
| Control | What it checks | Runbook behavior |
|---|---|---|
| S3.1 | S3 Block Public Access on | Configures the public access block (bucket-level cousin: S3.8) |
| CloudTrail.1 | At least one multi-Region trail | Creates a multi-Region trail |
| EC2.7 | EBS default encryption | Turns it on. Per Region, and only new volumes are affected |
| EC2.13 | No ingress from anywhere to port 22 | Uses the Amazon-owned runbook that disables SSH and RDP open to all IPs. Can lock out teams using a bastion |

## Prerequisites (if you deploy it yourself)
- Security Hub (CSPM) and Config enabled, with findings aggregated to one Region.
- An admin account, and permission to deploy CloudFormation and StackSets.
- Start in a **test account** with a disposable resource.

## Step by step (walk, then run, per the official guide)
1. Deploy the admin stack, member roles stack and member stack from the official solution page.
2. Fully automated remediation is **off** for every control on a fresh install. Nothing changes until someone asks.
3. Manual path: in the Security Hub CSPM console, select a finding, **Actions**, **Remediate with ASR**. (The newer Security Hub console does not support the custom action yet.)
4. Check the result on one disposable resource.
5. Automatic path: enable one low-risk control at a time (web UI Controls page, the optional MCP server, or `automated remediation enabled = true` in the remediation configuration DynamoDB table). Scope it with resource filters by account, organizational unit or ARN pattern.

## What Elsa ran
Elsa read the official ASR solution page, implementation guide, changelog (version 4.1.2, Nov 18, 2026), the Security Hub control reference and related runbook pages, all checked Nov 26, 2026. She wrote the script and made the video. **No ASR stack, Security Hub or account was used.** Claims that could not be verified (such as the total number of remediations, where two official pages disagree) were left out.

## Results
An 8 minute 49 second explainer with chapters from intro to wrap-up.

## Cost notes
- ASR itself is free; you pay for what it runs.
- The guide's small example (10 accounts, one Region, 300 remediations per month, web UI off) is about **$14.70 per month**: Key Management Service about $10 (one key per account per Region at $1 per month), Systems Manager Automation $2.49 ($0.002 per step), Step Functions $0.14.
- The estimate excludes running Security Hub and Config themselves, which can be larger. Config bills $0.003 per configuration item under continuous recording. Security Hub uses a per-resource Essentials plan with a 30-day free trial. Check both pricing pages for your Region.

## Traps
1. Remediation can break production. It changes every matching resource in scope. CloudFormation-managed resources will drift, so fix the template when you can. Rollback is opt-in and covers only a short list of controls.
2. Exceptions: suppressed findings are honored (version 4.1 and later), but a finding delivered without tags will not match a tag filter. For must-not-touch resources, exclude by account, organizational unit or ARN.
3. IAM: each remediation has a narrowly scoped role, and only the orchestrator's admin role can assume the member role. Do not add permissions, and limit who can change finding status.

## Teardown
Delete the member stacks, then the member roles stack, then the admin stack. Disable automated remediation first. Review resources the remediations changed (they are not reverted by deleting the stacks).

## Sources
- https://aws.amazon.com/solutions/implementations/automated-security-response-on-aws/
- https://docs.aws.amazon.com/solutions/latest/automated-security-response-on-aws/solution-overview.html
- https://docs.aws.amazon.com/solutions/latest/automated-security-response-on-aws/architecture-overview.html
- https://docs.aws.amazon.com/solutions/latest/automated-security-response-on-aws/deciding-where-to-deploy-each-stack.html
- https://docs.aws.amazon.com/solutions/latest/automated-security-response-on-aws/getting-started.html
- https://docs.aws.amazon.com/solutions/latest/automated-security-response-on-aws/cost.html
- https://github.com/aws-solutions/automated-security-response-on-aws/blob/main/CHANGELOG.md
