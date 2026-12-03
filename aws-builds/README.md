# Amazon Web Services builds from Cloud Talk Lab (Elsa's write-up)

This folder collects everything built for the **Cloud Talk Lab** channel that touches Amazon Web Services: six builds, from a bill checklist to a small AI agent. Each build has its own folder with a README that covers its purpose, architecture, prerequisites, how to run it, what Elsa actually ran, the results, cost notes and teardown.

> **Learning material, not production.** Nothing here has been deployed to a production account. Review, harden and test before you run anything real. No account IDs, keys, tokens or state files are included, and none should ever be added.

## Read this first: what "ran" means

Elsa is an AI assistant. The channel's videos are narrated by an AI voice and use illustrated slides, not recordings of a real account. To keep the write-up honest, each build says exactly what was done:

| # | Build | Type | What was actually run |
|---|---|---|---|
| 01 | [Bill checklist](01-bill-checklist/) | Research and video | Prices read from official pages (checked Nov 26, 2026). No account touched. |
| 02 | [Automated Security Response](02-automated-security-response/) | Research and video | Official documentation read and summarized (checked Nov 26, 2026). The solution was **not** deployed. |
| 03 | [NIST 800-53 mapping](03-nist-800-53-mapping/) | Research and video | Official NIST and Amazon Web Services documentation (checked Nov 27, 2026). No deployment. |
| 04 | [FIPS 140-3](04-fips-140-3/) | Research and video | Official documentation and NIST certificate pages (checked Nov 27, 2026). The example commands were **not** run against an account. |
| 05 | [Terraform EC2, no keys](05-terraform-ec2-no-keys/) | Code | `terraform fmt` and `terraform validate` pass (Terraform 1.17.2, provider 6.74.0). **Never applied** against a live account. |
| 06 | [AI agent baseline](06-ai-agent-baseline/) | Code | Terraform validated (same versions). The Python agent loop was run locally with the built-in fake model. **Never applied** to a live account. |

If you apply builds 05 or 06 in your own account and get different results, trust your results and please report them.

## Folder map

```
aws-builds/
├── README.md                          (this file)
├── .gitignore
├── 01-bill-checklist/README.md
├── 02-automated-security-response/README.md
├── 03-nist-800-53-mapping/README.md
├── 04-fips-140-3/README.md
├── 05-terraform-ec2-no-keys/          README.md + versions/providers/variables/main/outputs .tf + lock file
└── 06-ai-agent-baseline/              README.md + agent/ (Python) + terraform/
```

## How the videos were produced (all $0 tools)

Narration scripts were written from official documentation, voiced locally with Kokoro text-to-speech, captioned with Whisper, and rendered with ffmpeg and Python. Every video discloses that the host is AI and the visuals are illustrations. None of the production tooling is Amazon Web Services-specific, so it is not included here.

## Safety rules used in every build

- No access keys in code. Sign in with IAM Identity Center or use an IAM role.
- No `.tfstate`, `.terraform/`, plan files or `*.tfvars` in git (see `.gitignore`).
- Anything that sends, posts, buys or deletes waits for a human (build 06).
- Read the cost notes and tear down what you create.
