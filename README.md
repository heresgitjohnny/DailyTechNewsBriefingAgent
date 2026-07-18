# RSS News Aggregator Agent

An AWS-based agent powered by Claude's Anthropic API that autonomously scrapes RSS feeds for top tech and AI stories from the past 24 hours and publishes a curated digest to SNS. Built with CloudFormation for easy deployment and management.

## Features

✨ **Intelligent Analysis**
- Uses Claude to analyze and rank stories by significance and impact
- Multi-turn conversation for refined analysis and formatting
- Intelligent summary generation

📰 **Multiple Data Sources**
- Scrapes 6 pre-configured RSS feeds (easily extendable)
- Filters stories from the past 24 hours only
- Graceful handling of feed errors

🔧 **Fully Configurable**
- Feed list stored in SSM Parameter Store (easy updates)
- Scheduling via EventBridge (easily adjustable)
- Lambda memory and timeout configurable

⏰ **Automated Scheduling**
- Runs daily at 5AM AWST (Perth time) = 9PM UTC
- Configured via EventBridge rules
- Can be manually triggered on-demand

📧 **SNS Notifications**
- Publishes structured JSON summaries
- Email subscriptions with confirmation
- Easy integration with other AWS services

## Initial RSS Feeds

1. **IT News Australia** - Australian tech news
2. **AWS New Features** - Latest AWS announcements
3. **Anthropic News** - AI and Anthropic updates
4. **OpenAI News** - OpenAI announcements
5. **TechCrunch AI News** - AI-focused tech coverage
6. **Hacker News** - Tech community curated news

## Architecture

```
EventBridge (5AM AWST Daily)
    ↓
Lambda (python3.12)
    ├─→ Fetch RSS Feeds (via feedparser)
    ├─→ Filter recent stories (last 24h)
    ├─→ Analyze with Claude (multi-turn conversation)
    └─→ Publish to SNS Topic
         ↓
    Email Notifications (via SNS subscription)
    
Configuration: SSM Parameter Store (/rss-news-agent/feeds)
```

## Quick Start

### Prerequisites

- AWS Account
- AWS CLI configured
- Python 3.12+
- Anthropic API key

### Deploy

```bash
# Set required environment variables
export ANTHROPIC_API_KEY="your-api-key"
export NOTIFICATION_EMAIL="your@email.com"

# Run deployment
chmod +x deploy.sh
./deploy.sh
```

Or on Windows:
```powershell
$env:ANTHROPIC_API_KEY = "your-api-key"
$env:NOTIFICATION_EMAIL = "your@email.com"
.\deploy.ps1
```

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed instructions.

## Usage

### Receive Daily Digest

1. Deploy the stack
2. Confirm SNS subscription in your email
3. Receive daily digests at 5AM AWST

### Manually Trigger

```bash
aws lambda invoke --function-name rss-news-aggregator response.json
cat response.json | jq
```

### Update RSS Feeds

```bash
aws ssm put-parameter \
    --name /rss-news-agent/feeds \
    --value '[{"name":"New Feed","url":"https://..."}]' \
    --overwrite
```

### View Logs

```bash
aws logs tail /aws/lambda/rss-news-aggregator --follow
```

## Output Format

The agent publishes JSON messages to SNS:

```json
{
  "summary": "Today's top stories include major AWS announcements...",
  "top_stories": [
    {
      "rank": 1,
      "title": "Story Title",
      "source": "News Source",
      "link": "https://link-to-story.com",
      "summary": "2-3 sentence summary of the story",
      "significance": "Why this story matters in the tech landscape"
    }
  ],
  "generated_at": "2024-01-15T21:00:00+00:00"
}
```

## Cost

Estimated monthly cost: **~$0.71**
- Lambda: $0.20 (1 invocation/day)
- SNS: $0.01
- CloudWatch Logs: $0.50
- EventBridge: Free (first 100 rules)
- S3: Minimal

## Configuration

- **Schedule**: Edit `template.yaml` EventBridge rule
- **Memory**: Adjust Lambda memory size (256MB default)
- **Timeout**: Increase if processing takes longer (300s default)
- **Feeds**: Update via SSM Parameter Store

See [DEPLOYMENT.md](./DEPLOYMENT.md) and [OPERATIONS.md](./OPERATIONS.md) for detailed configuration.

## File Structure

```
.
├── README.md                 # This file
├── DEPLOYMENT.md            # Deployment instructions
├── OPERATIONS.md            # Operations and management
├── template.yaml            # CloudFormation template
├── lambda_function.py       # Lambda source code (reference)
├── requirements.txt         # Python dependencies
├── deploy.sh               # Linux/macOS deployment script
└── deploy.ps1              # Windows deployment script
```

## Troubleshooting

### No stories received
- Check SNS subscription is confirmed
- Verify feeds are available
- Check CloudWatch logs

### API errors
- Verify Anthropic API key is valid
- Check API rate limits
- Review logs for specific errors

See [OPERATIONS.md](./OPERATIONS.md#troubleshooting) for more details.

## Stack Outputs

After deployment, CloudFormation provides:
- `NewsDigestTopicArn`: SNS topic for digest messages
- `LambdaFunctionArn`: Lambda function ARN
- `RssFeedsParameterName`: SSM parameter for feed configuration
- `EventBridgeRuleArn`: EventBridge scheduling rule

## Cleanup

```bash
aws cloudformation delete-stack --stack-name rss-news-aggregator
```

## Next Steps

1. [Deploy the stack](./DEPLOYMENT.md)
2. [Configure feeds and scheduling](./OPERATIONS.md)
3. [Monitor and manage the agent](./OPERATIONS.md#monitoring)

## License

This project is provided as-is. See LICENSE for details.
