# Operations Guide

## Daily Digest Format

The agent publishes JSON-formatted messages to SNS containing:

```json
{
  "summary": "Executive summary of the day's top tech news",
  "top_stories": [
    {
      "rank": 1,
      "title": "Story title",
      "source": "News source",
      "link": "https://link-to-story.com",
      "summary": "2-3 sentence summary",
      "significance": "Why this story matters"
    }
  ],
  "generated_at": "2024-01-15T21:00:00+00:00"
}
```

## Feed Management

### View Current Feeds

```bash
aws ssm get-parameter --name /rss-news-agent/feeds --query 'Parameter.Value' --output text | jq .
```

### Add a New Feed

```bash
# Get current feeds
CURRENT=$(aws ssm get-parameter --name /rss-news-agent/feeds --query 'Parameter.Value' --output text)

# Add new feed to the list and update
NEW_FEEDS=$(echo "$CURRENT" | jq '. += [{"name":"New Feed Name","url":"https://feed-url.com"}]')

aws ssm put-parameter \
    --name /rss-news-agent/feeds \
    --value "$NEW_FEEDS" \
    --overwrite
```

### Remove a Feed

```bash
# Get current feeds
CURRENT=$(aws ssm get-parameter --name /rss-news-agent/feeds --query 'Parameter.Value' --output text)

# Remove feed by name and update
NEW_FEEDS=$(echo "$CURRENT" | jq 'map(select(.name != "Feed Name To Remove"))')

aws ssm put-parameter \
    --name /rss-news-agent/feeds \
    --value "$NEW_FEEDS" \
    --overwrite
```

## Monitoring

### CloudWatch Dashboard

Create a dashboard to monitor the agent:

```bash
aws cloudwatch put-dashboard --dashboard-name rss-news-aggregator --dashboard-body '{
  "widgets": [
    {
      "type": "metric",
      "properties": {
        "metrics": [
          ["AWS/Lambda", "Invocations", {"stat": "Sum"}],
          ["AWS/Lambda", "Errors", {"stat": "Sum"}],
          ["AWS/Lambda", "Duration", {"stat": "Average"}]
        ],
        "period": 300,
        "stat": "Sum",
        "region": "us-east-1",
        "title": "RSS News Aggregator Lambda Metrics"
      }
    }
  ]
}'
```

### Check Execution History

```bash
# Get recent Lambda executions
aws lambda list-functions --query "Functions[?FunctionName=='rss-news-aggregator']"

# View recent invocations
aws logs describe-log-streams \
    --log-group-name /aws/lambda/rss-news-aggregator \
    --order-by LastEventTime \
    --descending
```

### Monitor SNS Publishing

```bash
# Check SNS topic activity
aws cloudwatch get-metric-statistics \
    --namespace AWS/SNS \
    --metric-name NumberOfMessagesPublished \
    --start-time $(date -u -d '7 days ago' +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 86400 \
    --statistics Sum
```

## Alerts and Notifications

### Create CloudWatch Alarm for Failed Executions

```bash
TOPIC_ARN=$(aws cloudformation describe-stacks \
    --stack-name rss-news-aggregator \
    --query 'Stacks[0].Outputs[?OutputKey==`NewsDigestTopicArn`].OutputValue' \
    --output text)

aws cloudwatch put-metric-alarm \
    --alarm-name rss-aggregator-failures \
    --alarm-description "Alert when RSS aggregator fails" \
    --metric-name Errors \
    --namespace AWS/Lambda \
    --statistic Sum \
    --period 86400 \
    --threshold 1 \
    --comparison-operator GreaterThanOrEqualToThreshold \
    --evaluation-periods 1 \
    --alarm-actions $TOPIC_ARN
```

### Create Alarm for High Duration

```bash
aws cloudwatch put-metric-alarm \
    --alarm-name rss-aggregator-slow \
    --alarm-description "Alert when RSS aggregator runs slowly" \
    --metric-name Duration \
    --namespace AWS/Lambda \
    --statistic Average \
    --period 300 \
    --threshold 30000 \
    --comparison-operator GreaterThanThreshold \
    --evaluation-periods 1
```

## Performance Tuning

### Adjust Lambda Configuration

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

### View Performance Metrics

```bash
# Check average execution time over last 7 days
aws cloudwatch get-metric-statistics \
    --namespace AWS/Lambda \
    --metric-name Duration \
    --start-time $(date -u -d '7 days ago' +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 86400 \
    --statistics Average,Maximum
```

## Scheduled Changes

### Temporarily Disable the Schedule

```bash
aws events disable-rule --name rss-news-agent-daily-5am-awst
```

### Re-enable the Schedule

```bash
aws events enable-rule --name rss-news-agent-daily-5am-awst
```

### Change Execution Time

```bash
aws events put-rule \
    --name rss-news-agent-daily-5am-awst \
    --schedule-expression "cron(0 6 * * ? *)" \
    --state ENABLED
```

## Logs and Debugging

### Export Logs for Analysis

```bash
# Export last 24 hours of logs
aws logs create-export-task \
    --log-group-name /aws/lambda/rss-news-aggregator \
    --from $(date -d '24 hours ago' +%s)000 \
    --to $(date +%s)000 \
    --destination my-bucket \
    --destination-prefix logs/rss-aggregator
```

### Search Logs for Errors

```bash
aws logs filter-log-events \
    --log-group-name /aws/lambda/rss-news-aggregator \
    --filter-pattern "ERROR"
```

### Real-time Log Monitoring

```bash
# Follow logs in real-time
aws logs tail /aws/lambda/rss-news-aggregator --follow --format short

# Filter for specific patterns
aws logs tail /aws/lambda/rss-news-aggregator --follow --filter-pattern "ERROR|WARN"
```

## Testing

### Invoke with Custom Payload

```bash
# Manual invocation
aws lambda invoke \
    --function-name rss-news-aggregator \
    --payload '{}' \
    response.json

# View response
cat response.json | jq .
```

### Test Individual Feeds

```bash
# Parse a specific feed directly
python3 << 'EOF'
import feedparser
from datetime import datetime, timedelta, timezone

feed_url = "https://www.itnews.com.au/RSS/rss.ashx"
parsed = feedparser.parse(feed_url)

cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
recent = [e for e in parsed.entries 
          if hasattr(e, 'published_parsed') 
          and datetime.fromtimestamp(e.published_parsed, tz=timezone.utc) >= cutoff]

print(f"Feed: {parsed.feed.title}")
print(f"Recent stories in last 24h: {len(recent)}")
for entry in recent[:3]:
    print(f"  - {entry.title}")
EOF
```

## Maintenance Tasks

### Weekly Review

1. Check CloudWatch logs for errors
2. Verify SNS messages are being received
3. Review feed quality (stories are relevant)
4. Check cost usage

### Monthly Review

1. Analyze story relevance and update feeds if needed
2. Review Lambda performance metrics
3. Update Anthropic API usage
4. Plan any configuration changes

### Quarterly Review

1. Update dependency versions
2. Review and optimize costs
3. Plan capacity adjustments
4. Update documentation
