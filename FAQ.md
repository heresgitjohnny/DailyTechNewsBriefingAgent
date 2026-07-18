# Frequently Asked Questions

## General Questions

### What does this agent do?
The RSS News Aggregator automatically fetches top tech stories from RSS feeds daily, analyzes them using Claude AI to identify the most important ones, and sends you a curated digest via email.

### How often does it run?
Daily at 5AM AWST (Perth time = 9PM UTC). You can change the schedule via CloudFormation.

### Does it cost anything?
Minimal costs (~$0.71/month). Main expense is Anthropic API usage for Claude analysis.

### Can I use a different AI model?
Yes, but you'd need to modify the Lambda function. Currently uses Claude Sonnet.

### Can I add my own feeds?
Yes! Update the SSM Parameter `/rss-news-agent/feeds` with new feed URLs.

### Is my data secure?
Yes. No data is stored persistently. Feeds are public RSS, and analysis results are published to your SNS topic.

## Deployment Questions

### What are the prerequisites?
- AWS Account
- AWS CLI configured
- Python 3.12+
- Anthropic API key

### Can I deploy to multiple regions?
Yes, run the deployment script with different `AWS_REGION` values.

### How long does deployment take?
3-5 minutes typically.

### Can I use an existing SNS topic?
The template creates a new one, but you can modify the template to use an existing topic.

### What if deployment fails?
Check CloudFormation events for errors. See [DEPLOYMENT.md #Troubleshooting](./DEPLOYMENT.md#troubleshooting).

### Can I deploy without S3?
The S3 bucket is used only for Lambda layers. With small dependency sets, it could be eliminated.

### Do I need to create IAM roles manually?
No, CloudFormation creates them automatically with `--capabilities CAPABILITY_NAMED_IAM`.

## Configuration Questions

### How do I add a new feed?
```bash
aws ssm put-parameter --name /rss-news-agent/feeds \
    --value '[{"name":"New","url":"https://feed.url"}]' --overwrite
```

### How do I remove a feed?
Use the SSM parameter update commands in [CONFIG.md](./CONFIG.md#remove-a-feed).

### Can I filter stories by topic?
Not automatically, but you can customize the Claude analysis prompts in [CONFIG.md](./CONFIG.md#adjust-analysis-prompts).

### Can I change how many stories are reported?
Yes, edit the Lambda code to change "top 5-10" to whatever you want.

### How do I change the schedule?
Edit `template.yaml` and update the `ScheduleExpression` cron value.

### What time zones can I use?
Cron expressions use UTC. Convert your desired time to UTC and use that.

### Can I run it more than once a day?
Yes, create multiple EventBridge rules pointing to the same Lambda function.

### Can it run on-demand only?
Yes, create the stack without the EventBridge rule, then trigger manually via Lambda API.

## Feed Management Questions

### What feed formats are supported?
RSS 2.0, Atom, and most common feed formats via `feedparser` library.

### Why isn't a feed working?
- Feed URL might be wrong
- Feed might be down
- Feed might not have CORS enabled
- Feed might require authentication

Check logs: `aws logs tail /aws/lambda/rss-news-aggregator`

### Can I use feeds that require authentication?
The current implementation doesn't support authentication. You'd need to modify the code.

### How many feeds can I have?
Technically unlimited, but execution time increases. ~6-10 feeds = 40-60 seconds.

### What if a feed returns no stories?
The function gracefully skips it and processes others.

### How far back does it look for stories?
24 hours by default. Edit the Lambda code to change this.

### Can I deactivate a feed without removing it?
Yes, remove it from the JSON array. Or create a "disabled_feeds" section.

## Monitoring & Logs Questions

### Where are the logs?
CloudWatch: `/aws/lambda/rss-news-aggregator`

### How long are logs retained?
14 days by default. Change via `RetentionInDays` in template.yaml.

### How do I view logs?
```bash
aws logs tail /aws/lambda/rss-news-aggregator --follow
```

### What's a normal execution time?
20-60 seconds depending on feed responsiveness and Anthropic API latency.

### How do I know if it failed?
Check CloudWatch logs for ERROR messages, or set up a CloudWatch alarm.

### Can I export logs?
Yes, use CloudWatch Logs Insights or export to S3.

### How do I see what stories were selected?
View the SNS message - it contains the full JSON with selected stories.

## SNS & Email Questions

### Why didn't I get an email?
1. Confirm your SNS subscription (check email)
2. Check SNS topic exists
3. Check Lambda role has SNS permissions
4. Check email spam folder

### Can I get messages in a different format?
Yes, modify the SNS message format in the Lambda code.

### Can I send to multiple channels?
Yes, add multiple SNS subscriptions (email, SMS, HTTP, SQS, Lambda).

### How do I unsubscribe from emails?
Click the unsubscribe link in any SNS email, or remove the subscription in AWS console.

### Can I filter messages?
SNS supports message filtering attributes. Requires code modification.

### What if SNS publishing fails?
Lambda returns an error. Check Lambda logs for permission issues.

## Cost Questions

### Why is my bill higher than expected?
- Check Anthropic API usage (main cost)
- Each execution calls Claude twice
- Evaluate whether you need daily runs

### How can I reduce costs?
- Use a cheaper Claude model (Haiku)
- Reduce Lambda memory (256MB)
- Decrease feed count
- Run less frequently (weekly instead of daily)

### Can I get cost alerts?
Yes, set up AWS Budgets alerts.

### What's included in the cost?
- Lambda execution
- SNS messaging
- CloudWatch Logs
- Anthropic API calls (largest portion)

## Performance Questions

### How can I speed it up?
1. Increase Lambda memory (more vCPU)
2. Use a faster Claude model
3. Reduce feed count
4. Reduce story limit

### Why is it slow?
Likely waiting for:
- Slow RSS feeds to respond
- Anthropic API latency
- Network delays

### What's the max execution time?
300 seconds (5 minutes) currently. Increase `Timeout` in template.yaml if needed.

### Can I parallelize feed fetching?
Yes, but would require code changes to use async/await or ThreadPoolExecutor.

## Troubleshooting Questions

### The function times out
Increase timeout in Lambda configuration or reduce feed count.

### I get a "feeds not found" error
Verify SSM parameter `/rss-news-agent/feeds` exists and is valid JSON.

### Claude returns invalid JSON
Usually a timeout or API error. Check logs and retry.

### No stories are found
- Feeds might not have recent content
- 24-hour cutoff might filter everything
- Feeds might be down

### Permission denied errors
Lambda role lacks permissions. Check IAM role policies.

### S3 bucket already exists
Delete or use a different bucket name. Bucket names are globally unique.

### Stack creation fails
Check CloudFormation events for specific errors. See [DEPLOYMENT.md](./DEPLOYMENT.md#troubleshooting).

## Advanced Questions

### Can I add custom analysis?
Yes, modify the `analyze_stories_with_agent()` function in Lambda code.

### Can I store stories in a database?
Yes, add code to store results before publishing to SNS.

### Can I integrate with Slack?
Yes, use SNS → Lambda → Slack webhook.

### Can I use a different AI provider?
Yes, replace Anthropic client with your chosen provider (OpenAI, Bedrock, etc.).

### Can I run this on-premises?
No, it's AWS-native. Could be adapted to use Docker + AWS.

### Can I use X-Ray tracing?
Yes, add X-Ray configuration to the Lambda execution role.

### How do I set up disaster recovery?
Deploy to multiple regions and use Route53 health checks.

### Can I add authentication to the SNS topic?
SNS itself doesn't have auth, but you can add a Lambda processor before email delivery.

## Support Questions

### Where's the documentation?
- [INDEX.md](./INDEX.md) - Documentation index
- [QUICKSTART.md](./QUICKSTART.md) - Getting started
- [DEPLOYMENT.md](./DEPLOYMENT.md) - Deployment guide
- [OPERATIONS.md](./OPERATIONS.md) - Operations guide
- [CONFIG.md](./CONFIG.md) - Configuration reference
- [ARCHITECTURE.md](./ARCHITECTURE.md) - Technical details

### How do I report a bug?
Check existing logs and documentation first. Provide:
- CloudWatch logs excerpt
- Exact error message
- Steps to reproduce

### Can I request a feature?
Document what you need and why. Consider modifying the code yourself.

### Where can I get help?
1. Check this FAQ
2. Review documentation
3. Check CloudWatch logs
4. Search for similar issues

## Integration Questions

### Can I integrate with AWS services?
Yes, many options: S3, DynamoDB, SageMaker, QuickSight, etc.

### Can I integrate with third-party services?
Yes, use SNS → Lambda → third-party API.

### How do I send stories to Slack?
Create a Lambda function subscribed to SNS that formats and sends to Slack webhook.

### How do I store in a database?
Add code to Lambda to write to DynamoDB, RDS, or other database.

### Can I create a web dashboard?
Yes, store results in DynamoDB and build a web interface with API Gateway + Lambda.

---

**Still have questions?** Check the [INDEX.md](./INDEX.md) for all documentation, or review CloudWatch logs for specific error messages.
