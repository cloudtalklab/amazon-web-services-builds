# 04. FIPS 140-3 on Amazon Web Services: validated crypto and how to verify it

**Video:** Cloud Talk Lab, Video 4 (about 7 minutes 19 seconds). **Type:** research and explainer. The example commands were **not** run against a live account by Elsa.

## Purpose
Explain what FIPS 140 is, FIPS 140-2 versus 140-3, the four security levels, what "CMVP validated" means compared with "FIPS compliant", which Amazon Web Services services use validated modules, and four ways to verify it.

## Architecture
Amazon Web Services FIPS endpoints use the AWS-LC cryptographic library (dynamic). Key Management Service hardware security modules and CloudHSM are validated at FIPS 140-3 Level 3. Private CA keys sit in FIPS 140-3 Level 3 HSMs. S3 and DynamoDB at-rest encryption use AWS-LC (static). EBS uses the Nitro system. FIPS endpoints are in US commercial, GovCloud and Canada Regions only.

## Facts verified (Nov 27, 2026)
- 140-3 became effective Sep 22, 2019; 140-2 certificates moved to Historical after Sep 21, 2026. Historical does not mean revoked.
- KMS HSM certificate #4884 (140-3 Level 3, active). AWS-LC 3 (static) certificate #5314 (140-3 Level 1, includes ML-KEM). Other AWS-LC certificates: #4631, #4759, #4816.
- CloudHSM cluster mode (FIPS or NON_FIPS) cannot be changed after creation.
- Always check the current CMVP entry; the numbers are examples.

## Prerequisites
Amazon Web Services CLI v2, an account in a Region with FIPS endpoints, and (for example 2) an Amazon Linux 2023 instance you can reboot.

## Step by step
**Example 1: use FIPS endpoints**
```bash
export AWS_USE_FIPS_ENDPOINT=true        # or use_fips_endpoint = true in ~/.aws/config
aws kms list-keys --debug 2>&1 | grep -i fips
```
Note: `--endpoint-url` overrides this setting.

**Example 2: Amazon Linux 2023 FIPS mode**
```bash
sudo fips-mode-setup --enable && sudo reboot
fips-mode-setup --check
```

**Verify it (four ways)**
1. Look up the certificate in NIST's CMVP database.
2. Confirm the endpoint with `--debug` output or `openssl s_client`.
3. In CloudTrail, check `tlsDetails.clientProvidedHostHeader` (the record also has `tlsVersion`, `cipherSuite`, `keyExchange`).
4. Use the Security Hub CSPM and Config checks.

## What Elsa ran
Elsa read the official FIPS page (updated Nov 17, 2026), NIST CMVP pages, Key Management Service, CloudHSM, Private CA, SDK endpoint and CloudTrail documentation, wrote the narration, and built the video. The commands above come from the documentation and are listed in the video description. They were not run against an account by Elsa.

## Results
A 7 minute video with 19 chapters and the four verification methods.

## Cost notes
$0 to follow. In a real account, CloudHSM clusters, Key Management Service keys and test instances cost money; check each pricing page first.

## Teardown
Reverse FIPS mode on a test instance with `sudo fips-mode-setup --disable` and a reboot, or terminate the instance. Unset the environment variable.

## Sources
- https://aws.amazon.com/compliance/fips/
- https://csrc.nist.gov/projects/cryptographic-module-validation-program
- https://docs.aws.amazon.com/sdkref/latest/guide/feature-endpoints.html
- https://docs.aws.amazon.com/cloudhsm/latest/userguide/cluster-hsm-types.html
- https://docs.aws.amazon.com/privateca/latest/userguide/data-protection.html
- https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html
