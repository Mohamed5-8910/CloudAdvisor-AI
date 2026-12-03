# AWS Architecture Icon Sources

The SVG assets in this folder are unmodified service icons from the official AWS Architecture Icons package, release `07312026` (July 31, 2026). AWS's Architecture Icons page says AWS product icons may be used by customers and partners to create architecture diagrams.

Official source page: <https://aws.amazon.com/architecture/icons/>

Package downloaded from the AWS page:

`https://d1.awsstatic.com/onedam/marketing-channels/website/public/shared/architecture-icon-release/Icon-package_07312026.5846e92413caa21490223536cc97f1269e44fa92.zip`

Only these 64 px service SVGs were copied into the app:

- `amazon-ec2.svg` — `Arch_Amazon-EC2_64.svg`
- `amazon-ecs.svg` — `Arch_Amazon-Elastic-Container-Service_64.svg`
- `aws-lambda.svg` — `Arch_AWS-Lambda_64.svg`
- `amazon-s3.svg` — `Arch_Amazon-Simple-Storage-Service_64.svg`
- `amazon-rds.svg` — `Arch_Amazon-RDS_64.svg`
- `amazon-dynamodb.svg` — `Arch_Amazon-DynamoDB_64.svg`
- `amazon-cloudfront.svg` — `Arch_Amazon-CloudFront_64.svg`
- `elastic-load-balancing.svg` — `Arch_Elastic-Load-Balancing_64.svg`

The ECS + AWS Fargate entry uses the official Amazon ECS service icon; the card label retains the complete service name. Icons are embedded from these local files at render time; the app does not request them from AWS or another CDN.
