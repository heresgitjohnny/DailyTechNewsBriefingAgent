import os
import json
import boto3
import logging
from datetime import datetime, timedelta, timezone
from typing import Any
import xml.etree.ElementTree as ET
import urllib.request
from email.utils import parsedate_to_datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# AWS clients
ssm_client = boto3.client('ssm')
sns_client = boto3.client('sns')
bedrock_client = boto3.client('bedrock-runtime')

# Constants
FEEDS_PARAMETER_NAME = '/rss-news-agent/feeds'
MODEL_ID_PARAMETER_NAME = '/rss-news-agent/bedrock-model-id'
SNS_TOPIC_ARN_ENV = 'SNS_TOPIC_ARN'


def get_rss_feeds() -> list:
    """Retrieve RSS feed URLs from SSM Parameter Store."""
    try:
        response = ssm_client.get_parameter(
            Name=FEEDS_PARAMETER_NAME,
            WithDecryption=False
        )
        feeds_json = response['Parameter']['Value']
        feeds = json.loads(feeds_json)
        logger.info(f"Retrieved {len(feeds)} feeds from SSM")
        return feeds
    except ssm_client.exceptions.ParameterNotFound:
        logger.error(f"Parameter {FEEDS_PARAMETER_NAME} not found in SSM")
        raise
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse feeds JSON: {e}")
        raise


def get_bedrock_model_id() -> str:
    """Retrieve Bedrock model ID from SSM Parameter Store."""
    try:
        response = ssm_client.get_parameter(
            Name=MODEL_ID_PARAMETER_NAME,
            WithDecryption=False
        )
        model_id = response['Parameter']['Value']
        logger.info(f"Using Bedrock model: {model_id}")
        return model_id
    except ssm_client.exceptions.ParameterNotFound:
        logger.error(f"Parameter {MODEL_ID_PARAMETER_NAME} not found in SSM")
        raise


def fetch_recent_stories(feeds: list, hours: int = 24) -> list:
    """Fetch recent stories from RSS feeds using built-in XML parsing."""
    stories = []
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    
    for feed in feeds:
        try:
            logger.info(f"Fetching feed: {feed['name']}")
            
            # Fetch the feed
            with urllib.request.urlopen(feed['url'], timeout=10) as response:
                feed_content = response.read()
            
            # Parse XML
            root = ET.fromstring(feed_content)
            
            # Handle both RSS and Atom feeds
            # RSS items
            for item in root.findall('.//item'):
                try:
                    title = item.findtext('title', 'No title')
                    link = item.findtext('link', '')
                    description = item.findtext('description', '')[:500]
                    pub_date_str = item.findtext('pubDate', '')
                    
                    # Parse publication date
                    pub_date = None
                    if pub_date_str:
                        try:
                            pub_date = parsedate_to_datetime(pub_date_str)
                            if pub_date.tzinfo is None:
                                pub_date = pub_date.replace(tzinfo=timezone.utc)
                        except Exception as e:
                            logger.debug(f"Could not parse date {pub_date_str}: {e}")
                    
                    # Include story if recent or if no date (to be safe)
                    if pub_date is None or pub_date >= cutoff_time:
                        story = {
                            'title': title,
                            'link': link,
                            'summary': description,
                            'published': pub_date.isoformat() if pub_date else 'unknown',
                            'source': feed['name'],
                            'source_url': feed['url']
                        }
                        stories.append(story)
                except Exception as e:
                    logger.debug(f"Error parsing item: {e}")
                    continue
            
            # Atom entries
            for entry in root.findall('.//{{http://www.w3.org/2005/Atom}}entry'):
                try:
                    title = entry.findtext('{{http://www.w3.org/2005/Atom}}title', 'No title')
                    link_elem = entry.find('{{http://www.w3.org/2005/Atom}}link')
                    link = link_elem.get('href', '') if link_elem is not None else ''
                    summary = entry.findtext('{{http://www.w3.org/2005/Atom}}summary', '')[:500]
                    pub_date_str = entry.findtext('{{http://www.w3.org/2005/Atom}}published', '')
                    
                    # Parse publication date
                    pub_date = None
                    if pub_date_str:
                        try:
                            # ISO format: 2024-01-15T10:30:00Z
                            pub_date = datetime.fromisoformat(pub_date_str.replace('Z', '+00:00'))
                        except Exception as e:
                            logger.debug(f"Could not parse date {pub_date_str}: {e}")
                    
                    # Include story if recent or if no date
                    if pub_date is None or pub_date >= cutoff_time:
                        story = {
                            'title': title,
                            'link': link,
                            'summary': summary,
                            'published': pub_date.isoformat() if pub_date else 'unknown',
                            'source': feed['name'],
                            'source_url': feed['url']
                        }
                        stories.append(story)
                except Exception as e:
                    logger.debug(f"Error parsing entry: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error fetching feed {feed['name']}: {e}")
    
    logger.info(f"Fetched {len(stories)} recent stories from all feeds")
    return stories


def invoke_bedrock_model(model_id: str, messages: list, system: str) -> str:
    """Invoke Bedrock model with multi-turn conversation."""
    payload = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 2000,
        "system": system,
        "messages": messages
    }
    
    try:
        response = bedrock_client.invoke_model(
            modelId=model_id,
            body=json.dumps(payload),
            contentType="application/json"
        )
        
        response_body = json.loads(response['body'].read())
        
        if 'content' in response_body and len(response_body['content']) > 0:
            return response_body['content'][0]['text']
        else:
            logger.error(f"Unexpected Bedrock response format: {response_body}")
            raise ValueError("Unexpected response format from Bedrock")
    
    except Exception as e:
        logger.error(f"Error invoking Bedrock model: {e}")
        raise


def analyze_stories_with_bedrock(stories: list, model_id: str) -> dict:
    """Use Bedrock Claude to analyze and rank stories."""
    
    stories_text = "\n".join([
        f"- Title: {s['title']}\n  Source: {s['source']}\n  Summary: {s['summary']}\n  Link: {s['link']}"
        for s in stories
    ])
    
    conversation_history = []
    
    stories_count = len(stories)
    user_message = "Analyze the following " + str(stories_count) + " news stories from tech and AI RSS feeds published in the past 24 hours.\n\nStories:\n" + stories_text + "\n\nPlease:\n1. Identify the top 5-10 most important stories\n2. Provide a brief 2-3 sentence summary for each\n3. Explain why each is significant\n4. Include the direct link for each story\n\nFormat your response as a JSON object with a 'top_stories' array, where each story has: title, source, link, summary, and significance."

    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    
    logger.info("Sending stories to Bedrock Claude for analysis...")
    
    response = invoke_bedrock_model(
        model_id=model_id,
        messages=conversation_history,
        system="You are an expert tech news analyst. Your job is to identify and summarize the most important tech and AI news stories. Be concise and focus on stories with significant impact or novelty."
    )
    
    assistant_message = response
    conversation_history.append({
        "role": "assistant",
        "content": assistant_message
    })
    
    logger.info("Received initial analysis from Bedrock Claude")
    
    user_followup = "Great analysis. Now please provide a final JSON response with exactly this structure:\n{\n    \"summary\": \"A 2-3 sentence executive summary of the day's top tech news\",\n    \"top_stories\": [\n        {\n            \"rank\": 1,\n            \"title\": \"...\",\n            \"source\": \"...\",\n            \"link\": \"...\",\n            \"summary\": \"...\",\n            \"significance\": \"...\"\n        }\n    ],\n    \"generated_at\": \"ISO timestamp\"\n}\n\nReturn ONLY the JSON, no additional text."
    
    conversation_history.append({
        "role": "user",
        "content": user_followup
    })
    
    response = invoke_bedrock_model(
        model_id=model_id,
        messages=conversation_history,
        system="You are an expert tech news analyst. Return ONLY valid JSON, no markdown or additional text."
    )
    
    final_response = response
    logger.info("Received final formatted response from Bedrock Claude")
    
    try:
        json_start = final_response.find('{')
        json_end = final_response.rfind('}') + 1
        if json_start >= 0 and json_end > json_start:
            json_str = final_response[json_start:json_end]
            result = json.loads(json_str)
        else:
            result = json.loads(final_response)
        return result
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse response as JSON: {e}")
        logger.error(f"Response was: {final_response[:500]}")
        return {
            "summary": "Error analyzing stories",
            "top_stories": [],
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "error": str(e)
        }


def publish_to_sns(analysis: dict, sns_topic_arn: str) -> str:
    """Publish analysis results to SNS topic."""
    try:
        response = sns_client.publish(
            TopicArn=sns_topic_arn,
            Subject='Daily Tech News Digest - Top Stories',
            Message=json.dumps(analysis, indent=2)
        )
        message_id = response['MessageId']
        logger.info(f"Published to SNS. Message ID: {message_id}")
        return message_id
    except Exception as e:
        logger.error(f"Failed to publish to SNS: {e}")
        raise


def lambda_handler(event: dict, context: Any) -> dict:
    """Main Lambda handler for RSS news aggregation agent."""
    try:
        logger.info("Starting RSS news aggregation agent with Bedrock Claude")
        
        sns_topic_arn = os.environ.get(SNS_TOPIC_ARN_ENV)
        if not sns_topic_arn:
            raise ValueError(f"Environment variable {SNS_TOPIC_ARN_ENV} not set")
        
        # Get configuration from SSM
        feeds = get_rss_feeds()
        model_id = get_bedrock_model_id()
        
        # Fetch recent stories
        stories = fetch_recent_stories(feeds, hours=24)
        
        if not stories:
            logger.warning("No recent stories found")
            return {
                'statusCode': 200,
                'body': json.dumps({'message': 'No recent stories found'})
            }
        
        # Analyze with Bedrock Claude
        analysis = analyze_stories_with_bedrock(stories, model_id)
        
        # Publish to SNS
        message_id = publish_to_sns(analysis, sns_topic_arn)
        
        logger.info(f"Successfully completed RSS aggregation. Published {len(analysis.get('top_stories', []))} stories")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Successfully aggregated and published stories',
                'stories_analyzed': len(stories),
                'top_stories_count': len(analysis.get('top_stories', [])),
                'sns_message_id': message_id,
                'model_id': model_id
            })
        }
    
    except Exception as e:
        logger.error(f"Error in lambda_handler: {e}", exc_info=True)
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
