param(
    [string]$StackName = "rss-news-aggregator",
    [string]$AwsRegion = "ap-southeast-2",
    [string]$NotificationEmail = $env:NOTIFICATION_EMAIL,
    [string]$BedrockModelId = "anthropic.claude-sonnet-4-6"
)

# Validate inputs
if ([string]::IsNullOrEmpty($NotificationEmail)) {
    Write-Error "Error: NOTIFICATION_EMAIL environment variable not set"
    exit 1
}

Write-Host "Deploying RSS News Aggregator Agent with Bedrock"
Write-Host "Stack Name: $StackName"
Write-Host "Region: $AwsRegion"
Write-Host "Notification Email: $NotificationEmail"
Write-Host "Bedrock Model ID: $BedrockModelId"
Write-Host ""

# Deploy CloudFormation stack
Write-Host "Deploying CloudFormation stack..."
aws cloudformation deploy `
    --template-file template.yaml `
    --stack-name $StackName `
    --parameter-overrides `
        BedrockModelId=$BedrockModelId `
        NotificationEmail=$NotificationEmail `
    --region $AwsRegion `
    --capabilities CAPABILITY_NAMED_IAM `
    --no-fail-on-empty-changeset

Write-Host ""
Write-Host "Stack outputs:"
aws cloudformation describe-stacks `
    --stack-name $StackName `
    --region $AwsRegion `
    --query 'Stacks[0].Outputs' `
    --output table

Write-Host ""
Write-Host "Next steps:"
Write-Host "1. Check your email for SNS subscription confirmation"
Write-Host "2. Confirm the subscription to start receiving daily news digests"
Write-Host "3. The agent will run daily at 5AM AWST (Perth time) using Bedrock Claude"
Write-Host ""
Write-Host "To manually trigger the function:"
Write-Host "aws lambda invoke --function-name rss-news-aggregator --region $AwsRegion /tmp/response.json"
Write-Host ""
Write-Host "To view logs:"
Write-Host "aws logs tail /aws/lambda/rss-news-aggregator --follow --region $AwsRegion"
Write-Host ""
Write-Host "To change the Bedrock model (without redeploying Lambda):"
Write-Host "aws ssm put-parameter --name /rss-news-agent/bedrock-model-id --value '<new-model-id>' --overwrite"
