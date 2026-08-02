# Deployment guide

Uploading this repository to GitHub does not deploy it to AWS.

A real deployment requires:

- An AWS account
- Billing configured
- Access to at least one Amazon Bedrock model
- IAM permission to deploy CloudFormation/SAM resources
- A reviewed CORS origin and security configuration

The included `template.yaml` is infrastructure as code for AWS SAM. A developer can deploy it using AWS CloudShell or a local AWS CLI environment. Do not deploy resources you do not understand because AWS usage can generate charges.

After deployment:

1. Upload the files inside `frontend/` to the generated S3 bucket.
2. Replace `apiUrl` in `frontend/config.js` with the API output.
3. Set `demoMode` to `false`.
4. Re-upload `config.js`.
5. Invalidate the CloudFront cache if required.

For a portfolio repository, deployment is optional. Keep screenshots of the demo interface in `docs/screenshots/` after opening `frontend/index.html`.
