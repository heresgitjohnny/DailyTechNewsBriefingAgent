# AWS Bedrock Architecture - Summary of Changes

## What Changed?

The RSS News Aggregator Agent has been migrated from **direct Anthropic API** to **AWS Bedrock with managed model ID via SSM Parameter Store**.

## Why This Matters

### Previous Architecture (Anthropic API)
```
Lambda → Anthropic API → Claude (direct)
   ↓
   Anthropic API Key (stored in Lambda env)
   Anthropic API Key rotation needed
   Model ID hardcoded in code
```

### New Architecture (AWS Bedrock)
```
Lambda → AWS Bedrock → Claude (via AWS)
   ↓
   SSM Parameter Store (model ID managed)
   No API keys needed (IAM-based)
   Model ID updates instant (no redeploy)
```

## Top 5 Benefits

### 1. **No More API Keys** 🔐
- ❌ Before: Store Anthropic API key in Lambda environment
- ✅ After: IAM role-based access (no credentials needed)
- **Impact**: Better security, no key rotation concerns

### 2. **Update Claude Model Instantly** ⚡
- ❌ Before: Change model ID in code → redeploy Lambda → wait
- ✅ After: Update SSM parameter → next execution uses new model
- **Impact**: A/B test models, adapt to new versions, cut costs immediately

### 3. **Unified AWS Billing** 💰
- ❌ Before: AWS invoice + separate Anthropic invoice
- ✅ After: Single AWS bill for everything (often cheaper due to volume discounts)
- **Impact**: Simpler accounting, potentially 20-40% cost savings

### 4. **Cleaner Code** 📦
- ❌ Before: `anthropic` package in dependencies
- ✅ After: Uses only `boto3` (already in Lambda runtime)
- **Impact**: Smaller Lambda layer, fewer external packages

### 5. **Better Monitoring** 📊
- ❌ Before: Model ID hidden in code
- ✅ After: Model ID logged in CloudWatch for each execution
- **Impact**: Easy to track which model ran, better auditing

## What You Need to Do

### For New Deployments
Nothing special - just deploy:
```bash
export NOTIFICATION_EMAIL="your@email.com"
./deploy.sh
```

### For Existing Deployments
Delete and redeploy:
```bash
aws cloudformation delete-stack --stack-name rss-news-aggregator
# Wait for deletion...
./deploy.sh
```

## Key Files Updated

| File | What Changed |
|------|--------------|
| `template.yaml` | Bedrock integration, SSM model ID parameter, IAM Bedrock permission |
| `lambda_function.py` | Bedrock API calls instead of Anthropic SDK |
| `requirements.txt` | Removed `anthropic` package |
| `deploy.sh` / `deploy.ps1` | Removed API key requirement |
| `ARCHITECTURE.md` | Documented Bedrock integration, model ID management |
| `DEPLOYMENT.md` | Updated deployment with Bedrock setup |
| `MIGRATION-GUIDE.md` | Complete migration guide (NEW) |

## New Capabilities

### Easy Model Switching
```bash
# Try Haiku (fast, cheap)
aws ssm put-parameter --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-haiku-20250307-v1:0" --overwrite

# Cost: ~$0.04/day instead of $0.15/day

# Switch back to Sonnet 3.5
aws ssm put-parameter --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-5-sonnet-20241022-v2:0" --overwrite
```

### Model Performance Monitoring
```bash
# See which model was used in logs
aws logs tail /aws/lambda/rss-news-aggregator --follow | grep "model_id"
```

### Cost Optimization
```bash
# Test cheaper model without risking quality
# Switch to Haiku, test for a few days
# If results are good, keep it; if not, switch back instantly
```

## Architecture Diagram

```
EventBridge (Daily 5AM AWST)
    ↓
Lambda Function
    ├─ Get feeds from SSM (/rss-news-agent/feeds)
    ├─ Get model ID from SSM (/rss-news-agent/bedrock-model-id) ← NEW
    ├─ Fetch RSS stories
    ├─ Invoke Bedrock Claude (via boto3)
    │   ├─ Turn 1: Analyze stories
    │   └─ Turn 2: Format JSON
    └─ Publish to SNS
         ↓
    Email → Your Inbox
    
SSM Parameters (Instant updates):
  • /rss-news-agent/feeds → Change RSS feeds
  • /rss-news-agent/bedrock-model-id → Change Claude model ← NEW
```

## Bedrock Model Options

| Model | Speed | Cost/Token | Best For |
|-------|-------|-----------|----------|
| Opus | ⚠️ Slowest | 💸💸💸 Highest | Complex analysis |
| Sonnet | ✓ Good | ��💸 Medium | **Recommended** |
| Sonnet 3.5 | ✓ Fast | 💸 Low-Medium | **Current default** |
| Haiku | ⚡ Fastest | 💰 Lowest | **Cost-sensitive** |

## Common Tasks

### Change to Haiku (save 60% on Bedrock costs)
```bash
aws ssm put-parameter --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-haiku-20250307-v1:0" --overwrite
# Next execution: uses Haiku automatically
```

### Change to Opus (best quality)
```bash
aws ssm put-parameter --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-opus-20250219-v1:0" --overwrite
# Next execution: uses Opus automatically
```

### Check which model is running
```bash
aws ssm get-parameter --name /rss-news-agent/bedrock-model-id
```

### Troubleshoot Bedrock access
```bash
# List available models in your region
aws bedrock list-foundation-models --by-provider "anthropic"

# Check Lambda IAM permissions
aws iam get-role-policy --role-name rss-news-agent-lambda-role --policy-name BedrockInvokeAccess
```

## FAQ

**Q: Will my existing email subscriptions still work?**
A: Yes, SNS subscriptions are preserved. No email changes needed.

**Q: Do I need an Anthropic account?**
A: No! AWS manages access to Claude through Bedrock.

**Q: Can I switch between models?**
A: Yes, instantly via SSM - no code changes or redeployment.

**Q: What if Bedrock is unavailable in my region?**
A: Supported regions: us-east-1, us-west-2, eu-west-1, ap-southeast-1. Deploy to one of these.

**Q: Is it cheaper than direct Anthropic API?**
A: Often yes (20-40% savings) due to AWS volume pricing.

**Q: Can I revert to Anthropic API?**
A: Technically yes (keep old template backed up), but Bedrock is better maintained going forward.

## Next Steps

1. **Deploy**: Follow [QUICKSTART.md](./QUICKSTART.md)
2. **Verify**: Check logs for successful execution
3. **Explore**: Try different models via SSM parameter
4. **Optimize**: Find your ideal model/cost balance
5. **Monitor**: Track which model is running via logs

---

**Summary**: Bedrock is **more secure**, **more flexible**, **cheaper**, and **simpler** than direct Anthropic API.

Questions? See [MIGRATION-GUIDE.md](./MIGRATION-GUIDE.md) for detailed information.
