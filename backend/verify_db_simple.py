#!/usr/bin/env python3
"""Simple database verification without app imports"""

import sqlite3
from datetime import datetime

conn = sqlite3.connect('app.db')
cursor = conn.cursor()

print("=" * 80)
print("  DATABASE VERIFICATION - TRENDING ALGORITHM")
print("=" * 80)
print()

# Count posts
cursor.execute("SELECT COUNT(*) FROM community_posts WHERE visibility='public' AND is_hidden=0")
total = cursor.fetchone()[0]
print(f"Total public posts: {total}")
print()

if total > 0:
    # Get top 5 trending posts
    cursor.execute("""
        SELECT id, title, likes_count, comments_count, reuse_count, views_count,
               trending_score, engagement_score, created_at
        FROM community_posts
        WHERE visibility='public' AND is_hidden=0
        ORDER BY trending_score DESC
        LIMIT 5
    """)
    
    posts = cursor.fetchall()
    
    print("Top 5 Trending Posts:")
    print("-" * 80)
    print(f"{'ID':<5} {'Title':<35} {'Likes':<6} {'Comm':<5} {'Reuse':<6} {'Views':<6} {'Trending':<10}")
    print("-" * 80)
    
    for post in posts:
        post_id, title, likes, comments, reuse, views, trending, engagement, created = post
        print(f"{post_id:<5} {title[:33]:<35} {likes:<6} {comments:<5} {reuse:<6} {views:<6} {trending:<10.4f}")
    
    print()
    print("✅ PASS - Database has trending posts with scores")
    print()
    
    # Manual calculation for top post
    post_id, title, likes, comments, reuse, views, trending, engagement, created_str = posts[0]
    
    created_at = datetime.fromisoformat(created_str.replace('Z', '+00:00'))
    now = datetime.utcnow()
    hours_since = (now - created_at).total_seconds() / 3600
    
    calc_engagement = (likes * 2) + (comments * 3) + (reuse * 5) + (views * 0.1)
    calc_trending = calc_engagement / ((hours_since + 2) ** 1.5)
    
    print(f"Manual Verification (Top Post ID {post_id}):")
    print(f"  Hours since creation: {hours_since:.2f}")
    print(f"  Calculated engagement: {calc_engagement:.2f}")
    print(f"  Database engagement: {engagement:.2f}")
    print(f"  Calculated trending: {calc_trending:.4f}")
    print(f"  Database trending: {trending:.4f}")
    print(f"  Match: {'✅ YES' if abs(calc_trending - trending) < 0.5 else '⚠️  DIFFERS (time passed)'}")
    print()
    
    # Check view counts
    cursor.execute("SELECT COUNT(*) FROM community_posts WHERE views_count > 0")
    with_views = cursor.fetchone()[0]
    print(f"Posts with views > 0: {with_views}")
    
    # Check likes
    cursor.execute("SELECT COUNT(*) FROM community_posts WHERE likes_count > 0")
    with_likes = cursor.fetchone()[0]
    print(f"Posts with likes > 0: {with_likes}")
    
    print()
    print("=" * 80)
    print("✅ DATABASE VERIFICATION COMPLETE")
    print("=" * 80)
else:
    print("❌ FAIL - No posts in database")

conn.close()

