#!/usr/bin/env python3
"""
Local testing script for RSS News Aggregator Agent.
Tests feed fetching and Claude integration without AWS resources.
"""

import json
import os
from datetime import datetime, timedelta, timezone
import feedparser
from anthropic import Anthropic

# Test feeds (same as deployment)
TEST_FEEDS = [
    {
        "name": "IT News Australia",
        "url": "https://www.itnews.com.au/RSS/rss.ashx"
    },
    {
        "name": "AWS New Features",
        "url": "https://aws.amazon.com/about-aws/whats-new/recent/feed/"
    },
    {
        "name": "Anthropic News",
        "url": "https://www.anthropic.com/news"
    },
    {
        "name": "OpenAI News",
        "url": "https://openai.com/news/rss.xml"
    },
    {
        "name": "TechCrunch AI News",
        "url": "https://techcrunch.com/category/artificial-intelligence/"
    },
    {
        "name": "Hacker News",
        "url": "https://thehackernews.com"
    }
]


def fetch_recent_stories(feeds, hours=24):
    """Fetch recent stories from RSS feeds."""
    stories = []
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    
    print(f"\n📰 Fetching stories from {len(feeds)} feeds (past {hours} hours)...")
    print(f"   Cutoff time: {cutoff_time.isoformat()}\n")
    
    for feed in feeds:
        try:
            print(f"   Fetching: {feed['name']}...", end="", flush=True)
            parsed_feed = feedparser.parse(feed['url'])
            
            if parsed_feed.bozo:
                print(f" ⚠️  (parsing warning)")
            else:
                print(" ✓", flush=True)
            
            recent_count = 0
            for entry in parsed_feed.entries:
                # Parse published date
                pub_date = None
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    pub_date = datetime.fromtimestamp(
                        datetime(*entry.published_parsed[:6]).timestamp(),
                        tz=timezone.utc
                    )
                elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                    pub_date = datetime.fromtimestamp(
                        datetime(*entry.updated_parsed[:6]).timestamp(),
                        tz=timezone.utc
                    )
                
                # Only include stories from last 24 hours
                if pub_date and pub_date >= cutoff_time:
                    story = {
                        'title': entry.get('title', 'No title'),
                        'link': entry.get('link', ''),
                        'summary': entry.get('summary', '')[:500],
                        'published': pub_date.isoformat(),
                        'source': feed['name'],
                        'source_url': feed['url']
                    }
                    stories.append(story)
                    recent_count += 1
            
            if recent_count > 0:
                print(f"              Found {recent_count} recent stories")
        
        except Exception as e:
            print(f" ❌ Error: {e}")
    
    print(f"\n   Total stories fetched: {len(stories)}\n")
    return stories


def analyze_stories_with_claude(stories, api_key):
    """Use Claude to analyze and rank stories."""
    
    client = Anthropic(api_key=api_key)
    
    # Prepare stories for analysis
    stories_text = "\n".join([
        f"- Title: {s['title']}\n  Source: {s['source']}\n  Summary: {s['summary']}\n  Link: {s['link']}"
        for s in stories
    ])
    
    conversation_history = []
    
    # First turn: Provide stories and ask for analysis
    user_message = f"""Analyze the following {len(stories)} news stories from tech and AI RSS feeds published in the past 24 hours.

Stories:
{stories_text}

Please:
1. Identify the top 5-10 most important stories
2. Provide a brief 2-3 sentence summary for each
3. Explain why each is significant
4. Include the direct link for each story

Format your response as a JSON object with a 'top_stories' array, where each story has: title, source, link, summary, and significance."""

    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    
    print("🤖 Sending stories to Claude for initial analysis...")
    
    # First agent turn
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=2000,
        system="You are an expert tech news analyst. Your job is to identify and summarize the most important tech and AI news stories. Be concise and focus on stories with significant impact or novelty.",
        messages=conversation_history
    )
    
    assistant_message = response.content[0].text
    conversation_history.append({
        "role": "assistant",
        "content": assistant_message
    })
    
    print("✓ Received initial analysis from Claude\n")
    
    # Second turn: Ask for refinement and formatting
    user_followup = """Great analysis. Now please provide a final JSON response with exactly this structure:
{
    "summary": "A 2-3 sentence executive summary of the day's top tech news",
    "top_stories": [
        {
            "rank": 1,
            "title": "...",
            "source": "...",
            "link": "...",
            "summary": "...",
            "significance": "..."
        }
    ],
    "generated_at": "ISO timestamp"
}

Return ONLY the JSON, no additional text."""
    
    conversation_history.append({
        "role": "user",
        "content": user_followup
    })
    
    print("🤖 Requesting final formatted response from Claude...")
    
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=2000,
        system="You are an expert tech news analyst. Return ONLY valid JSON, no markdown or additional text.",
        messages=conversation_history
    )
    
    final_response = response.content[0].text
    print("✓ Received final formatted response\n")
    
    # Parse JSON response
    try:
        # Try to extract JSON if there's any extra text
        json_start = final_response.find('{')
        json_end = final_response.rfind('}') + 1
        if json_start >= 0 and json_end > json_start:
            json_str = final_response[json_start:json_end]
            result = json.loads(json_str)
        else:
            result = json.loads(final_response)
        return result
    except json.JSONDecodeError as e:
        print(f"❌ Failed to parse Claude's response as JSON: {e}")
        print(f"   Response was: {final_response[:500]}")
        return None


def main():
    """Main test function."""
    
    print("\n" + "="*60)
    print("   RSS News Aggregator - Local Test")
    print("="*60)
    
    # Check for API key
    api_key = os.environ.get('ANTHROPIC_API_KEY')
    if not api_key:
        print("\n❌ Error: ANTHROPIC_API_KEY environment variable not set")
        print("   Set it with: export ANTHROPIC_API_KEY='your-key'")
        return 1
    
    try:
        # Step 1: Fetch stories
        stories = fetch_recent_stories(TEST_FEEDS, hours=24)
        
        if not stories:
            print("⚠️  No recent stories found. The feeds may not have content or be unavailable.")
            return 0
        
        # Step 2: Analyze with Claude
        print("="*60)
        print("   Claude Analysis")
        print("="*60)
        
        analysis = analyze_stories_with_claude(stories, api_key)
        
        if not analysis:
            print("❌ Analysis failed")
            return 1
        
        # Display results
        print("\n" + "="*60)
        print("   Results")
        print("="*60)
        print(json.dumps(analysis, indent=2))
        
        print("\n✓ Test completed successfully!")
        return 0
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
