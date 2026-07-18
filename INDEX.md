# RSS News Aggregator - Complete Documentation Index

Welcome! This is your guide to the RSS News Aggregator Agent - a CloudFormation-based AWS application that uses Claude AI to curate tech news daily.

## 📖 Documentation Overview

### Getting Started
- **[QUICKSTART.md](./QUICKSTART.md)** ⭐ START HERE
  - 5-minute setup guide
  - Basic commands
  - Verification steps

### Detailed Guides
- **[DEPLOYMENT.md](./DEPLOYMENT.md)** - Comprehensive deployment instructions
  - Prerequisites and setup
  - Step-by-step deployment
  - Troubleshooting
  - Cost estimation

- **[OPERATIONS.md](./OPERATIONS.md)** - Daily operations and management
  - Feed management
  - Monitoring and alerts
  - Performance tuning
  - Maintenance tasks

- **[CONFIG.md](./CONFIG.md)** - Customization reference
  - Feed configuration
  - Schedule changes
  - Lambda tuning
  - Cost optimization

- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - Technical deep dive
  - System design
  - Component details
  - Data flow
  - Performance characteristics

### Reference Files
- **[README.md](./README.md)** - Project overview
- **[INDEX.md](./INDEX.md)** - This file

## 🚀 Quick Start (30 seconds)

```bash
# 1. Set environment variables
export ANTHROPIC_API_KEY="your-key"
export NOTIFICATION_EMAIL="your@email.com"

# 2. Deploy
chmod +x deploy.sh && ./deploy.sh

# 3. Confirm email subscription
# Check your inbox for AWS SNS confirmation

# 4. Done! Runs automatically at 5AM AWST daily
```

## 📋 By Task

### I want to...

#### Deploy the application
→ Start with [QUICKSTART.md](./QUICKSTART.md), then [DEPLOYMENT.md](./DEPLOYMENT.md)

#### Change RSS feeds
→ [CONFIG.md - Feed Management](./CONFIG.md#feed-management)

#### Adjust the schedule
→ [CONFIG.md - Schedule Configuration](./CONFIG.md#schedule-configuration)

#### View logs and monitor
→ [OPERATIONS.md - Monitoring](./OPERATIONS.md#monitoring)

#### Understand how it works
→ [ARCHITECTURE.md](./ARCHITECTURE.md)

#### Troubleshoot an issue
→ [DEPLOYMENT.md - Troubleshooting](./DEPLOYMENT.md#troubleshooting)

#### Optimize costs
→ [CONFIG.md - Cost Optimization](./CONFIG.md#cost-optimization)

#### Test locally
→ Run `python3 test-locally.py` (requires Anthropic API key)

#### Clean up resources
→ [DEPLOYMENT.md - Cleanup](./DEPLOYMENT.md#cleanup)

## 🗂️ File Structure

```
rss-news-aggregator/
├── README.md                 # Project overview
├── QUICKSTART.md            # 5-minute setup (START HERE)
├── DEPLOYMENT.md            # Detailed deployment guide
├── OPERATIONS.md            # Operations and management
├── CONFIG.md                # Configuration reference
├── ARCHITECTURE.md          # Technical design
├── INDEX.md                 # This file
│
├── template.yaml            # CloudFormation template
├── lambda_function.py       # Lambda source (for reference)
├── requirements.txt         # Python dependencies
│
├── deploy.sh               # Linux/macOS deployment script
├── deploy.ps1              # Windows deployment script
└── test-locally.py         # Local testing script
```

## 🔑 Key Components

### CloudFormation Stack
- **Lambda Function**: Runs the agent (Python 3.12)
- **EventBridge Rule**: Schedules daily at 5AM AWST
- **SNS Topic**: Publishes results
- **SSM Parameter**: Stores feed configuration
- **IAM Roles**: Permissions for all components
- **CloudWatch Logs**: Monitoring and debugging

### Supported RSS Feeds (Default)
1. IT News Australia
2. AWS New Features
3. Anthropic News
4. OpenAI News
5. TechCrunch AI News
6. Hacker News

(Easily add or remove feeds via SSM Parameter Store)

## 📊 Architecture

```
EventBridge (Daily 5AM AWST)
    ↓
Lambda Function
    ├─ Fetch RSS feeds
    ├─ Filter recent stories
    ├─ Analyze with Claude
    └─ Publish to SNS
         ↓
    Email Subscribers
```

## 💰 Costs

**Estimated monthly cost: ~$0.71**
- Lambda: $0.20
- SNS: $0.01
- CloudWatch Logs: $0.50

## 🛠️ Common Commands

```bash
# Deploy
./deploy.sh

# Trigger manually
aws lambda invoke --function-name rss-news-aggregator response.json

# View logs
aws logs tail /aws/lambda/rss-news-aggregator --follow

# Update feeds
aws ssm put-parameter --name /rss-news-agent/feeds --value '[...]' --overwrite

# Check status
aws cloudformation describe-stacks --stack-name rss-news-aggregator

# Delete stack
aws cloudformation delete-stack --stack-name rss-news-aggregator
```

## ✅ Verification Checklist

After deployment, verify:
- [ ] CloudFormation stack created successfully
- [ ] Lambda function exists
- [ ] EventBridge rule is enabled
- [ ] SNS topic created
- [ ] Email subscription confirmed
- [ ] Manual test runs successfully
- [ ] CloudWatch logs show execution

See [QUICKSTART.md](./QUICKSTART.md#4-verify-deployment-1-min) for detailed verification.

## 🐛 Troubleshooting Quick Links

| Problem | Solution |
|---------|----------|
| Deployment failed | [DEPLOYMENT.md #Troubleshooting](./DEPLOYMENT.md#troubleshooting) |
| No SNS messages | [DEPLOYMENT.md #No SNS Messages Received](./DEPLOYMENT.md#no-sns-messages-received) |
| Lambda errors | [DEPLOYMENT.md #Lambda Function Fails](./DEPLOYMENT.md#lambda-function-fails) |
| API key issues | [DEPLOYMENT.md #API Key Issues](./DEPLOYMENT.md#api-key-issues) |
| Performance issues | [CONFIG.md #Performance Tuning](./CONFIG.md#performance-tuning) |

## 📞 Need Help?

1. **Check the docs**: Browse the documentation index above
2. **Review logs**: CloudWatch logs often contain the answer
3. **Test locally**: Run `python3 test-locally.py` to isolate issues
4. **Manual trigger**: Use `aws lambda invoke` to test the function
5. **Verify configuration**: Check SSM parameters and Lambda environment variables

## 🔄 Workflow Examples

### First Time Setup
1. Read [QUICKSTART.md](./QUICKSTART.md)
2. Run `./deploy.sh`
3. Confirm email subscription
4. Wait for 5AM AWST or manually trigger

### Add a New Feed
1. Get current feeds: `aws ssm get-parameter --name /rss-news-agent/feeds`
2. Add new feed to the list
3. Update: `aws ssm put-parameter --name /rss-news-agent/feeds --value '[...]' --overwrite`
4. Next run includes new feed

### Change Schedule
1. Edit `template.yaml` ScheduleExpression
2. Redeploy: `aws cloudformation deploy --template-file template.yaml ...`
3. New schedule takes effect

### Monitor Performance
1. View metrics: `aws cloudwatch get-metric-statistics ...`
2. Check logs: `aws logs tail /aws/lambda/rss-news-aggregator --follow`
3. Optimize: Adjust memory, timeout, or feeds

## 📚 Learning Resources

- **AWS Lambda**: https://docs.aws.amazon.com/lambda/
- **EventBridge**: https://docs.aws.amazon.com/eventbridge/
- **SNS**: https://docs.aws.amazon.com/sns/
- **CloudFormation**: https://docs.aws.amazon.com/cloudformation/
- **Anthropic API**: https://docs.anthropic.com/

## 🔐 Security

- Anthropic API key stored securely in Lambda environment
- AWS credentials handled via IAM roles (no keys stored)
- Least-privilege permissions for all components
- SSL/TLS for all network communications
- CloudWatch logs with 14-day retention

See [ARCHITECTURE.md #Security Considerations](./ARCHITECTURE.md#security-considerations) for details.

## 📈 Next Steps

1. **Deploy**: Follow [QUICKSTART.md](./QUICKSTART.md)
2. **Configure**: Customize feeds in [CONFIG.md](./CONFIG.md)
3. **Monitor**: Set up alerts in [OPERATIONS.md](./OPERATIONS.md#alerts-and-notifications)
4. **Optimize**: Tune performance in [CONFIG.md](./CONFIG.md#performance-tuning)
5. **Learn**: Deep dive in [ARCHITECTURE.md](./ARCHITECTURE.md)

---

**Ready to get started?** → Begin with [QUICKSTART.md](./QUICKSTART.md)

Last updated: 2024
