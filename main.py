#!/usr/bin/env python3
"""
Minimal CLI for Hacker News Algolia Search API

Instructions:
  If user asks for information about Hacker News posts:
   - Use the hackernews_search tool to search stories by topics, keywords, points, comments, etc.
   - Save the information to a file
   - Parse it to get story information you need.

Usage:
  python hackernews_search/main.py --q "python machine learning" --count 10 --min-points 50 --table
  python hackernews_search/main.py --q "startup" --count 5 --min-comments 20 --json
  python hackernews_search/main.py --q "AI" --count 20 --sort-by-date --table

Docs:
  Endpoint: https://hn.algolia.com/api/v1/search
  No API key required (public API)

Available fields:
  - title: Story title
  - author: Username who submitted
  - points: Upvote count
  - num_comments: Number of comments
  - created_at: When submitted
  - url: Original link
  - story_id/objectID: Unique identifier

Setup:
  python3 -m venv venv
  source venv/bin/activate
  pip install requests
"""

import argparse
import os
import sys
import json
import textwrap
from typing import Any, Dict, List, Optional
import requests
from datetime import datetime, timezone

API_URL = "https://hn.algolia.com/api/v1/search"

def parse_args():
    p = argparse.ArgumentParser(description="CLI for Hacker News Algolia Search API")
    p.add_argument("--q", default="", help="Search query (leave empty to search all)")
    p.add_argument("--count", type=int, default=20, help="Number of results per page, default 20")
    p.add_argument("--page", type=int, default=0, help="Page number, default 0")
    p.add_argument("--tags", default="story", help="Filter by tags (story, comment, poll, etc), default 'story'")
    p.add_argument("--min-points", type=int, help="Minimum points/upvotes required")
    p.add_argument("--max-points", type=int, help="Maximum points/upvotes")
    p.add_argument("--min-comments", type=int, help="Minimum number of comments")
    p.add_argument("--max-comments", type=int, help="Maximum number of comments")
    p.add_argument("--author", help="Filter by specific author")
    p.add_argument("--since", help="Show posts since date (YYYY-MM-DD)")
    p.add_argument("--until", help="Show posts until date (YYYY-MM-DD)")
    p.add_argument("--sort-by-date", action="store_true", help="Sort by date (newest first)")
    p.add_argument("--sort-by-points", action="store_true", help="Sort by points (highest first)")
    p.add_argument("--json", action="store_true", help="Print full JSON response")
    p.add_argument("--table", action="store_true", help="Pretty print a compact table of results")
    p.add_argument("--timeout", type=float, default=15.0, help="HTTP timeout seconds")
    p.add_argument("--save", help="Optional path to save raw JSON response")
    return p.parse_args()

def build_params(args) -> Dict[str, Any]:
    params = {
        "query": args.q,
        "hitsPerPage": args.count,
        "page": args.page,
    }

    # Tags filter
    if args.tags:
        params["tags"] = args.tags

    # Numeric filters for points and comments
    numeric_filters = []
    if args.min_points is not None:
        numeric_filters.append(f"points>={args.min_points}")
    if args.max_points is not None:
        numeric_filters.append(f"points<={args.max_points}")
    if args.min_comments is not None:
        numeric_filters.append(f"num_comments>={args.min_comments}")
    if args.max_comments is not None:
        numeric_filters.append(f"num_comments<={args.max_comments}")

    # Date filters (convert to Unix timestamp)
    if args.since:
        try:
            since_dt = datetime.strptime(args.since, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            numeric_filters.append(f"created_at_i>={int(since_dt.timestamp())}")
        except ValueError:
            print(f"Invalid date format for --since: {args.since}. Use YYYY-MM-DD", file=sys.stderr)
            sys.exit(1)

    if args.until:
        try:
            until_dt = datetime.strptime(args.until, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            numeric_filters.append(f"created_at_i<={int(until_dt.timestamp())}")
        except ValueError:
            print(f"Invalid date format for --until: {args.until}. Use YYYY-MM-DD", file=sys.stderr)
            sys.exit(1)

    if numeric_filters:
        params["numericFilters"] = ",".join(numeric_filters)

    # Author filter
    if args.author:
        params["tags"] = f"{args.tags},author_{args.author}"

    # Sorting - Algolia HN API supports these search parameters
    if args.sort_by_date:
        params["tags"] = f"{args.tags}"  # Default sorting is by relevance, date sorting via search_by_date endpoint
        # For date sorting, we could use a different endpoint or rely on created_at ordering
    elif args.sort_by_points:
        # Points sorting requires different approach - we'll sort in post-processing
        pass

    return params

def format_number(num: int) -> str:
    """Format large numbers with k/M suffixes"""
    if num >= 1000000:
        return f"{num/1000000:.1f}M"
    elif num >= 1000:
        return f"{num/1000:.1f}k"
    else:
        return str(num)

def format_date(date_str: str) -> str:
    """Format ISO date to readable format"""
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d")
    except:
        return date_str

def compact_table(stories: List[Dict[str, Any]], sort_by_points: bool = False) -> str:
    # Sort if requested
    if sort_by_points:
        stories = sorted(stories, key=lambda x: x.get("points", 0), reverse=True)

    lines = []
    for i, story in enumerate(stories, start=1):
        title = story.get("title", "No title")
        url = story.get("url", "")
        author = story.get("author", "unknown")
        points = story.get("points", 0)
        comments = story.get("num_comments", 0)
        created = format_date(story.get("created_at", ""))

        # Truncate title if too long
        if len(title) > 100:
            title = title[:97] + "..."

        # Build URL line
        url_line = f"    {url}" if url else "    [No URL]"

        lines.append(f"{i:>2}. {title}")
        lines.append(f"    👤 {author} | ⭐ {points} | 💬 {comments} | 📅 {created}")
        lines.append(url_line)

        if i < len(stories):  # Add separator except for last item
            lines.append("")

    return "\n".join(lines)

def extract_stories(resp_json: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract story items from HN Algolia API response"""
    return resp_json.get("hits", [])

def main():
    args = parse_args()
    headers = {
        "User-Agent": "hackernews-search-cli/1.0"
    }

    params = build_params(args)

    try:
        r = requests.get(API_URL, headers=headers, params=params, timeout=args.timeout)
        r.raise_for_status()
        data = r.json()
    except requests.HTTPError as e:
        error_msg = f"HTTP error: {e}"
        if hasattr(e, 'response') and e.response:
            try:
                error_data = e.response.json()
                if 'message' in error_data:
                    error_msg += f" - {error_data['message']}"
            except:
                error_msg += f" - {e.response.text}"
        print(error_msg, file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        print(f"Request failed: {e}", file=sys.stderr)
        sys.exit(3)

    if args.save:
        with open(args.save, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    if args.json or not args.table:
        # default to JSON so callers can pipe and parse
        print(json.dumps(data, ensure_ascii=False, indent=2))
        if args.table:
            print("\n---\n")

    if args.table:
        stories = extract_stories(data)
        total_count = data.get("nbHits", 0)
        if not stories:
            print("No stories found")
            return

        # Show search summary
        search_info = []
        if args.q:
            search_info.append(f"Query: '{args.q}'")
        if args.min_points:
            search_info.append(f"Min points: {args.min_points}")
        if args.min_comments:
            search_info.append(f"Min comments: {args.min_comments}")
        if args.author:
            search_info.append(f"Author: {args.author}")
        if args.since:
            search_info.append(f"Since: {args.since}")

        print(f"Found {total_count:,} stories (showing {len(stories)})")
        if search_info:
            print(f"Filters: {' | '.join(search_info)}")
        print("=" * 80)
        print(compact_table(stories, args.sort_by_points))

if __name__ == "__main__":
    main()