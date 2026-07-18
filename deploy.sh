#!/bin/bash

set -e

# Configuration
STACK_NAME="${STACK_NAME:-rss-news-aggregator}"
AWS_REGION="${AWS_REGION:-ap-southeast-2}"
NOTIFICATION_EMAIL="${NOTIFICATION_EMAIL}"
BEDROCK_MODEL_ID="${BEDROCK_MODEL_ID:-anthropic.claude-sonnet-4-6}"

# Validate inputs
if [ -z "$NOTIFICATION_EMAIL" ]; then
    echo "Error: NOTIFICATION_EMAIL environment variable not set"
    exit 1
fi

echo "Deploying RSS News Aggregator Agent with Bedrock"
echo "Stack Name: $STACK_NAME"
echo "Region: $AWS_REGION"
echo "Notification Email: $NOTIFICATION_EMAIL"
echo "Bedrock Model ID: $BEDROCK_MODEL_ID"
echo ""

# Deploy CloudFormation stack
echo "Deploying CloudFormation stack..."
aws cloudformation deploy \
    --template-file template.yaml \
    --stack-name "$STACK_NAME" \
    --parameter-overrides \
        BedrockModelId="$BEDROCK_MODEL_ID" \
        NotificationEmail="$NOTIFICATION_EMAIL" \
    --region "$AWS_REGION" \
    --capabilities CAPABILITY_NAMED_IAM \
    --no-fail-on-empty-changeset

echo ""
echo "Stack outputs:"
aws cloudformation describe-stacks \
    --stack-name "$STACK_NAME" \
    --region "$AWS_REGION" \
    --query 'Stacks[0].Outputs' \
    --output table

echo ""
echo "Next steps:"
echo "1. Check your email for SNS subscription confirmation"
echo "2. Confirm the subscription to start receiving daily news digests"
echo "3. The agent will run daily at 5AM AWST (Perth time) using Bedrock Claude"
echo ""
echo "To manually trigger the function:"
echo "aws lambda invoke --function-name rss-news-aggregator --region $AWS_REGION /tmp/response.json"
echo ""
echo "To view logs:"
echo "aws logs tail /aws/lambda/rss-news-aggregator --follow --region $AWS_REGION"
echo ""
echo "To change the Bedrock model (without redeploying Lambda):"
echo "aws ssm put-parameter --name /rss-news-agent/bedrock-model-id --value '<new-model-id>' --overwrite"
