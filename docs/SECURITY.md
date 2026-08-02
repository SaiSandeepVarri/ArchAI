# Security checklist

- Never commit AWS access keys, secret keys, session tokens or private PEM files.
- Store a CloudFront private signing key in AWS Secrets Manager.
- Replace wildcard CORS with the exact CloudFront origin before production use.
- Restrict Bedrock IAM permissions to approved model resources where supported.
- Add API Gateway throttling and AWS WAF for public production traffic.
- Avoid logging prompts when they could contain sensitive information.
- Set CloudWatch log-retention periods.
- Add dependency and secret scanning in GitHub.
- Review all generated architecture recommendations before implementation.
