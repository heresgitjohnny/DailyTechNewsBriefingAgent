# Quick Start Guide

Get the RSS News Aggregator up and running in 5 minutes.

## 1. Prerequisites ✓

Ensure you have:
- AWS Account with credentials configured
- AWS CLI v2 installed and configured
- Python 3.12+
- Anthropic API key (get from https://console.anthropic.com)

## 2. Prepare Environment (1 min)

```bash
# Clone/download the project
cd rss-news-aggregator

# Set environment variables
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
export NOTIFICATION_EMAIL="your-email@example.com"
export AWS_REGION="us-east-1"  # Optional
```

## 3. Deploy Stack (3 min)

```bash
# Make script executable (Linux/macOS)
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

Or on **Windows (PowerShell)**:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\deploy.ps1
```

## 4. Verify Deployment (1 min)

```bash
# Check stack status
aws cloudformation describe-stacks \
    --stack-name rss-news-aggregator \
    --query 'Stacks[0].StackStatus'

# Confirm SNS subscription
# → Check your email and click the confirmation link
```

## 5. Test It Out ✨

### Option A: Wait for 5AM AWST
The agent runs automatically at 5AM AWST daily.

### Option B: Manual Test
```bash
# Trigger immediately
aws lambda invoke \
    --function-name rss-news-aggregator \
    response.json

# Check response
cat response.json | jq .
```

### Option C: Local Test (Optional)
```bash
# Install test dependencies
pip install -r requirements.txt

# Run local test
python3 test-locally.py
```

## Common Commands

### View Today's News
```bash
# Manual trigger
aws lambda invoke --function-name rss-news-aggregator /tmp/resp.json && cat /tmp/resp.json | jq .top_stories
```

### Check Logs
```bash
# Last hour of logs
aws logs tail /aws/lambda/rss-news-aggregator --follow --since 1h

# Search for errors
aws logs filter-log-events \
    --log-group-name /aws/lambda/rss-news-aggregator \
    --filter-pattern "ERROR"
```

### Update Feeds
```bash
# Add a new feed
aws ssm put-parameter \
    --name /rss-news-agent/feeds \
    --value '[{"name":"New Feed","url":"https://feed-url.com"}]' \
    --overwrite
```

### Change Schedule
Edit `template.yaml` and redeploy:
```yaml
ScheduleExpression: cron(0 6 * * ? *)  # 6AM UTC instead
```

Then update the stack:
```bash
aws cloudformation deploy \
    --template-file template.yaml \
    --stack-name rss-news-aggregator \
    --capabilities CAPABILITY_NAMED_IAM
```

### View Stack Outputs
```bash
aws cloudformation describe-stacks \
    --stack-name rss-news-aggregator \
    --query 'Stacks[0].Outputs'
```

## Troubleshooting

### Deployment Failed
```bash
# Check for errors
aws cloudformation describe-stack-events \
    --stack-name rss-news-aggregator \
    --query 'StackEvents[0:5]'

# Check S3 bucket
aws s3 ls | grep rss-news-agent-layer
```

### No SNS Messages
```bash
# Verify subscription
aws sns list-subscriptions-by-topic \
    --topic-arn $(aws cloudformation describe-stacks \
        --stack-name rss-news-aggregator \
        --query 'Stacks[0].Outputs[0].OutputValue' \
        --output text)

# Check if confirmed
# → Look for "PendingConfirmation" status
```

### Lambda Errors
```bash
# View detailed logs
aws logs tail /aws/lambda/rss-news-aggregator --follow

# Test manually
aws lambda invoke \
    --function-name rss-news-aggregator \
    --log-type Tail \
    /tmp/out.json

# Check response for errors
cat /tmp/out.json
```

## Next Steps

1. **Read** [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed setup
2. **Configure** feeds via [OPERATIONS.md](./OPERATIONS.md)
3. **Monitor** using CloudWatch
4. **Customize** analysis and scheduling

## Cost

- **Typical monthly cost**: ~$0.71
- **Breakdown**: Lambda ($0.20), SNS ($0.01), Logs ($0.50)

## Support

- Check [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed instructions
- See [OPERATIONS.md](./OPERATIONS.md) for management
- Review [ARCHITECTURE.md](./ARCHITECTURE.md) for technical details

---

**Questions?** Review the documentation or check CloudWatch logs for clues.
