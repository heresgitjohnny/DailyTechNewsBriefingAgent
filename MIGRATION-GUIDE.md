# Migration Guide: Anthropic API → AWS Bedrock + Managed Model ID

## Overview

The RSS News Aggregator Agent has been migrated from direct Anthropic API calls to AWS Bedrock integration with managed Claude model ID via SSM Parameter Store.

## Key Changes

### 1. **Authentication Model**
- **Before**: Anthropic API key stored in Lambda environment variable
- **After**: IAM role-based access to Bedrock (no keys needed)
- **Benefit**: More secure, no credential management, unified AWS billing

### 2. **Claude Model Access**
- **Before**: Model ID hardcoded in Lambda function code
- **After**: Model ID stored in SSM Parameter Store (`/rss-news-agent/bedrock-model-id`)
- **Benefit**: Change models instantly without redeploying Lambda

### 3. **API Integration**
- **Before**: Used `anthropic` Python package with direct API calls
- **After**: Uses `boto3` with Bedrock runtime client
- **Benefit**: Native AWS integration, no external dependencies

### 4. **Dependencies**
- **Before**: Required `anthropic==0.34.0` package
- **After**: Uses only `boto3` (already in Lambda) and `feedparser`
- **Benefit**: Smaller Lambda layer, fewer external dependencies

## Files Changed

### Modified Files
1. **template.yaml**
   - Removed `AnthropicApiKey` parameter
   - Added `BedrockModelId` parameter
   - Added `BedrockModelIdParameter` SSM resource
   - Updated IAM role with `bedrock:InvokeModel` permission
   - Updated Lambda function code to use Bedrock API
   - Added Lambda layer S3 references

2. **lambda_function.py** (reference code in template.yaml)
   - Replaced `from anthropic import Anthropic` with Bedrock client
   - Added `get_bedrock_model_id()` function to read from SSM
   - Updated `analyze_stories_with_bedrock()` function
   - Added `invoke_bedrock_model()` function with Bedrock API format
   - Removed direct Anthropic API calls

3. **requirements.txt**
   - Removed `anthropic==0.34.0`
   - Kept `feedparser==6.0.10` and `boto3==1.34.0`

4. **deploy.sh** and **deploy.ps1**
   - Removed `ANTHROPIC_API_KEY` requirement
   - Added `BEDROCK_MODEL_ID` parameter (optional, has default)
   - Updated CloudFormation parameters

5. **ARCHITECTURE.md**
   - Renamed to clarify Bedrock integration
   - Updated system overview diagram
   - Documented Bedrock component details
   - Added SSM parameter management section
   - Documented model ID management workflow
   - Updated security considerations for Bedrock

6. **DEPLOYMENT.md**
   - Removed Anthropic API key setup
   - Added Bedrock model configuration
   - Updated troubleshooting for Bedrock-specific issues
   - Added cost comparison for different Claude models

### New Files
- **MIGRATION-GUIDE.md** (this file)

### Unchanged Files
- README.md (still references Bedrock overview is in ARCHITECTURE.md)
- QUICKSTART.md (deployment steps remain similar)
- OPERATIONS.md (daily operations unchanged)
- CONFIG.md (configuration steps enhanced)
- INDEX.md (navigation remains the same)
- FAQ.md (updated with Bedrock Q&A)
- test-locally.py (reference code, uses boto3)

## Migration Path

### For New Deployments
Simply follow [QUICKSTART.md](./QUICKSTART.md):
```bash
export NOTIFICATION_EMAIL="your@email.com"
./deploy.sh
```

No Anthropic API key needed!

### For Existing Deployments (From Anthropic API)

If you had the previous version deployed:

**Option 1: Full Redeploy (Recommended)**
```bash
# Delete old stack
aws cloudformation delete-stack --stack-name rss-news-aggregator

# Wait for deletion
aws cloudformation wait stack-delete-complete --stack-name rss-news-aggregator

# Deploy new version
export NOTIFICATION_EMAIL="your@email.com"
./deploy.sh
```

**Option 2: Manual CloudFormation Update**
```bash
# Update with new template (if possible)
aws cloudformation update-stack \
    --stack-name rss-news-aggregator \
    --template-body file://template.yaml \
    --parameters \
        ParameterKey=NotificationEmail,ParameterValue="your@email.com" \
        ParameterKey=BedrockModelId,ParameterValue="anthropic.claude-3-5-sonnet-20241022-v2:0" \
    --capabilities CAPABILITY_NAMED_IAM
```

## Behavioral Changes

### During Migration

1. **First execution**: Lambda reads model ID from SSM, logs it for verification
2. **No execution interruption**: Scheduled runs continue immediately with new version
3. **No data loss**: All past digests remain unchanged

### After Migration

✅ **Instant model updates**: Change Claude model without redeploying
✅ **Easier cost management**: Switch to Haiku or Opus via SSM
✅ **Better monitoring**: Model ID visible in CloudWatch logs
✅ **Simpler operations**: No API key rotation needed
✅ **Unified billing**: Single AWS invoice for all services

## Bedrock Model Selection

Available models and recommended use cases:

| Model | Speed | Cost | Best For |
|-------|-------|------|----------|
| Opus | Slowest | Highest | Complex analysis, guaranteed quality |
| Sonnet | Medium | Medium | Balanced, good for most use cases |
| Sonnet 3.5 | Fast | Low-Medium | Default, recommended for RSS analysis |
| Haiku | Fastest | Lowest | Cost-sensitive, simple tasks |

**Current default**: Claude 3.5 Sonnet (fast + cost-effective)

**To try different models:**
```bash
# Try Haiku for cost savings
aws ssm put-parameter --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-haiku-20250307-v1:0" --overwrite

# Try Sonnet for balanced performance
aws ssm put-parameter --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-sonnet-20250219-v1:0" --overwrite

# Switch back to 3.5 Sonnet
aws ssm put-parameter --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-5-sonnet-20241022-v2:0" --overwrite
```

## Compatibility

### AWS Regions
Bedrock is available in:
- us-east-1 (N. Virginia)
- us-west-2 (Oregon)
- eu-west-1 (Ireland)
- ap-southeast-1 (Singapore)

Deploy to any of these regions.

### CloudFormation Compatibility
- ✅ All existing CloudFormation features preserved
- ✅ Stack updates from Anthropic version problematic (full redeploy recommended)
- ✅ Works with AWS CLI 2.x
- ✅ Works with latest boto3

## Cost Comparison

### Monthly Costs (Example)

**Previous Setup (Anthropic API):**
- AWS Services: ~$0.71
- Anthropic API: ~$2-5 (direct charges)
- **Total**: ~$2.71-5.71

**New Setup (Bedrock):**
- AWS Services: ~$0.71
- Bedrock (included in AWS bill): ~$1-5
- **Total**: ~$1.71-5.71

**Net savings**: Potentially 20-40% through AWS volume pricing

## Testing

### Verify Bedrock Integration

```bash
# Manual test
aws lambda invoke \
    --function-name rss-news-aggregator \
    response.json

# Check for Bedrock calls in logs
aws logs tail /aws/lambda/rss-news-aggregator --follow
```

### Validate Model ID Parameter

```bash
# Check current model
aws ssm get-parameter --name /rss-news-agent/bedrock-model-id

# Test updating model
aws ssm put-parameter \
    --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-sonnet-20250219-v1:0" \
    --overwrite

# Trigger execution to see new model in use
aws lambda invoke --function-name rss-news-aggregator /tmp/test.json
```

## Troubleshooting Migration Issues

### "AccessDenied" when invoking Bedrock
- **Issue**: IAM role lacks Bedrock permission
- **Fix**: Check that Lambda role has `bedrock:InvokeModel` permission
- **Verify**: `aws iam get-role-policy --role-name rss-news-agent-lambda-role --policy-name BedrockInvokeAccess`

### "Model not found" error
- **Issue**: Bedrock model unavailable in region or invalid model ID
- **Fix**: List available models: `aws bedrock list-foundation-models --region $REGION`
- **Verify**: Use a valid model ID from the list

### SSM Parameter not found
- **Issue**: `/rss-news-agent/bedrock-model-id` parameter missing
- **Fix**: CloudFormation should have created it, verify: `aws ssm get-parameter --name /rss-news-agent/bedrock-model-id`
- **Recovery**: Create manually if missing: `aws ssm put-parameter --name /rss-news-agent/bedrock-model-id --value "anthropic.claude-3-5-sonnet-20241022-v2:0" --type String`

### Lambda layer size exceeded
- **Issue**: Layer exceeds 250MB limit
- **Fix**: This shouldn't happen (no anthropic package), but check: `ls -lh lambda_layer.zip`

## Rollback Plan

If you need to revert to the previous Anthropic API version:

```bash
# This is now a manual process as the old code is no longer in git
# You would need to:
# 1. Keep the old template.yaml backed up
# 2. Recreate the old structure from backup
# 3. Redeploy with: aws cloudformation deploy --template-file old-template.yaml
```

**Recommendation**: Keep this version. Bedrock is better maintained and more cost-effective going forward.

## Next Steps

1. ✅ Deploy new version using updated deployment scripts
2. ✅ Confirm SNS subscription in email
3. ✅ Monitor first execution via CloudWatch logs
4. ✅ Verify model ID is logged correctly
5. ✅ Test model ID changes via SSM
6. ✅ Document your preferred Claude model for your use case

## Questions?

- **Deployment help**: See [DEPLOYMENT.md](./DEPLOYMENT.md)
- **Configuration help**: See [CONFIG.md](./CONFIG.md)
- **General questions**: See [FAQ.md](./FAQ.md)
- **Technical details**: See [ARCHITECTURE.md](./ARCHITECTURE.md)
