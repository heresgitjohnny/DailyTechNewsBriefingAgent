# Deployment Guide - Bedrock Edition

## Prerequisites

- AWS Account with appropriate permissions
- AWS CLI v2 configured with credentials
- Python 3.12+ (optional, for local testing only)
- pip (Python package manager, optional)
- **NOTE**: No Anthropic API key needed - uses AWS Bedrock instead

## Key Advantages Over Previous Version

✅ **No external API keys** - Uses AWS Bedrock
✅ **Easy model updates** - Change Claude model via SSM without redeploying
✅ **Unified billing** - Single AWS bill instead of separate Anthropic charges
✅ **IAM-based access** - Secure access control without storing credentials
✅ **Private connectivity** - Communication stays within AWS network

## Deployment Steps

### 1. Set Environment Variables

```bash
# Linux/macOS
export NOTIFICATION_EMAIL="your-email@example.com"
export AWS_REGION="us-east-1"  # Optional, defaults to us-east-1
export BEDROCK_MODEL_ID="anthropic.claude-3-5-sonnet-20241022-v2:0"  # Optional
export STACK_NAME="rss-news-aggregator"  # Optional
```

```powershell
# PowerShell
$env:NOTIFICATION_EMAIL = "your-email@example.com"
$env:AWS_REGION = "us-east-1"
$env:BEDROCK_MODEL_ID = "anthropic.claude-3-5-sonnet-20241022-v2:0"
$env:STACK_NAME = "rss-news-aggregator"
```

### 2. Deploy Using Script

**Linux/macOS:**
```bash
chmod +x deploy.sh
./deploy.sh
```

**Windows (PowerShell):**
```powershell
.\deploy.ps1 `
    -StackName "rss-news-aggregator" `
    -AwsRegion "us-east-1" `
    -NotificationEmail $env:NOTIFICATION_EMAIL `
    -BedrockModelId "anthropic.claude-3-5-sonnet-20241022-v2:0"
```

### 3. Confirm SNS Subscription

After deployment, check your email for an AWS SNS subscription confirmation. Click the confirmation link to start receiving notifications.

## Manual Deployment Steps (If not using script)

If you prefer to deploy manually:

```bash
# 1. Create S3 bucket for Lambda layer
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET_NAME="rss-news-agent-layer-${ACCOUNT_ID}"
aws s3 mb s3://$BUCKET_NAME 2>/dev/null || true

# 2. Build and upload dependencies layer
mkdir -p lambda_layer/python
pip install -r requirements.txt -t lambda_layer/python/
cd lambda_layer
zip -r ../lambda-layer.zip .
cd ..
aws s3 cp lambda-layer.zip s3://$BUCKET_NAME/

# 3. Deploy CloudFormation stack
aws cloudformation deploy \
    --template-file template.yaml \
    --stack-name rss-news-aggregator \
    --parameter-overrides \
        NotificationEmail="$NOTIFICATION_EMAIL" \
        BedrockModelId="anthropic.claude-3-5-sonnet-20241022-v2:0" \
    --region $AWS_REGION \
    --capabilities CAPABILITY_NAMED_IAM
```

## Configuration

### Bedrock Model Management

The Bedrock model is stored in SSM Parameter Store and can be updated instantly without redeploying Lambda:

**View current model:**
```bash
aws ssm get-parameter --name /rss-news-agent/bedrock-model-id --query 'Parameter.Value'
```

**Change model (instant effect):**
```bash
aws ssm put-parameter \
    --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-sonnet-20250219-v1:0" \
    --overwrite
```

**Available Claude Models via Bedrock:**
- `anthropic.claude-3-opus-20250219-v1:0` - Most capable (slower, higher cost)
- `anthropic.claude-3-sonnet-20250219-v1:0` - Balanced (recommended)
- `anthropic.claude-3-5-sonnet-20241022-v2:0` - Fast, cost-effective (current default)
- `anthropic.claude-3-haiku-20250307-v1:0` - Fastest, cheapest

**Cost Comparison (approximate per 1M input tokens):**
- Opus: ~$15
- Sonnet: ~$3
- Haiku: ~$0.25

### Updating RSS Feeds

To modify the list of RSS feeds after deployment:

```bash
# Get current feeds
aws ssm get-parameter --name /rss-news-agent/feeds --query 'Parameter.Value'

# Add a new feed
CURRENT=$(aws ssm get-parameter --name /rss-news-agent/feeds --query 'Parameter.Value' --output text)
NEW_FEEDS=$(echo "$CURRENT" | jq '. += [{"name":"New Feed","url":"https://example.com/feed"}]')
aws ssm put-parameter \
    --name /rss-news-agent/feeds \
    --value "$NEW_FEEDS" \
    --overwrite
```

### Scheduling

The agent runs daily at **5AM AWST (Perth time)**, which is **9PM UTC** the previous day.

To change the schedule, update the `ScheduleExpression` in `template.yaml`:

```yaml
ScheduleExpression: cron(0 21 * * ? *)  # Format: minute hour day-of-month month day-of-week year
```

Examples:
- `cron(0 6 * * ? *)` - 6:00 AM UTC
- `cron(30 14 * * ? *)` - 2:30 PM UTC
- `cron(0 0 * * ? *)` - Midnight UTC

Then redeploy:
```bash
aws cloudformation deploy --template-file template.yaml --stack-name rss-news-aggregator --capabilities CAPABILITY_NAMED_IAM
```

## Verification

### Check Deployment Status

```bash
aws cloudformation describe-stacks \
    --stack-name rss-news-aggregator \
    --query 'Stacks[0].[StackStatus,StackStatusReason]'
```

### Manually Trigger the Agent

```bash
aws lambda invoke \
    --function-name rss-news-aggregator \
    --payload '{}' \
    response.json && cat response.json
```

### View Logs

```bash
# View recent logs
aws logs tail /aws/lambda/rss-news-aggregator --follow

# View specific time range
aws logs filter-log-events \
    --log-group-name /aws/lambda/rss-news-aggregator \
    --start-time $(date -d '1 hour ago' +%s)000

# Search for model ID in logs
aws logs filter-log-events \
    --log-group-name /aws/lambda/rss-news-aggregator \
    --filter-pattern "model_id"
```

### Check SNS Topic

```bash
# List subscriptions
aws sns list-subscriptions-by-topic \
    --topic-arn $(aws cloudformation describe-stacks \
        --stack-name rss-news-aggregator \
        --query 'Stacks[0].Outputs[?OutputKey==`NewsDigestTopicArn`].OutputValue' \
        --output text)
```

### Verify Bedrock Access

```bash
# Check if Lambda can invoke Bedrock
aws lambda invoke \
    --function-name rss-news-aggregator \
    --log-type Tail \
    /tmp/output.json | jq '.LogResult' | base64 -d | grep -i bedrock
```

## Troubleshooting

### Deployment Failed

1. Check for errors:
```bash
aws cloudformation describe-stack-events \
    --stack-name rss-news-aggregator \
    --query 'StackEvents[0:5]'
```

2. Check S3 bucket:
```bash
aws s3 ls | grep rss-news-agent-layer
```

### No SNS Messages Received

1. Verify subscription is confirmed:
```bash
aws sns list-subscriptions-by-topic \
    --topic-arn $(aws cloudformation describe-stacks \
        --stack-name rss-news-aggregator \
        --query 'Stacks[0].Outputs[0].OutputValue' \
        --output text)
```

2. Check Lambda permissions:
```bash
aws lambda get-policy --function-name rss-news-aggregator
```

### Lambda Execution Errors

1. Check CloudWatch logs:
```bash
aws logs tail /aws/lambda/rss-news-aggregator --follow
```

2. Test manually:
```bash
aws lambda invoke \
    --function-name rss-news-aggregator \
    --log-type Tail \
    response.json
```

### Bedrock Access Denied

1. Verify IAM permissions:
```bash
aws iam get-role --role-name rss-news-agent-lambda-role
```

2. Check Bedrock model availability in your region:
```bash
aws bedrock list-foundation-models --by-provider "anthropic" --region $AWS_REGION
```

### Invalid Model ID in SSM

1. Check current model:
```bash
aws ssm get-parameter --name /rss-news-agent/bedrock-model-id
```

2. Update with valid model:
```bash
aws ssm put-parameter \
    --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-5-sonnet-20241022-v2:0" \
    --overwrite
```

## Cost Estimation

### AWS Service Costs (Monthly)

| Service | Cost | Usage |
|---------|------|-------|
| Lambda | $0.20 | 1 invocation/day |
| Bedrock | Variable | ~1000-2000 tokens/day |
| SNS | $0.01 | 1-2 messages/day |
| CloudWatch | $0.50 | 14-day log retention |
| EventBridge | Free | 1 rule (first 100 free) |
| S3 | Minimal | Layer storage |
| SSM Parameters | Free | 5 parameters free tier |

**Total AWS costs: ~$0.71/month + Bedrock usage**

### Bedrock Pricing Examples

For ~1500 tokens per day with Claude 3.5 Sonnet:
- **Claude 3.5 Sonnet**: ~$0.15/day (~$4.50/month)
- **Claude 3 Sonnet**: ~$0.09/day (~$2.70/month)
- **Claude 3 Haiku**: ~$0.04/day (~$1.20/month)

**Total estimated cost: $0.71 + $1-5/month Bedrock = $1.71-5.71/month**

This is typically cheaper than direct Anthropic API charges due to volume discounts through AWS.

## Cleanup

To delete the stack and all resources:

```bash
# Delete CloudFormation stack
aws cloudformation delete-stack --stack-name rss-news-aggregator

# Delete S3 bucket and contents
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET_NAME="rss-news-agent-layer-${ACCOUNT_ID}"
aws s3 rm s3://$BUCKET_NAME/ --recursive
aws s3 rb s3://$BUCKET_NAME/
```

## Next Steps

1. Verify deployment was successful
2. Confirm SNS subscription in email
3. (Optional) Read [OPERATIONS.md](./OPERATIONS.md) for daily management
4. (Optional) Review [CONFIG.md](./CONFIG.md) for customization options
5. (Optional) Read [ARCHITECTURE.md](./ARCHITECTURE.md) for technical details

## Support

- Check CloudWatch logs for specific error messages
- Review [FAQ.md](./FAQ.md) for common questions
- See [TROUBLESHOOTING section above](#troubleshooting) for known issues
