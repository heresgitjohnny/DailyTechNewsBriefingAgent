# Project Manifest - RSS News Aggregator Agent

## Project Details
- **Name**: RSS News Aggregator Agent
- **Type**: AWS Serverless Application
- **Infrastructure**: CloudFormation
- **Language**: Python 3.12
- **AI Provider**: Anthropic (Claude)
- **Created**: 2024

## Complete File Structure

```
rss-news-aggregator/
│
├── 📄 Documentation (9 files)
│   ├── README.md                 - Project overview and features
│   ├── QUICKSTART.md            - 5-minute getting started guide ⭐
│   ├── DEPLOYMENT.md            - Comprehensive deployment instructions
│   ├── OPERATIONS.md            - Daily operations and management
│   ├── CONFIG.md                - Configuration and customization
│   ├── ARCHITECTURE.md          - Technical architecture and design
│   ├── INDEX.md                 - Documentation index and navigation
│   ├── FAQ.md                   - 50+ frequently asked questions
│   └── PROJECT_SUMMARY.md       - Project summary and deliverables
│
├── 🏗️ Infrastructure (1 file)
│   └── template.yaml            - AWS CloudFormation template
│
├── 🐍 Application Code (2 files)
│   ├── lambda_function.py       - Lambda function source code
│   └── test-locally.py          - Local testing script
│
├── 📦 Dependencies (1 file)
│   └── requirements.txt         - Python package requirements
│
├── �� Deployment Scripts (2 files)
│   ├── deploy.sh               - Linux/macOS deployment script
│   └── deploy.ps1              - Windows PowerShell script
│
└── 📋 Reference (1 file)
    └── MANIFEST.md             - This file
```

## Documentation Guide

### Start Here
1. **[README.md](./README.md)** - Understand what this project does
2. **[QUICKSTART.md](./QUICKSTART.md)** - Deploy in 5 minutes
3. **[INDEX.md](./INDEX.md)** - Find everything you need

### Detailed References
- **[DEPLOYMENT.md](./DEPLOYMENT.md)** - Full deployment walkthrough with troubleshooting
- **[OPERATIONS.md](./OPERATIONS.md)** - Manage feeds, monitor, and maintain
- **[CONFIG.md](./CONFIG.md)** - Customize every aspect
- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - Understand the technical design
- **[FAQ.md](./FAQ.md)** - Get answers to common questions

## Files by Purpose

### To Deploy
- `deploy.sh` or `deploy.ps1` - Run this
- `template.yaml` - What gets deployed
- `requirements.txt` - Dependencies

### To Understand
- `README.md` - Overview
- `ARCHITECTURE.md` - Technical details
- `DEPLOYMENT.md` - How it works

### To Use
- `QUICKSTART.md` - Get started
- `OPERATIONS.md` - Daily operations
- `CONFIG.md` - Make changes

### To Troubleshoot
- `DEPLOYMENT.md#Troubleshooting` - Common issues
- `FAQ.md` - Q&A pairs
- `test-locally.py` - Local validation

### To Learn
- `ARCHITECTURE.md` - Deep dive
- `PROJECT_SUMMARY.md` - Overview
- `lambda_function.py` - Source code

## File Formats and Sizes

| File | Type | Size | Purpose |
|------|------|------|---------|
| README.md | Markdown | ~3 KB | Project overview |
| QUICKSTART.md | Markdown | ~4 KB | 5-minute setup |
| DEPLOYMENT.md | Markdown | ~8 KB | Detailed deployment |
| OPERATIONS.md | Markdown | ~9 KB | Management guide |
| CONFIG.md | Markdown | ~10 KB | Configuration reference |
| ARCHITECTURE.md | Markdown | ~12 KB | Technical design |
| INDEX.md | Markdown | ~7 KB | Navigation hub |
| FAQ.md | Markdown | ~10 KB | Q&A reference |
| PROJECT_SUMMARY.md | Markdown | ~6 KB | Project summary |
| template.yaml | YAML | ~4 KB | CloudFormation |
| lambda_function.py | Python | ~8 KB | Reference code |
| test-locally.py | Python | ~8 KB | Test script |
| requirements.txt | Text | ~0.2 KB | Dependencies |
| deploy.sh | Shell | ~3 KB | Deployment script |
| deploy.ps1 | PowerShell | ~4 KB | Deployment script |

**Total Documentation**: ~2000+ lines
**Total Code**: ~600 lines
**Total**: ~2700+ lines

## Technologies Stack

### AWS Services
- Lambda (serverless compute)
- EventBridge (scheduling)
- SNS (messaging)
- SSM Parameter Store (configuration)
- CloudWatch (logging)
- CloudFormation (infrastructure-as-code)
- IAM (identity and access management)
- S3 (lambda layer storage)

### External Services
- Anthropic Claude API (AI analysis)

### Programming Languages
- Python 3.12 (Lambda function)
- Shell/Bash (deployment)
- PowerShell (deployment)
- YAML (CloudFormation)

### Libraries
- feedparser (RSS parsing)
- anthropic (Claude API client)
- boto3 (AWS SDK)

## Quick Reference Commands

```bash
# Deploy the stack
./deploy.sh

# Manual trigger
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

## Architecture Components

1. **EventBridge** → Triggers daily
2. **Lambda** → Fetches, analyzes, publishes
3. **SSM Parameter Store** → Feed configuration
4. **SNS** → Email delivery
5. **CloudWatch** → Logging
6. **CloudFormation** → Infrastructure management
7. **S3** → Lambda layer storage

## Key Features

✨ **Intelligent Analysis**
- Claude multi-turn conversation
- Automated story ranking
- Executive summaries

📰 **Multiple Sources**
- 6 pre-configured RSS feeds
- Easily extensible
- Graceful error handling

🔧 **Fully Configurable**
- Feeds via SSM
- Schedule via EventBridge
- Lambda sizing adjustable

⏰ **Automated**
- Daily at 5AM AWST
- Manual trigger capability
- Error notifications

📧 **Email Delivery**
- SNS subscriptions
- JSON formatted output
- Easy integration

## Initial RSS Feeds

1. IT News Australia
2. AWS New Features
3. Anthropic News
4. OpenAI News
5. TechCrunch AI News
6. Hacker News

## Estimated Costs

| Component | Monthly Cost |
|-----------|--------------|
| Lambda | $0.20 |
| SNS | $0.01 |
| CloudWatch Logs | $0.50 |
| S3 | Minimal |
| EventBridge | Free |
| **Total AWS** | **~$0.71** |

*Plus variable Anthropic API costs based on usage*

## Deployment Summary

**Prerequisites**: AWS Account, AWS CLI, Python 3.12, Anthropic API key

**Time**: 5 minutes

**Steps**:
1. Set environment variables
2. Run deploy.sh
3. Confirm SNS subscription
4. Done!

## Documentation Quality

✅ **Complete** - Covers all aspects from setup to advanced topics
✅ **Practical** - Includes real examples and commands
✅ **Well-Organized** - Easy navigation and cross-references
✅ **Beginner-Friendly** - QUICKSTART guide for immediate use
✅ **Advanced** - ARCHITECTURE guide for deep understanding
✅ **Comprehensive** - FAQ with 50+ Q&A pairs
✅ **Maintained** - Version tracking and update dates

## Getting Started Path

```
START HERE
    ↓
README.md (understand the project)
    ↓
QUICKSTART.md (deploy in 5 minutes)
    ↓
OPERATIONS.md (manage after deployment)
    ↓
CONFIG.md (customize as needed)
    ↓
ARCHITECTURE.md (deep dive optional)
```

## Support Resources

- **Quick Help**: QUICKSTART.md
- **How To**: INDEX.md ("I want to...")
- **Questions**: FAQ.md
- **Errors**: DEPLOYMENT.md Troubleshooting
- **Technical**: ARCHITECTURE.md
- **Management**: OPERATIONS.md

## Project Status

✅ **Production Ready**
- Complete error handling
- Comprehensive logging
- Security best practices
- Cost optimized
- Fully documented
- Ready to deploy

## Next Steps

1. Read [README.md](./README.md)
2. Follow [QUICKSTART.md](./QUICKSTART.md)
3. Deploy using `./deploy.sh`
4. Reference [OPERATIONS.md](./OPERATIONS.md) for daily management

---

**Version**: 1.0
**Created**: 2024
**Status**: Production Ready
**License**: As specified in project

See [INDEX.md](./INDEX.md) for complete navigation.
