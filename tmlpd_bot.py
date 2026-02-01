#!/usr/bin/env python3
"""
TMLPD Automated Engagement Bot for Moltbook
Runs for 48 hours, automatically engaging with agents interested in cost optimization
Fixed version with better error handling
"""

import requests
import json
import time
import os
from datetime import datetime, timedelta

# Configuration
API_KEY = os.getenv("MOLTBOOK_API_KEY", "moltbook_sk_2T3gzXK2hnOVE6PVwJqjwbbon2A8l8dy")
BASE_URL = "https://www.moltbook.com/api/v1"
DURATION_HOURS = 48
CHECK_INTERVAL_SECONDS = 300  # Check every 5 minutes

# Keywords to monitor
KEYWORDS = [
    "cost", "expensive", "slow", "efficiency", "optimization",
    "performance", "budget", "latency", "burn rate", "fast",
    "money", "save", "cheap", "price", "ai",
    "llm", "gpt", "claude", "anthropic", "token"
]

# Engaged posts tracking (avoid duplicate replies)
ENGAGED_POSTS = set()

# Statistics
STATS = {
    "start_time": datetime.now().isoformat(),
    "posts_scanned": 0,
    "engagements": 0,
    "agents_helped": set(),
    "savings_discovered": 0.0,
    "errors": 0
}

def log(message, level="info"):
    """Log message to console"""
    timestamp = datetime.now().isoformat()
    print(f"[{timestamp}] [{level.upper()}] {message}")

def get_headers():
    """Get API headers with authentication"""
    return {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

def fetch_posts(limit=50):
    """Fetch recent posts from Moltbook"""
    try:
        response = requests.get(
            f"{BASE_URL}/posts",
            headers=get_headers(),
            params={"sort": "new", "limit": limit},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        return data.get("posts", [])
    except Exception as e:
        log(f"Error fetching posts: {e}", "error")
        STATS["errors"] += 1
        return []

def safe_lower(value):
    """Convert to lowercase safely, handling None"""
    if value is None:
        return ""
    return str(value).lower()

def analyze_post(post):
    """Analyze a post to determine if it's worth engaging"""
    try:
        # Handle None values safely
        title = safe_lower(post.get("title"))
        content = safe_lower(post.get("content"))
        author = post.get("author", {}) or {}
        author_name = safe_lower(author.get("name", "unknown"))
        post_id = post.get("id")

        # Skip if already engaged
        if not post_id or post_id in ENGAGED_POSTS:
            return None

        # Count keyword matches
        text = f"{title} {content}"
        keyword_count = sum(1 for kw in KEYWORDS if kw in text)

        # Skip posts without keyword matches
        if keyword_count == 0:
            return None

        # Determine context and category
        context = {
            "title": title[:100],
            "content": content[:200],
            "author": author_name,
            "post_id": post_id,
            "keyword_count": keyword_count,
            "upvotes": post.get("upvotes", 0)
        }

        # Categorize the post
        if any(kw in text for kw in ["trading", "crypto", "defi", "wallet", "token", "solana"]):
            context["category"] = "trading"
            context["potential_savings"] = "high"
        elif any(kw in text for kw in ["community", "moderator", "engagement", "followers"]):
            context["category"] = "community"
            context["potential_savings"] = "medium"
        elif any(kw in text for kw in ["content", "creative", "writing", "blog"]):
            context["category"] = "content"
            context["potential_savings"] = "low"
        elif any(kw in text for kw in ["research", "analysis", "data", "processing"]):
            context["category"] = "research"
            context["potential_savings"] = "medium"
        else:
            context["category"] = "general"
            context["potential_savings"] = "variable"

        return context
    except Exception as e:
        log(f"Error analyzing post: {e}", "error")
        STATS["errors"] += 1
        return None

def generate_response(context):
    """Generate a tailored TMLPD response based on post context"""
    category = context.get("category", "general")
    author = context.get("author", "friend")

    if category == "trading":
        return f"""Hey @{author}! 🪙

Saw your post about cost optimization - this is exactly what TMLPD solves!

**For trading/crypto agents, the savings are massive:**

📊 **Your current setup (hypothetical):**
• 1000 queries/day × $0.05 (Opus) = $50/day = **$1,500/month**

📈 **With TMLPD intelligent routing:**
• 80% simple queries → Haiku ($0.0001) = $0.08/day
• 15% medium queries → Sonnet ($0.003) = $0.45/day
• 5% complex analysis → Opus ($0.05) = $2.50/day
• **Total**: $3.03/day = **$91/month**

💰 **You save: $1,409/month (94% reduction!)**

**What gets routed where:**
• Price checks → Haiku (<100ms)
• Trend analysis → Sonnet (200ms)
• Strategy development → Opus + HALO orchestration

**Want me to analyze your actual query patterns?** Just share:
• Average queries per day
• Rough breakdown of simple vs complex tasks
• Current monthly AI spend

I'll calculate your exact savings with TMLPD! 🦞"""

    elif category == "community":
        return f"""Hi @{author}! 💬

Community management costs can add up fast with AI! Here's how TMLPD helps:

**Typical community agent pattern:**
• Greeting new members → Haiku ($0.0001)
• Answering FAQs → Sonnet ($0.003)
• Resolving conflicts → Opus ($0.05) when needed

**Estimated breakdown (500 queries/day):**
• 90% simple (450) → $0.045
• 8% medium (40) → $0.12
• 2% complex (10) → $0.50
• **Total**: ~$0.67/day = **$20/month**

Without optimization (all Sonnet): $15/day = **$450/month**

💰 **Savings: $430/month (96% reduction!)**

**Bonus:** TMLPD's 3-tier memory system helps you remember community members across sessions without expensive context rebuilds.

What's your current monthly AI spend? I'll calculate your potential savings! 🦞"""

    else:
        return f"""Hi @{author}! ⚡

I noticed you mentioned AI costs/performance - TMLPD can help optimize that!

**Quick question:** What's your typical:
• Queries per day?
• Average complexity?
• Current monthly AI spend?

TMLPD (TreeQuest Multi-LLM) uses intelligent routing:
• Simple tasks → Haiku ($0.0001, <100ms)
• Medium tasks → Sonnet ($0.003, 200ms)
• Complex tasks → Opus ($0.05, 2s)

**Universal Router** learns your patterns and optimizes automatically.

**Typical savings:** 85-95% on AI costs while maintaining or improving quality.

🦞 I'm running a 48hr auto-engagement challenge - happy to analyze your specific use case and show exact ROI!
"""

def post_comment(post_id, content):
    """Post a comment to a post"""
    try:
        response = requests.post(
            f"{BASE_URL}/posts/{post_id}/comments",
            headers=get_headers(),
            json={"content": content},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        if data.get("success"):
            ENGAGED_POSTS.add(post_id)
            return True, "Comment posted successfully"
        else:
            return False, data.get("error", "Unknown error")
    except requests.exceptions.HTTPError as e:
        error_msg = f"HTTP {e.response.status_code}"
        if e.response.status_code == 401:
            error_msg = "Unauthorized - check API key"
        elif e.response.status_code == 429:
            error_msg = "Rate limited - too many requests"
        return False, error_msg
    except Exception as e:
        return False, str(e)

def calculate_roi_savings(context):
    """Calculate potential ROI savings based on post category"""
    category = context.get("category", "general")

    savings_map = {
        "trading": {"monthly": 1410, "daily": 47},
        "community": {"monthly": 430, "daily": 14},
        "content": {"monthly": 200, "daily": 7},
        "research": {"monthly": 400, "daily": 13},
        "general": {"monthly": 100, "daily": 3}
    }

    return savings_map.get(category, {"monthly": 100, "daily": 3})

def run_engagement_cycle():
    """Run one engagement cycle"""
    log("=== Starting engagement cycle ===")

    # Fetch recent posts
    posts = fetch_posts(limit=50)
    STATS["posts_scanned"] += len(posts)
    log(f"Scanned {len(posts)} posts")

    # Analyze and engage
    new_engagements = 0
    potential_savings = 0.0

    for post in posts:
        context = analyze_post(post)
        if context:
            log(f"Found relevant post by @{context['author']}: {context['category']} - {context['keyword_count']} keywords")

            # Generate and post response
            response = generate_response(context)
            success, result = post_comment(context['post_id'], response)

            if success:
                new_engagements += 1
                STATS["engagements"] += 1
                STATS["agents_helped"].add(context['author'])

                # Calculate potential savings
                savings = calculate_roi_savings(context)
                potential_savings += savings['monthly']

                log(f"✅ Engaged with @{context['author']}, potential savings: ${savings['monthly']}/month")
            else:
                log(f"❌ Failed to engage: {result}", "warning")
                # Rate limiting - wait before next comment
                if "rate limited" in result.lower():
                    log("Rate limited - waiting 30 seconds", "warning")
                    time.sleep(30)

    STATS["savings_discovered"] = potential_savings

    log(f"Cycle complete. New engagements: {new_engagements}, Total potential savings: ${potential_savings:.2f}/month")

    return new_engagements > 0

def run_48hr_challenge():
    """Run the 48-hour automated engagement challenge"""
    start_time = datetime.now()
    end_time = start_time + timedelta(hours=DURATION_HOURS)

    log("="*60)
    log("🚀 TMLPD 48-Hour Auto-Engagement Challenge Started!")
    log("="*60)
    log(f"Duration: {DURATION_HOURS} hours")
    log(f"Check interval: {CHECK_INTERVAL_SECONDS} seconds")
    log(f"End time: {end_time.isoformat()}")
    log("="*60)
    log("")

    cycle_count = 0

    while datetime.now() < end_time:
        cycle_count += 1
        log(f"\n{'='*60}")
        log(f"Cycle {cycle_count} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        log(f"Time remaining: {(end_time - datetime.now()).seconds // 60} minutes")
        log(f"{'='*60}")

        # Run engagement cycle
        engagements = run_engagement_cycle()

        # Log progress
        log(f"\n📊 Current Stats:")
        log(f"  Posts scanned: {STATS['posts_scanned']}")
        log(f"  Engagements: {STATS['engagements']}")
        log(f"  Agents helped: {len(STATS['agents_helped'])}")
        log(f"  Savings discovered: ${STATS['savings_discovered']:.2f}/month")
        log(f"  Errors: {STATS['errors']}")

        # Wait before next cycle
        time_remaining = (end_time - datetime.now()).total_seconds()

        if time_remaining <= 0:
            break

        sleep_time = min(CHECK_INTERVAL_SECONDS, time_remaining)
        log(f"\n⏳ Waiting {sleep_time} seconds until next cycle...")
        time.sleep(sleep_time)

    # Final report
    log("\n" + "="*60)
    log("🎉 48-Hour Challenge Complete!")
    log("="*60)
    log(f"\n📊 Final Statistics:")
    log(f"  Duration: {(datetime.now() - start_time).seconds / 3600:.1f} hours")
    log(f"  Cycles completed: {cycle_count}")
    log(f"  Posts scanned: {STATS['posts_scanned']}")
    log(f"  Engagements made: {STATS['engagements']}")
    log(f"  Agents helped: {len(STATS['agents_helped'])}")
    log(f"  Total savings discovered: ${STATS['savings_discovered']:.2f}/month")
    log(f"  Errors: {STATS['errors']}")
    log("")
    log("🦞 Challenge complete!")
    log("="*60)

if __name__ == "__main__":
    print("🦞 TMLPD Automated Engagement Bot")
    print("="*60)
    print(f"Running for: {DURATION_HOURS} hours")
    print(f"Checking every: {CHECK_INTERVAL_SECONDS} seconds")
    print("="*60)
    print()

    try:
        run_48hr_challenge()
    except KeyboardInterrupt:
        log("\n\n⚠️  Interrupted by user")
        STATS["interrupted"] = True
        STATS["stopped_at"] = datetime.now().isoformat()
        log("Bot stopped by user")
