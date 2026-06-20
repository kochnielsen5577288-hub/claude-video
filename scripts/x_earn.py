#!/usr/bin/env python3
"""x-earn: Generate a monetization roadmap for X (Twitter) creators.

Outputs a structured markdown report covering niche analysis, revenue streams,
content strategy, and a 30/60/90-day action plan. Optionally accepts X video
URLs to include competitive analysis via /watch.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date


MONETIZATION_STREAMS = {
    "ads_revenue": {
        "name": "X Ads Revenue Sharing",
        "min_followers": 500,
        "min_impressions": 5_000_000,
        "avg_rpm": "$1-3",
        "best_for": ["entertainment", "news", "sports", "politics", "viral"],
        "time_to_earn": "3-6 months",
    },
    "subscriptions": {
        "name": "X Premium Subscriptions",
        "min_followers": 500,
        "avg_revenue": "$3-30/subscriber/month",
        "best_for": ["education", "finance", "business", "creator", "niche-expert"],
        "time_to_earn": "1-3 months",
    },
    "sponsored_posts": {
        "name": "Brand Sponsorships",
        "min_followers": 1_000,
        "avg_revenue": "$50-500/post (micro), $500-10k (macro)",
        "best_for": ["lifestyle", "tech", "finance", "health", "education"],
        "time_to_earn": "2-4 months",
    },
    "digital_products": {
        "name": "Digital Products (eBooks, Templates, Courses)",
        "min_followers": 500,
        "avg_revenue": "$7-497/product",
        "best_for": ["education", "finance", "marketing", "business", "creator"],
        "time_to_earn": "1-2 months",
    },
    "services": {
        "name": "Services (Consulting, Coaching, Freelancing)",
        "min_followers": 200,
        "avg_revenue": "$100-5000/client",
        "best_for": ["any"],
        "time_to_earn": "0-1 month",
    },
    "affiliate": {
        "name": "Affiliate Marketing",
        "min_followers": 300,
        "avg_commission": "5-50% per sale",
        "best_for": ["tech", "finance", "marketing", "saas", "education"],
        "time_to_earn": "1-2 months",
    },
    "community": {
        "name": "Paid Community (Discord, Circle, Skool)",
        "min_followers": 1_000,
        "avg_revenue": "$9-99/member/month",
        "best_for": ["education", "finance", "fitness", "creator", "business"],
        "time_to_earn": "2-4 months",
    },
    "newsletter": {
        "name": "Paid Newsletter",
        "min_followers": 500,
        "avg_revenue": "$5-20/subscriber/month",
        "best_for": ["news", "finance", "tech", "marketing", "niche-expert"],
        "time_to_earn": "2-3 months",
    },
}

CONTENT_PILLARS_BY_NICHE = {
    "finance": ["market insights", "personal finance tips", "investment breakdowns", "economic news", "financial mistakes to avoid"],
    "tech": ["product reviews", "how-to tutorials", "industry news", "tool comparisons", "career advice"],
    "education": ["quick lessons", "myth busting", "study tips", "career guides", "skill breakdowns"],
    "marketing": ["campaign teardowns", "growth case studies", "copywriting tips", "trend analysis", "tool reviews"],
    "business": ["founder stories", "startup lessons", "business models", "productivity systems", "mindset"],
    "health": ["workout tips", "nutrition breakdowns", "mental health", "habit stacks", "research summaries"],
    "creator": ["behind-the-scenes", "growth milestones", "content strategy", "monetization breakdowns", "tool stack"],
    "default": ["opinion threads", "how-to guides", "listicles", "case studies", "industry news"],
}

HOOK_TEMPLATES = [
    "I went from {start} to {end} in {timeframe}. Here's exactly how:",
    "{number} things I wish I knew before starting {niche}:",
    "Most {niche} advice is wrong. Here's what actually works:",
    "I made ${amount} with {niche} last month. Full breakdown (screenshots included):",
    "The {niche} playbook no one talks about:",
    "Stop doing {bad_thing}. Do this instead:",
    "Why 95% of {niche} creators fail (and how to be in the 5%):",
    "{famous_person} strategy I stole to grow my {niche} account:",
]

POSTING_SCHEDULE = {
    "starter": {"posts_per_day": 2, "threads_per_week": 3, "engagement_time_min": 30},
    "growth": {"posts_per_day": 3, "threads_per_week": 5, "engagement_time_min": 45},
    "scale": {"posts_per_day": 5, "threads_per_week": 7, "engagement_time_min": 60},
}


def format_number(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.1f}K"
    return str(n)


def get_stage(followers: int) -> str:
    if followers < 1_000:
        return "starter"
    if followers < 10_000:
        return "growth"
    return "scale"


def recommend_streams(niche: str, followers: int) -> list[dict]:
    niche_lower = niche.lower()
    eligible = []
    for key, stream in MONETIZATION_STREAMS.items():
        min_f = stream.get("min_followers", 0)
        if followers < min_f:
            continue
        best_for = stream.get("best_for", [])
        if "any" in best_for or any(b in niche_lower for b in best_for):
            eligible.append({"key": key, **stream})
    eligible.sort(key=lambda s: s.get("min_followers", 0))
    return eligible


def get_content_pillars(niche: str) -> list[str]:
    niche_lower = niche.lower()
    for key, pillars in CONTENT_PILLARS_BY_NICHE.items():
        if key in niche_lower or niche_lower in key:
            return pillars
    return CONTENT_PILLARS_BY_NICHE["default"]


def estimate_monthly_revenue(followers: int, streams: list[dict]) -> dict:
    low = 0
    high = 0

    for stream in streams:
        key = stream["key"]
        if key == "ads_revenue" and followers >= 10_000:
            # ~$1-3 RPM on ~1M impressions for 10k followers
            monthly_impressions = followers * 100
            low += (monthly_impressions / 1000) * 1
            high += (monthly_impressions / 1000) * 3
        elif key == "subscriptions":
            # 1-3% conversion at $5/month
            subs = followers * 0.01
            low += subs * 3
            high += subs * 10
        elif key == "sponsored_posts":
            if followers >= 10_000:
                low += 500
                high += 5_000
            elif followers >= 1_000:
                low += 50
                high += 500
        elif key == "digital_products":
            # 0.5% conversion of audience at $27 avg
            low += followers * 0.005 * 10
            high += followers * 0.01 * 50
        elif key == "services":
            low += 200
            high += 2_000
        elif key == "affiliate":
            low += followers * 0.001 * 10
            high += followers * 0.005 * 30
        elif key == "community":
            members = max(5, followers * 0.005)
            low += members * 9
            high += members * 49
        elif key == "newsletter":
            subs = followers * 0.05
            low += subs * 5
            high += subs * 15

    return {"low": int(low), "high": int(high)}


def build_30_day_plan(followers: int, streams: list[dict], niche: str) -> list[dict]:
    stage = get_stage(followers)
    schedule = POSTING_SCHEDULE[stage]
    pillars = get_content_pillars(niche)

    weeks = [
        {
            "week": 1,
            "theme": "Foundation & Positioning",
            "tasks": [
                f"Write pinned thread: your story + what you'll teach about {niche}",
                f"Post {schedule['posts_per_day']} times/day using the top 3 content pillars: {', '.join(pillars[:3])}",
                f"Spend {schedule['engagement_time_min']}min/day replying to top accounts in {niche}",
                "Optimize bio: clear niche, social proof, CTA to your best content",
                "Identify 10 X accounts in your niche with 10k-100k followers to model",
            ],
        },
        {
            "week": 2,
            "theme": "Audience Building",
            "tasks": [
                f"Launch first long-form thread ({niche} guide, case study, or story)",
                "Post 1 viral hook format daily (question, controversial take, or number list)",
                f"Start {schedule['threads_per_week']} threads/week minimum",
                "Set up a simple lead magnet (free checklist, template, or guide)",
                "Begin DM outreach to micro-influencers for collaboration or shoutouts",
            ],
        },
        {
            "week": 3,
            "theme": "Monetization Setup",
            "tasks": [
                (
                    "Enable X Premium Subscriptions and post 1 subscriber-only piece"
                    if any(s["key"] == "subscriptions" for s in streams)
                    else f"Create and launch first digital product (aim for ${niche} starter kit)"
                ),
                "Set up affiliate links for 2-3 products you already use and recommend",
                "Write and pin a 'work with me' or services thread",
                "Create a simple landing page or Gumroad/Lemonsqueezy storefront",
                "Post first 'behind the scenes' of your monetization journey",
            ],
        },
        {
            "week": 4,
            "theme": "Scale & Systematize",
            "tasks": [
                "Do a public income report or milestone post (builds trust and virality)",
                "Batch-create 2 weeks of content in one session",
                "Analyze your top 5 posts — double down on what worked",
                "Reach out to 3 brands in your niche for sponsored posts",
                "Set up a weekly review: follower growth, impressions, revenue, DMs converted",
            ],
        },
    ]
    return weeks


def print_report(
    niche: str,
    followers: int,
    monthly_goal: int,
    streams: list[dict],
    video_urls: list[str],
) -> None:
    stage = get_stage(followers)
    schedule = POSTING_SCHEDULE[stage]
    pillars = get_content_pillars(niche)
    revenue_est = estimate_monthly_revenue(followers, streams)
    today = date.today().strftime("%B %d, %Y")

    print()
    print("# X Monetization Roadmap")
    print()
    print(f"- **Niche:** {niche}")
    print(f"- **Current followers:** {format_number(followers)}")
    print(f"- **Stage:** {stage.capitalize()}")
    print(f"- **Monthly revenue goal:** ${monthly_goal:,}")
    print(f"- **Generated:** {today}")
    print()

    if revenue_est["high"] > 0:
        print("## Revenue Potential (Current Audience)")
        print()
        print(
            f"With {format_number(followers)} followers in the **{niche}** niche, "
            f"realistic monthly revenue using the recommended streams below:"
        )
        print()
        print(f"| Scenario | Monthly Revenue |")
        print(f"|----------|----------------|")
        print(f"| Conservative | ${revenue_est['low']:,} |")
        print(f"| Realistic | ${(revenue_est['low'] + revenue_est['high']) // 2:,} |")
        print(f"| Optimistic | ${revenue_est['high']:,} |")
        print()
        gap = monthly_goal - (revenue_est["low"] + revenue_est["high"]) // 2
        if gap > 0:
            print(
                f"> **Gap to goal:** ~${gap:,}/month. "
                "Growing to the next follower milestone will close this — see the 60/90-day plan below."
            )
        else:
            print(
                f"> You're on track to hit ${monthly_goal:,}/month with your current audience "
                "once you activate these streams."
            )
        print()

    print("## Recommended Monetization Stack")
    print()
    if not streams:
        print(
            "_You're pre-monetization threshold on most streams. Focus on hitting 500 followers first — "
            "that unlocks Subscriptions and Ads Revenue Sharing._"
        )
        print()
    else:
        print("Prioritized by speed-to-revenue for your current stage:")
        print()
        for i, stream in enumerate(streams, 1):
            avg = stream.get("avg_revenue") or stream.get("avg_rpm") or stream.get("avg_commission") or ""
            time_to = stream.get("time_to_earn", "varies")
            print(f"### {i}. {stream['name']}")
            if avg:
                print(f"- **Earning potential:** {avg}")
            print(f"- **Time to first revenue:** {time_to}")
            if stream.get("min_followers"):
                print(f"- **Minimum followers:** {format_number(stream['min_followers'])}")
            print()

    print("## Content Strategy")
    print()
    print(f"**Stage:** {stage.capitalize()} — {schedule['posts_per_day']} posts/day, "
          f"{schedule['threads_per_week']} threads/week, "
          f"{schedule['engagement_time_min']}min/day engagement")
    print()
    print("### Content Pillars")
    print()
    for pillar in pillars:
        print(f"- {pillar.title()}")
    print()

    print("### Hook Templates That Convert")
    print()
    print("Copy and adapt these for your posts:")
    print()
    for template in HOOK_TEMPLATES[:5]:
        print(f"- `{template}`")
    print()

    print("### Optimal Posting Times (UTC)")
    print()
    print("| Day | Best Times |")
    print("|-----|------------|")
    print("| Mon-Thu | 08:00, 12:00, 17:00 |")
    print("| Fri | 08:00, 13:00 |")
    print("| Sat-Sun | 10:00, 15:00 |")
    print()

    print("## 30-Day Action Plan")
    print()
    weeks = build_30_day_plan(followers, streams, niche)
    for week in weeks:
        print(f"### Week {week['week']}: {week['theme']}")
        print()
        for task in week["tasks"]:
            print(f"- [ ] {task}")
        print()

    print("## 60/90-Day Growth Targets")
    print()
    next_milestone = 1_000 if followers < 1_000 else 10_000 if followers < 10_000 else 100_000
    print(f"| Timeframe | Follower Goal | Revenue Target |")
    print(f"|-----------|---------------|----------------|")
    print(f"| 30 days | {format_number(followers + max(200, followers // 5))} | ${max(100, revenue_est['low']):,} |")
    print(f"| 60 days | {format_number(followers + max(500, followers // 3))} | ${max(300, revenue_est['low'] * 2):,} |")
    print(f"| 90 days | {format_number(min(next_milestone, followers + max(1000, followers)))} | ${monthly_goal:,} |")
    print()

    if video_urls:
        print("## Competitive Video Analysis")
        print()
        print(
            "The following X videos will be analyzed with `/watch` to extract "
            "hooks, structure, and monetization signals:"
        )
        print()
        for url in video_urls:
            print(f"- {url}")
        print()
        print(
            "_Run `/watch <url> what hook do they use, how do they structure the CTA, "
            "and what monetization signals are present?` for each URL above._"
        )
        print()

    print("## Key Metrics to Track Weekly")
    print()
    print("| Metric | Why It Matters |")
    print("|--------|----------------|")
    print("| Follower growth rate | Velocity signal — slow means content or engagement needs work |")
    print("| Impressions per post | Reach ceiling — viral posts pull up your average |")
    print("| Profile visits | Intent signal — high visits = strong bio conversion opportunity |")
    print("| Link clicks / DMs | Revenue signal — measures how well your CTA converts |")
    print("| Subscriber/buyer count | Bottom line — the number that actually pays you |")
    print()

    print("---")
    print(
        "_Generated by `/x-earn` — part of [claude-video](https://github.com/bradautomates/claude-video). "
        "Combine with `/watch <x-video-url>` to analyze competitor content._"
    )


def main() -> int:
    ap = argparse.ArgumentParser(
        prog="x-earn",
        description="Generate a monetization roadmap for X (Twitter) creators.",
    )
    ap.add_argument("niche", help="Your content niche (e.g. 'finance', 'marketing', 'fitness')")
    ap.add_argument(
        "--followers",
        type=int,
        default=0,
        help="Current follower count (default: 0)",
    )
    ap.add_argument(
        "--goal",
        type=int,
        default=1_000,
        help="Monthly revenue goal in USD (default: 1000)",
    )
    ap.add_argument(
        "--videos",
        nargs="*",
        default=[],
        help="X video URLs to include in competitive analysis",
    )
    ap.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output structured JSON instead of markdown",
    )
    args = ap.parse_args()

    streams = recommend_streams(args.niche, args.followers)

    if args.as_json:
        revenue_est = estimate_monthly_revenue(args.followers, streams)
        output = {
            "niche": args.niche,
            "followers": args.followers,
            "stage": get_stage(args.followers),
            "monthly_goal": args.goal,
            "recommended_streams": [s["key"] for s in streams],
            "revenue_estimate": revenue_est,
            "content_pillars": get_content_pillars(args.niche),
            "video_urls": args.videos,
        }
        print(json.dumps(output, indent=2))
        return 0

    print_report(
        niche=args.niche,
        followers=args.followers,
        monthly_goal=args.goal,
        streams=streams,
        video_urls=args.videos or [],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
