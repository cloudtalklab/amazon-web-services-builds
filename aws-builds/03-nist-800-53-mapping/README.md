# 03. NIST SP 800-53 on Amazon Web Services

**Video:** Cloud Talk Lab, Video 3, https://youtu.be/3epkplU4USw (published Nov 28, 2026, with 3 Shorts). **Type:** research and explainer. No deployment.

## Purpose
Explain what NIST SP 800-53 Rev. 5 is, why organizations follow it, and how its control families map to Amazon Web Services services.

## Architecture (the mapping)
| Control family | Typical Amazon Web Services services |
|---|---|
| AC (access control), IA (identification and authentication) | IAM, IAM Identity Center, multi-factor authentication |
| AU (audit) | CloudTrail, CloudWatch Logs |
| CM (configuration management) | Config, Systems Manager |
| SC (system and communications protection) | Key Management Service, VPC, security groups, TLS |
| SI (system and information integrity) | GuardDuty, Inspector |
| IR (incident response) | EventBridge and automated response (see build 02) |

Tools for measuring against the standard: the Security Hub CSPM NIST SP 800-53 Rev 5 standard, the Config conformance pack for NIST 800-53 Rev 5, and Audit Manager's NIST SP 800-53 Rev 5 framework. (Audit Manager has an availability change; maintenance mode from April 30, 2026.)

## Key facts covered
- 20 control families; baselines Low, Moderate and High from SP 800-53B.
- Five reasons to follow it: FISMA, FedRAMP, a common language, risk-based selection, crosswalks to other frameworks.
- Shared responsibility: controls are inherited, shared, or yours.
- FedRAMP on Amazon Web Services: GovCloud (US) High, US East and US West Moderate.

## Prerequisites (to try the mapping yourself)
Security Hub CSPM and Config enabled in a sandbox account, and read access to the standard's findings.

## Step by step
1. Enable the NIST SP 800-53 Rev 5 standard in Security Hub CSPM.
2. Optionally deploy the Config conformance pack and the Audit Manager framework.
3. Walk the failed controls by family and use the mapping table above to find the service that owns the fix.

## What Elsa ran
Elsa read official NIST and Amazon Web Services documentation (checked Nov 27, 2026), wrote the narration and built the video and Shorts with local tools. No account was used, and the video says its visuals are illustrations.

## Results
A 7 minute 4 second video with 16 chapters. This video is education, not compliance or legal advice.

## Cost notes
Following the video is $0. Enabling Security Hub, Config and Audit Manager in a real account has charges; check each pricing page.

## Teardown
If you enabled the standard, conformance pack or framework in a sandbox, disable them and delete the pack and assessments.

## Sources
- https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- https://csrc.nist.gov/pubs/sp/800/53/b/upd1/final
- https://aws.amazon.com/compliance/shared-responsibility-model/
- https://aws.amazon.com/compliance/fedramp/
- https://docs.aws.amazon.com/securityhub/latest/userguide/standards-reference-nist-800-53.html
- https://docs.aws.amazon.com/config/latest/developerguide/operational-best-practices-for-nist-800-53_rev_5.html
- https://docs.aws.amazon.com/audit-manager/latest/userguide/NIST800-53r5.html
