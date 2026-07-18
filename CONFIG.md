# Configuration Guide

Customize the RSS News Aggregator to fit your needs.

## Feed Management

### Current Feed Configuration

The feeds are stored in SSM Parameter Store as JSON:

```bash
# View current feeds
aws ssm get-parameter \
    --name /rss-news-agent/feeds \
    --query 'Parameter.Value' \
    --output text | jq .
```

### Add a Feed

```bash
# Get current configuration
CURRENT=$(aws ssm get-parameter \
    --name /rss-news-agent/feeds \
    --query 'Parameter.Value' \
    --output text)

# Add new feed
NEW_FEEDS=$(echo "$CURRENT" | jq \
    '. += [{"name":"Your Feed Name","url":"https://feed-url.com"}]')

# Update parameter
aws ssm put-parameter \
    --name /rss-news-agent/feeds \
    --value "$NEW_FEEDS" \
    --overwrite
```

### Remove a Feed

```bash
# Get current configuration
CURRENT=$(aws ssm get-parameter \
    --name /rss-news-agent/feeds \
    --query 'Parameter.Value' \
    --output text)

# Remove feed by name
UPDATED=$(echo "$CURRENT" | jq \
    'map(select(.name != "Feed Name To Remove"))')

# Update parameter
aws ssm put-parameter \
    --name /rss-news-agent/feeds \
    --value "$UPDATED" \
    --overwrite
```

### Replace All Feeds

```bash
aws ssm put-parameter \
    --name /rss-news-agent/feeds \
    --value '[
        {"name":"Feed 1","url":"https://feed1.com"},
        {"name":"Feed 2","url":"https://feed2.com"}
    ]' \
    --overwrite
```

## Schedule Configuration

### Change Execution Time

Edit `template.yaml` and update the cron expression:

```yaml
DailyScheduleRule:
  Type: AWS::Events::Rule
  Properties:
    ScheduleExpression: cron(0 21 * * ? *)  # Change this line
```

**Cron Format**: `cron(minute hour day month day-of-week year)`

**Common Times**:
- `cron(0 21 * * ? *)` = 9PM UTC = 5AM AWST (Perth)
- `cron(0 6 * * ? *)` = 6AM UTC = 2PM AWST
- `cron(30 14 * * ? *)` = 2:30PM UTC = 10:30PM AWST
- `cron(0 0 * * ? *)` = Midnight UTC = 8AM AWST
- `cron(0 8 * * MON-FRI ? *)` = 8AM UTC, weekdays only

**Time Zone Reference**:
- AWST = UTC+8 (Perth, Western Australia)
- AEST = UTC+10 (Eastern Australia)
- UTC = Coordinated Universal Time

### Deploy Schedule Change

```bash
aws cloudformation deploy \
    --template-file template.yaml \
    --stack-name rss-news-aggregator \
    --capabilities CAPABILITY_NAMED_IAM \
    --no-fail-on-empty-changeset
```

### Temporarily Disable

```bash
# Disable
aws events disable-rule --name rss-news-agent-daily-5am-awst

# Re-enable
aws events enable-rule --name rss-news-agent-daily-5am-awst
```

## Lambda Configuration

### Adjust Memory and Timeout

Edit `template.yaml`:

```yaml
RssNewsAgentFunction:
  Properties:
    MemorySize: 512        # 128-10240 MB
    Timeout: 300           # Seconds (max 900)
```

Or update via CLI:

```bash
# Increase memory for faster execution
aws lambda update-function-configuration \
    --function-name rss-news-aggregator \
    --memory-size 1024 \
    --timeout 600

# Decrease memory to reduce costs
aws lambda update-function-configuration \
    --function-name rss-news-aggregator \
    --memory-size 256 \
    --timeout 300
```

**Memory Impact**:
- 256 MB: Cheapest, slower
- 512 MB: Default, balanced
- 1024 MB+: Faster, higher cost

**Timeout Impact**:
- 60s: Risky with slow feeds
- 300s: Default, safe
- 600s+: For large feed lists

## Claude Configuration

### Change Model

Edit the Lambda function environment or `template.yaml`:

```python
# Current model
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    ...
)

# Options:
# - claude-3-opus-20250219    # Most capable (slower, expensive)
# - claude-3-sonnet-20250219  # Recommended (balanced)
# - claude-3-5-sonnet-20241022  # Fast, cost-effective (current)
# - claude-3-haiku-20250307   # Fastest, cheapest
```

To update, edit the Lambda function code and redeploy.

### Adjust Analysis Prompts

The system prompts for Claude are embedded in the Lambda function:

```python
# Turn 1 system prompt
system="You are an expert tech news analyst. Your job is to identify and summarize the most important tech and AI news stories. Be concise and focus on stories with significant impact or novelty."

# Turn 2 system prompt
system="You are an expert tech news analyst. Return ONLY valid JSON, no markdown or additional text."
```

To customize:
1. Edit `lambda_function.py`
2. Modify the system prompts
3. Redeploy the function

### Adjust Story Count

In the Lambda code, change the analysis prompt:

```python
# Current: "top 5-10 most important stories"
# Options: "top 3", "top 20", etc.

# Turn 1 user message
user_message = f"""...
Please:
1. Identify the top 5-10 most important stories  # Change this number
...
```

## SNS Configuration

### Add More Subscribers

```bash
# Get topic ARN
TOPIC_ARN=$(aws cloudformation describe-stacks \
    --stack-name rss-news-aggregator \
    --query 'Stacks[0].Outputs[0].OutputValue' \
    --output text)

# Subscribe another email
aws sns subscribe \
    --topic-arn $TOPIC_ARN \
    --protocol email \
    --notification-endpoint another-email@example.com
```

### Add Different Subscription Types

```bash
# SMS notification
aws sns subscribe \
    --topic-arn $TOPIC_ARN \
    --protocol sms \
    --notification-endpoint +61412345678

# HTTP webhook
aws sns subscribe \
    --topic-arn $TOPIC_ARN \
    --protocol https \
    --notification-endpoint https://example.com/webhook

# SQS queue
aws sns subscribe \
    --topic-arn $TOPIC_ARN \
    --protocol sqs \
    --notification-endpoint arn:aws:sqs:region:account:queue-name

# Lambda function
aws sns subscribe \
    --topic-arn $TOPIC_ARN \
    --protocol lambda \
    --notification-endpoint arn:aws:lambda:region:account:function:name
```

### Configure Message Attributes

SNS messages include a JSON payload with story data. Subscribers can filter based on:
- Message size
- Content
- Source

## CloudWatch Configuration

### Adjust Log Retention

Edit `template.yaml`:

```yaml
LambdaLogGroup:
  Properties:
    LogGroupName: !Sub '/aws/lambda/${RssNewsAgentFunction}'
    RetentionInDays: 14  # Change this: 1-3653 days
```

Or via CLI:

```bash
aws logs put-retention-policy \
    --log-group-name /aws/lambda/rss-news-aggregator \
    --retention-in-days 7  # 1, 3, 5, 7, 14, 30, 60, 90, 120, 150, 180, 365, 400, 545, 731, 1827, 3653
```

### Create Custom Metrics

```bash
# Publish custom metric
aws cloudwatch put-metric-data \
    --namespace RssNewsAggregator \
    --metric-name StoriesProcessed \
    --value 42
```

## API Key Rotation

### Update Anthropic API Key

```bash
# Generate new key in Anthropic console

# Update Lambda environment variable
aws lambda update-function-configuration \
    --function-name rss-news-aggregator \
    --environment Variables={
        SNS_TOPIC_ARN=$(aws cloudformation describe-stacks \
            --stack-name rss-news-aggregator \
            --query 'Stacks[0].Outputs[0].OutputValue' \
            --output text),
        ANTHROPIC_API_KEY=new-key-here
    }
```

Or update via CloudFormation:

```bash
aws cloudformation deploy \
    --template-file template.yaml \
    --stack-name rss-news-aggregator \
    --parameter-overrides \
        AnthropicApiKey=new-key-here \
        NotificationEmail=your@email.com \
    --capabilities CAPABILITY_NAMED_IAM
```

## Performance Tuning

### Reduce Execution Time

1. **Decrease feed count**: Fewer feeds = faster processing
2. **Increase memory**: More vCPU = parallel processing
3. **Change model**: Use faster Claude model
4. **Reduce story limit**: Fewer stories to analyze

### Monitor Performance

```bash
# Get average execution time
aws cloudwatch get-metric-statistics \
    --namespace AWS/Lambda \
    --metric-name Duration \
    --start-time $(date -u -d '7 days ago' +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 86400 \
    --statistics Average,Maximum,Minimum
```

## Cost Optimization

### Reduce Costs

1. **Use cheaper model**: Switch to Claude Haiku
2. **Decrease memory**: 256 MB instead of 512 MB
3. **Fewer feeds**: Reduce data processing
4. **Longer retention**: CloudWatch logs are the main cost
5. **Regional choice**: Some regions are cheaper

### Estimated Costs by Configuration

| Config | Memory | Model | Feeds | Monthly Cost |
|--------|--------|-------|-------|--------------|
| Min    | 256MB  | Haiku | 3     | ~$0.40       |
| Default| 512MB  | Sonnet| 6     | ~$0.71       |
| High   | 1GB    | Opus  | 12    | ~$1.50+      |

## Backup and Recovery

### Backup Configuration

```bash
# Export current feeds
aws ssm get-parameter \
    --name /rss-news-agent/feeds \
    --query 'Parameter.Value' \
    > feeds-backup.json

# Export entire stack
aws cloudformation get-template \
    --stack-name rss-news-aggregator \
    > stack-backup.yaml
```

### Restore Configuration

```bash
# Restore feeds
FEEDS=$(cat feeds-backup.json)
aws ssm put-parameter \
    --name /rss-news-agent/feeds \
    --value "$FEEDS" \
    --overwrite
```

## Advanced Configuration

### Custom Analysis Logic

For advanced customization, modify the `analyze_stories_with_agent()` function in the Lambda code to:
- Add additional analysis passes
- Implement custom ranking algorithms
- Add filtering logic
- Customize output format

### Multi-Region Deployment

Deploy the same configuration in multiple regions for redundancy:

```bash
# Deploy to additional region
export AWS_REGION="eu-west-1"
./deploy.sh
```

Each region will have independent resources and feeds.

## Support

For configuration issues:
1. Check [OPERATIONS.md](./OPERATIONS.md) for management tasks
2. Review [DEPLOYMENT.md](./DEPLOYMENT.md) for setup issues
3. Check CloudWatch logs for runtime errors
