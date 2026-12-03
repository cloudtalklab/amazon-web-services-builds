# 06. AI agent baseline on Amazon Web Services

A companion to the Cloud Talk Lab article on how AI agents actually work and what a baseline looks like on Amazon Web Services and Azure. This folder holds the Amazon Web Services half only. If the repository also has an Azure folder or a top-level baseline README written by Kendra, those are separate and untouched.

> **Learning baseline, not production.** Review, harden and test before running anything real.

## Purpose
Show the shape of a small personal AI agent: a language model in a loop, with tools, memory, a schedule, secrets, guardrails, and a human approval step before anything risky is sent.

## Architecture
```
 You ──request/approve──►┌──────────────────────┐──Converse──► Amazon Bedrock (+ Guardrails)
                         │  Lambda orchestrator │──────────► DynamoDB (memory, pending approvals)
 EventBridge Scheduler ─►│     (agent loop)     │──────────► Secrets Manager (API keys, set outside Terraform)
                         └──────────────────────┘──────────► SNS ──email──► You (approval requests)
                                   └──► CloudWatch logs + X-Ray tracing
```
Terraform resources: Lambda function (Python 3.12, 512 MB, 120 s timeout, reserved concurrency 2), DynamoDB table (pay per request, TTL, point-in-time recovery, encrypted), Secrets Manager secret (placeholder only), SNS topic with optional email subscription, Bedrock Guardrail (hate, violence, prompt-attack filters; blocks card and Social Security numbers), EventBridge Scheduler daily at 8:00 in America/Los_Angeles, least-privilege IAM roles, a CloudWatch log group (14 days retention), and an optional monthly budget alert.

| Path | What it is |
|---|---|
| `agent/agent.py` | Agent loop with safe tool (`get_current_time`), risky tool (`send_message`), approval store, local fake model |
| `agent/handler.py` | Lambda entry point: run the agent, or approve a pending action |
| `agent/requirements.txt` | `boto3` (already in the Lambda runtime; for local runs) |
| `terraform/` | `main.tf`, `iam.tf`, `guardrails.tf`, `variables.tf`, `outputs.tf`, `providers.tf`, `versions.tf`, `terraform.tfvars.example` |

Two rules keep it safe: **safe tools run on their own; risky tools wait for a human** (enforced in code, not in the prompt), and **hard limits** (6 steps per run, concurrency cap of 2, a budget alert).

## Prerequisites
- Terraform 1.6 or newer, Amazon Web Services CLI v2 signed in (for example `aws sso login`).
- Access to your chosen Bedrock model enabled in the Bedrock console (default `amazon.nova-lite-v1:0`; check current IDs).
- Python 3 for the local run.

## Run it locally (no cloud, $0)
```bash
cd agent
python3 agent.py --local
```
A safe tool runs automatically, then the send action pauses and asks you to approve.

## Deploy
```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars   # edit region, model_id, approver_email (git-ignored)
terraform init
terraform plan
terraform apply

# Optional: store tool API keys (never in code)
aws secretsmanager put-secret-value --secret-id agent-baseline/tool-api-keys \
  --secret-string '{"example_api_key":"set-me"}'

# Talk to it
aws lambda invoke --function-name agent-baseline-orchestrator \
  --cli-binary-format raw-in-base64-out \
  --payload '{"text":"What time is it? Then say hello to sam@example.com","session_id":"me"}' out.json && cat out.json

# Approve a pending send (the id arrives by email via SNS)
aws lambda invoke --function-name agent-baseline-orchestrator \
  --cli-binary-format raw-in-base64-out \
  --payload '{"action":"approve","approval_id":"<id>"}' out.json && cat out.json
```
Confirm the SNS subscription email so approval requests reach you.

## What Elsa ran
- `terraform fmt -check` and `terraform validate`: pass (Terraform 1.17.2, provider 6.74.0), re-run from a clean copy for this write-up.
- `python3 -m py_compile` on the agent files: pass.
- `python3 agent.py --local` with the built-in fake model: the safe tool ran, the send action stopped at "Approval needed", and answering `n` printed "Not sent." Nothing was sent.
- **Not run:** `terraform apply`, a real Bedrock call, the Lambda, SNS emails. No live account was used.

## Results
Local approval flow works as designed. Cloud behavior is untested by Elsa.

## Cost notes
Everything is serverless or pay per request, so an idle agent costs very little, and model tokens are usually the biggest line. Caps: `MAX_STEPS`, Lambda reserved concurrency, and the budget alert (default $20 per month, created only when an approver email is set). Secrets Manager charges a small monthly fee per secret, and the scheduled daily run makes one model call per day; confirm current prices before deploying.

## Security notes
- No keys in code. IAM roles only; third-party keys live in Secrets Manager.
- The orchestrator can reach only its own table, secret, topic, logs and one model.
- Treat everything the agent reads as untrusted (prompt injection). Guardrails help, but the approval gate is the real backstop.
- Before production: private networking, authentication in front of any HTTP route, a dead-letter queue, alarms, tests, and a review of every IAM statement.

## Teardown
```bash
cd terraform
terraform destroy
```
The secret has a 7-day recovery window, so its name stays reserved for a week after deletion.

## Where to go next
Bedrock AgentCore Runtime for managed sessions and memory, Bedrock Knowledge Bases for long-term memory, Step Functions task tokens for approvals that wait for days, and a second specialist agent.

License: see `LICENSE` in this folder.
