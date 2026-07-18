# Architecture Guide - Bedrock & Managed Model ID

## System Overview

The RSS News Aggregator is an AWS serverless application that uses Claude AI via AWS Bedrock to intelligently analyze and curate tech news from multiple RSS feeds. The agent is hosted in AWS Lambda with the Claude model ID managed via SSM Parameter Store for easy updates without redeployment.

```
┌─────────────────────────────────────────────────────────────┐
│                     EventBridge Scheduler                    │
│              Triggers daily at 5AM AWST (9PM UTC)           │
└────────────────────┬────────────────────────────────────────┘
                     │ Invokes every 24 hours
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    AWS Lambda Function                       │
│                  (rss-news-aggregator)                       │
│                  Python 3.12 Runtime                         │
│                   512 MB Memory                              │
│                   5 Minute Timeout                           │
├─────────────────────────────────────────────────────────────┤
│  1. Fetch RSS Feeds (feedparser library)                    │
│  2. Get model ID from SSM Parameter                         │
│  3. Invoke Bedrock Claude (via boto3)                       │
│  4. Analyze stories (multi-turn conversation)               │
│  5. Publish results to SNS                                  │
└─┬──────────────┬──────────────┬──────────────┬──────────────┘
  │              │              │              │
  ▼              ▼              ▼              ▼
┌──────┐  ┌─────────┐  ┌──────────────┐  ┌──────────────┐
│ SSM  │  │SNS Topic│  │ AWS Bedrock  │  │CloudWatch    │
│Params│  │         │  │Claude Models │  │Logs          │
│      │  │         │  │              │  │              │
│Feeds │  │Email    │  │Model ID      │  │Monitoring    │
│Model │  │Notif    │  │(Configurable)│  │              │
└──┬───┘  └────┬────┘  └──────────────┘  └──────────────┘
   │           │
   │           ▼
   │      ┌──────────────┐
   │      │   Subscriber │
   │      │   (Email)    │
   │      └──────────────┘
   │
   └─ Bedrock model updates via SSM
      (no Lambda redeployment needed)
```

## Key Changes from Original Architecture

### 1. **Bedrock instead of Direct Anthropic API**
- **Old**: Direct Anthropic API calls with `anthropic` Python library
- **New**: AWS Bedrock runtime via `boto3` for Claude access
- **Benefits**: 
  - No external API keys needed
  - IAM-based access control
  - Native AWS integration
  - Unified billing
  - Private AWS connectivity

### 2. **Managed Claude Model ID via SSM**
- **New**: Model ID stored in SSM Parameter Store
- **Parameter**: `/rss-news-agent/bedrock-model-id`
- **Benefits**:
  - Change models without redeploying Lambda
  - Easy A/B testing of different Claude versions
  - Instant rollback if model change causes issues
  - No code changes required

### 3. **Lambda Bedrock IAM Permission**
- **New Permission**: `bedrock:InvokeModel`
- **Resource**: `arn:aws:bedrock:${region}::foundation-model/anthropic.claude-3*`
- **Scope**: Limited to Claude models only

## Component Details

### 1. EventBridge Rule

**Purpose**: Scheduled triggering of the Lambda function

**Configuration**:
- Schedule: `cron(0 21 * * ? *)` → 9PM UTC = 5AM AWST (next day)
- Target: Lambda function `rss-news-aggregator`
- Frequency: Daily

**Cron Expression Format**: `cron(minutes hours day-of-month month day-of-week year)`

Examples:
- `0 21 * * ? *` = 9PM UTC (5AM AWST)
- `0 6 * * ? *` = 6AM UTC (2PM AWST)
- `30 14 * * ? *` = 2:30PM UTC (10:30PM AWST)

### 2. Lambda Function with Bedrock

**Runtime**: Python 3.12
**Memory**: 512 MB (adjustable)
**Timeout**: 300 seconds (5 minutes)

**Key Libraries**:
- `feedparser`: RSS feed parsing (unchanged)
- `boto3`: AWS SDK with Bedrock runtime (replaces `anthropic`)

**Execution Flow**:

```python
def lambda_handler(event, context):
    1. Get feeds from SSM Parameter Store
    2. Get Bedrock model ID from SSM Parameter Store  # NEW
    3. Fetch recent stories from all feeds
    4. Analyze with Bedrock Claude (multi-turn)
    5. Publish results to SNS
    6. Return status with model ID used
```

**Environment Variables**:
- `SNS_TOPIC_ARN`: Topic for publishing results
- (Bedrock model ID loaded dynamically from SSM - no environment variable needed)

### 3. AWS Bedrock Integration

**Bedrock Endpoint**: AWS managed, region-specific

**Model ID Sources**:
- Primary: SSM Parameter `/rss-news-agent/bedrock-model-id`
- Fallback: None - parameter must exist

**Model ID Examples** (all available in Bedrock):
- `anthropic.claude-3-opus-20250219-v1:0` - Most capable, slower, more expensive
- `anthropic.claude-3-sonnet-20250219-v1:0` - Balanced (recommended upgrade path)
- `anthropic.claude-3-5-sonnet-20241022-v2:0` - Fast, cost-effective (default)
- `anthropic.claude-3-haiku-20250307-v1:0` - Fastest, cheapest

**Bedrock API Call**:
```python
bedrock_client = boto3.client('bedrock-runtime')
response = bedrock_client.invoke_model(
    modelId=model_id,  # e.g., "anthropic.claude-3-5-sonnet-20241022-v2:0"
    body=json.dumps({
        "anthropic_version": "bedrock-2023-06-01",
        "max_tokens": 2000,
        "system": "You are an expert tech news analyst...",
        "messages": [...]
    }),
    contentType="application/json"
)
```

### 4. Claude Analysis via Bedrock (Multi-Turn Conversation)

The agent uses a two-turn conversation pattern with Bedrock:

**Turn 1: Initial Analysis**
- Sends all stories with summaries
- Identifies top 5-10 most important stories
- Receives analysis of significance

**Turn 2: Formatting**
- Requests structured JSON output
- Ensures consistency and completeness
- Receives valid JSON

**Configuration**:
- Max Tokens: 2000 per turn
- System Prompts: Task-specific (news analysis vs JSON formatting)
- Model: Configurable via SSM without code changes

### 5. SSM Parameter Store

Two critical parameters for system configuration:

**Parameter 1: RSS Feeds Configuration**
- **Name**: `/rss-news-agent/feeds`
- **Type**: String (JSON array)
- **Update Frequency**: As needed
- **Redeployment Required**: No

```json
[
    {
        "name": "IT News Australia",
        "url": "https://www.itnews.com.au/RSS/rss.ashx"
    },
    {
        "name": "AWS New Features",
        "url": "https://aws.amazon.com/about-aws/whats-new/recent/feed/"
    }
]
```

**Parameter 2: Bedrock Model ID (NEW)**
- **Name**: `/rss-news-agent/bedrock-model-id`
- **Type**: String (model ID)
- **Default**: `anthropic.claude-3-5-sonnet-20241022-v2:0`
- **Update Frequency**: Change models on demand
- **Redeployment Required**: No - Lambda reads dynamically

```
anthropic.claude-3-5-sonnet-20241022-v2:0
```

**Updating Model ID** (no Lambda changes needed):
```bash
aws ssm put-parameter \
    --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-sonnet-20250219-v1:0" \
    --overwrite
```

**Access**: Lambda reads both parameters on every execution
**Updates**: No Lambda code changes or redeployment needed

### 6. SNS Topic

**Purpose**: Distribute news digest to subscribers

**Message Format**: JSON with:
```json
{
    "summary": "Executive summary",
    "top_stories": [...],
    "generated_at": "ISO timestamp"
}
```

**Subject**: "Daily Tech News Digest - Top Stories"

**Subscriptions**: 
- Email subscriptions require confirmation
- Messages sent immediately when published
- Subscribers can set filters and manage preferences

### 7. IAM Roles and Permissions

**Lambda Execution Role** (`rss-news-agent-lambda-role`):
- `ssm:GetParameter` - Read feed and model ID configuration
- `sns:Publish` - Publish to SNS topic
- `bedrock:InvokeModel` - Invoke Claude models (NEW)
  - Resource: `arn:aws:bedrock:${region}::foundation-model/anthropic.claude-3*`
- `logs:CreateLogGroup/Stream/PutLogEvents` - CloudWatch logging

**Bedrock Resource**: Limited to Claude models for security

**EventBridge Role** (`rss-news-agent-eventbridge-role`):
- `lambda:InvokeFunction` - Invoke Lambda function

## Data Flow

### 1. Trigger Phase
```
Time: 5AM AWST (9PM UTC previous day)
↓
EventBridge activates scheduled rule
↓
Lambda function invoked with empty event
```

### 2. Configuration Load Phase (NEW)
```
Lambda starts execution
↓
Read feeds from SSM (/rss-news-agent/feeds)
↓
Read Bedrock model ID from SSM (/rss-news-agent/bedrock-model-id)
↓
Log which model will be used
```

### 3. Fetch Phase
```
For each feed:
  - Parse RSS feed via feedparser
  - Extract entries
  - Filter by publication date (last 24h)
  - Build story objects with title, link, summary, source
↓
Consolidate stories from all feeds
```

### 4. Bedrock Analysis Phase (NEW)
```
Prepare story text summary
↓
Turn 1: Invoke Bedrock with initial analysis request
  - Send claude model ID from SSM
  - Send system prompt and stories
  - Bedrock returns ranked stories
↓
Turn 2: Invoke Bedrock with formatting request
  - Request final JSON structure
  - Bedrock returns valid JSON
↓
Parse and validate JSON response
```

### 5. Publish Phase
```
Create SNS message with analysis
↓
Publish to SNS topic
↓
SNS delivers to all subscriptions
↓
Subscribers receive via email
```

### 6. Logging Phase
```
All steps logged to CloudWatch
↓
Include model ID used in logs
↓
Logs retained for 14 days
```

## Performance Characteristics

### Typical Execution Profile

| Phase | Duration | Notes |
|-------|----------|-------|
| Feed Fetching | 5-15s | RSS network latency |
| Model ID retrieval | <1s | SSM API call |
| Story Filtering | 1-2s | Local processing |
| Bedrock Turn 1 | 10-30s | Model inference + network |
| Bedrock Turn 2 | 5-15s | Formatting request |
| SNS Publishing | 1-2s | AWS API call |
| **Total** | **25-65s** | Typical: ~40s |

### Scalability

- **Feed Count**: Linear scaling (5-6 feeds = ~40s, 20 feeds = ~120s)
- **Bedrock Model**: Changes instant via SSM (no latency impact)
- **SNS**: No practical limits for single messages
- **Lambda**: Auto-scaling (concurrent invocations)

### Cost Factors

**AWS Costs**:
- **Lambda**: ~$0.20/month (negligible)
- **Bedrock**: Per-token pricing (varies by model)
  - Haiku: Cheapest (~$0.25 per 1M input tokens)
  - Sonnet: Mid-range (~$3 per 1M input tokens)
  - Opus: Most expensive (~$15 per 1M input tokens)
- **SNS**: ~$0.01/month (negligible)
- **CloudWatch Logs**: ~$0.50/month
- **SSM Parameter Store**: Free (5 parameters free tier)

**No Anthropic API Costs**: Using Bedrock means AWS billing, not direct Anthropic charges

## Security Considerations

### Authentication & Authorization

1. **Bedrock Access**:
   - Via IAM role (no keys/credentials needed)
   - Least-privilege: Only Claude models
   - Resource-specific permissions
   - Automatic credential rotation

2. **AWS Credentials**:
   - Lambda uses IAM role (no keys stored)
   - Least-privilege permissions
   - Automatic credential rotation

3. **SNS Topic**:
   - Access restricted via IAM policy
   - Only Lambda can publish
   - Email subscribers confirm manually

### Data Protection

1. **Feed Data**:
   - Public RSS feeds (no sensitive data)
   - Retrieved over HTTPS
   - No persistent storage

2. **Bedrock Communication**:
   - Private AWS network (no internet transit)
   - TLS encrypted by default
   - Data not retained by Bedrock

3. **CloudWatch Logs**:
   - 14-day retention (configurable)
   - Log group restricted to Lambda role
   - Can be exported to S3

4. **SNS Messages**:
   - Transmitted over encrypted channels
   - At-rest encryption available
   - Delivery to email is user's responsibility

## Deployment Topology

### Single Region
- All resources in one AWS region
- Simple to manage
- Region-specific Bedrock access

### Multi-Region (Future)
- Lambda in multiple regions
- Regional SNS topics
- Regional SSM parameters (with same model ID)
- Redundancy and disaster recovery

## Monitoring and Observability

### CloudWatch Metrics

- **Lambda Invocations**: Count of executions
- **Lambda Errors**: Failed executions
- **Lambda Duration**: Execution time
- **Bedrock Invocations**: Model calls (tracked in Lambda logs)

### CloudWatch Logs

- **Log Group**: `/aws/lambda/rss-news-aggregator`
- **Log Stream**: Per execution
- **Retention**: 14 days
- **Key Entries**: Feed fetch, model ID used, Bedrock calls, errors

### Key Metrics to Monitor

1. **Success Rate**: Error count / invocation count
2. **Execution Duration**: Trend of performance (by model)
3. **Story Count**: Stories processed per day
4. **API Errors**: Feed or Bedrock failures
5. **Model Changes**: Track which model is active via logs

## Failure Modes and Recovery

### Feed Fetch Failure
- **Impact**: Reduced story count
- **Recovery**: Logs error, continues with other feeds
- **User Impact**: Digest still generated with available stories

### Bedrock Model Error
- **Impact**: No digest generated (new failure mode)
- **Recovery**: Lambda returns error status
- **Prevention**: Model ID parameter must be valid
- **Monitoring**: CloudWatch alarm on Bedrock errors

### SNS Publishing Failure
- **Impact**: Stories analyzed but not delivered
- **Recovery**: Lambda returns error (no retry)
- **Monitoring**: Check SNS topic and subscriptions

### Invalid Model ID in SSM
- **Impact**: Lambda fails on model ID retrieval
- **Recovery**: Update SSM parameter with valid model ID
- **Validation**: Check model ID format before updating

### Lambda Timeout
- **Impact**: No results returned
- **Current Timeout**: 300 seconds (should be sufficient)
- **Recovery**: Check feed sizes and increase timeout if needed

## Model ID Management

### Updating Claude Model

**Use Case 1: Upgrade to newer version**
```bash
# Check current model
aws ssm get-parameter --name /rss-news-agent/bedrock-model-id

# Update to newer Claude version
aws ssm put-parameter \
    --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-sonnet-20250219-v1:0" \
    --overwrite

# Next scheduled execution uses new model
```

**Use Case 2: Reduce costs**
```bash
# Switch to cheaper Haiku model
aws ssm put-parameter \
    --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-haiku-20250307-v1:0" \
    --overwrite
```

**Use Case 3: Rollback if issues**
```bash
# Revert to previous model
aws ssm put-parameter \
    --name /rss-news-agent/bedrock-model-id \
    --value "anthropic.claude-3-5-sonnet-20241022-v2:0" \
    --overwrite
```

**Zero Downtime**: Model changes take effect on next Lambda invocation

## Optimization Opportunities

### Short Term
1. Parallel Bedrock calls (both turns simultaneously)
2. Response caching at Lambda level
3. Feed error alerting
4. Cost monitoring by model

### Medium Term
1. Model performance metrics comparison
2. Story deduplication
3. Category filtering
4. Custom analysis prompts per model type

### Long Term
1. ML-based story ranking
2. Historical trend analysis
3. Topic clustering
4. Predictive importance scoring
5. Bedrock converse API (simpler multi-turn)
