# 01. The first 15 minutes on every Amazon Web Services bill

**Video:** Cloud Talk Lab, Video 1 (published Nov 26, 2026). **Type:** research and checklist. No code, no account touched.

## Purpose
A quick, repeatable pass over an Amazon Web Services bill to find leftover spend: things that are idle but still billing.

## Architecture
None to deploy. The checklist walks the console in this order:

```
Cost Explorer (last 30 days) → 1 Public IPv4 → 2 NAT gateways → 3 EBS volumes + snapshots
                             → 4 Load balancers → 5 CloudWatch log retention → write a list, delete nothing yet
```

## Prerequisites
- Read access to Billing and Cost Management, plus EC2, VPC, Elastic Load Balancing and CloudWatch.
- A browser. No tools to install.

## Steps (what the video teaches)
1. **Minutes 1 to 3:** open Cost Explorer, last 30 days, group by service, and note the top lines.
2. **Public IPv4 addresses.** Billed at **$0.005 per hour** per address, in use or idle. $0.005 x 24 x 30 = **$3.60** per address per 30-day month.
3. **NAT gateways.** US East (Ohio) example: **$0.045 per hour** plus **$0.045 per GB** processed. $0.045 x 24 x 30 = **$32.40** per month just to exist. Check route tables before deleting. Use a gateway VPC endpoint for S3 traffic where possible.
4. **EBS volumes and snapshots.** Look for volumes in state *available* and old snapshots, including those of retired AMIs. No dollar rate is quoted in the video; use the EBS pricing page for your Region.
5. **Load balancers.** Any balancer with no healthy targets or no DNS pointing at it is a candidate. Rate not quoted; use the Elastic Load Balancing pricing page.
6. **CloudWatch log groups.** Look for retention set to *Never expire*.
7. **Before deleting anything:** make a list, confirm owners, and never delete a snapshot that is the recovery path for something in production.

## What Elsa ran
Elsa read the official pricing pages (Amazon VPC pricing and Amazon EBS pricing, checked Nov 26, 2026), wrote the script, and produced the video with a local text-to-speech voice and illustrated slides. No real account was opened, and no real bill data appears in the video.

## Results
A video of about 6 to 7 minutes with the five-check structure above, and no invented savings number. Prices can change; confirm on the live pages.

## Cost notes
$0 to follow. Cost Explorer's console is free to use.

## Teardown
Nothing to tear down.

## Sources
- https://aws.amazon.com/vpc/pricing/
- https://aws.amazon.com/ebs/pricing/
