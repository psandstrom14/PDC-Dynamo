# Serverless PDC Project

This project is a small AWS serverless class project. Its SAM template defines a DynamoDB table for store items, and a Python script can load sample donut records into that table. The current repository contains the table infrastructure and seed data; it does not currently include an application/API or Lambda function.

## Project files

| File | Purpose |
| --- | --- |
| `template.yaml` | AWS SAM/CloudFormation template. Defines the `StoreItems` DynamoDB table with `storeId` as the partition key and `itemId` as the sort key. |
| `samconfig.toml` | Default SAM CLI deployment settings, including stack name (`pdc-serverless`), AWS region (`us-west-2`), and deployment prompts. |
| `seed_data.py` | Reads and validates `data/donuts.json`, then writes the records to the deployed DynamoDB table using boto3. Running it makes AWS changes. |
| `requirements.txt` | Python third-party dependencies for the seed script: boto3 and botocore with its CRT extra for browser-based AWS CLI login support. |
| `data/donuts.json` | Sample donut records consumed by `seed_data.py`. Each record needs `storeId`, `itemId`, `name`, `price`, and `imageUrl`. |
| `test-item.json` | One sample item in DynamoDB's low-level AttributeValue JSON format, useful when manually testing DynamoDB operations. |
| `query-values.json` | Sample expression attribute values in DynamoDB's low-level AttributeValue JSON format, for a query filtered by store. |
| `README.md` | Project overview, file guide, and teammate setup instructions. |

## Start working

### 1. Install the tools

Install Python, the AWS CLI, and the AWS SAM CLI. Confirm Git Bash can find them:

```bash
python --version
aws --version
sam --version
```

### 2. Set up Python dependencies

From the project root in Git Bash, create and activate a virtual environment, then install the pinned project dependencies:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

The virtual environment keeps this project's Python packages separate from other projects on your computer.

### 3. Configure AWS access

Use an AWS account and credentials/profile authorized to deploy the SAM stack and write to DynamoDB. With AWS CLI browser-based login, sign in using the profile configured for your account:

```bash
aws login --profile <your-profile>
```

For a configured IAM Identity Center (SSO) profile, use:

```bash
aws sso login --profile <your-profile>
```

Select the profile for SAM and the seed script in the current Git Bash session:

```bash
export AWS_PROFILE=<your-profile>
```

The project is configured for `us-west-2`. Make sure your profile and any required credentials are available before running AWS commands.

### 4. Validate and deploy the table

From the project root:

```bash
sam validate
sam build
sam deploy
```

The first deployment may ask you to confirm the generated change set. Review it before accepting. SAM deploys the CloudFormation stack and creates the DynamoDB table. The `samconfig.toml` file supplies the default stack and region settings.

### 5. Seed the sample data

After the table exists and your active AWS credentials have permission to write to it:

```bash
python seed_data.py
```

The script validates all records before writing. It uses `storeId` and `itemId` as the DynamoDB key; seeding again replaces items with matching keys. Review `data/donuts.json` before running if you change the sample data.

## Working on the project

- Make infrastructure changes in `template.yaml` and review the SAM change set before deployment.
- Make seed data changes in `data/donuts.json`; keep all required fields and unique `storeId`/`itemId` pairs.
- Add any new Python third-party packages to `requirements.txt` with suitable version constraints.
- Keep credentials out of the repository. Use AWS CLI profiles or your organization's approved credential flow.

## Removing the deployed stack

When the class project is no longer needed, the stack can be removed with:

```bash
sam delete
```

Review the resources and any retained data before confirming deletion.
