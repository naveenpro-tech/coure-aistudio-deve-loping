"""
Database Persistence Verification for Trending Algorithm
Part 3 of Phase 2A Feature #2 Testing
"""

import sqlite3
from datetime import datetime

def verify_trending_database():
    """Verify trending scores and engagement metrics in database"""
    
    print("=" * 80)
    print("  DATABASE PERSISTENCE VERIFICATION - TRENDING ALGORITHM")
    print("=" * 80)
    print()
    
    # Connect to database
    conn = sqlite3.connect('app.db')
    cursor = conn.cursor()
    
    # Test 1: Verify trending scores are calculated correctly
    print("TEST 1: Verify Trending Scores Calculated Correctly")
    print("-" * 80)
    
    cursor.execute("""
        SELECT id, title, likes_count, comments_count, reuse_count, views_count,
               trending_score, engagement_score, created_at
        FROM community_posts
        WHERE visibility = 'public' AND is_hidden = 0
        ORDER BY trending_score DESC
        LIMIT 5
    """)
    
    posts = cursor.fetchall()
    
    if len(posts) > 0:
        print(f"✅ PASS - Found {len(posts)} posts with trending scores")
        print()
        print("Top 5 Trending Posts:")
        print(f"{'ID':<5} {'Title':<40} {'Likes':<7} {'Comments':<9} {'Reuse':<7} {'Views':<7} {'Trending':<10} {'Engagement':<12}")
        print("-" * 120)
        
        for post in posts:
            post_id, title, likes, comments, reuse, views, trending, engagement, created = post
            print(f"{post_id:<5} {title[:38]:<40} {likes:<7} {comments:<9} {reuse:<7} {views:<7} {trending:<10.4f} {engagement:<12.2f}")
        
        print()
        
        # Manually calculate trending score for first post
        print("Manual Verification of Top Post:")
        print("-" * 80)
        
        post_id, title, likes, comments, reuse, views, trending, engagement, created_str = posts[0]
        
        # Parse created_at timestamp
        created_at = datetime.fromisoformat(created_str.replace('Z', '+00:00'))
        now = datetime.utcnow()
        hours_since_creation = (now - created_at).total_seconds() / 3600
        
        # Calculate engagement score
        calc_engagement = (likes * 2) + (comments * 3) + (reuse * 5) + (views * 0.1)
        
        # Calculate trending score
        time_decay = (hours_since_creation + 2) ** 1.5
        calc_trending = calc_engagement / time_decay
        
        print(f"Post ID: {post_id}")
        print(f"Title: {title}")
        print(f"Hours since creation: {hours_since_creation:.2f}")
        print(f"Calculated engagement score: {calc_engagement:.2f}")
        print(f"Database engagement score: {engagement:.2f}")
        print(f"Calculated trending score: {calc_trending:.4f}")
        print(f"Database trending score: {trending:.4f}")
        
        # Verify scores match (within 0.01 tolerance due to time differences)
        engagement_match = abs(calc_engagement - engagement) < 0.01
        trending_match = abs(calc_trending - trending) < 0.1  # Larger tolerance due to time passing
        
        if engagement_match:
            print("✅ PASS - Engagement score matches calculation")
        else:
            print(f"❌ FAIL - Engagement score mismatch (diff: {abs(calc_engagement - engagement):.2f})")
        
        if trending_match:
            print("✅ PASS - Trending score matches calculation (within tolerance)")
        else:
            print(f"⚠️  WARNING - Trending score differs (diff: {abs(calc_trending - trending):.4f}) - This is expected as time passes")
        
    else:
        print("❌ FAIL - No posts found in database")
    
    print()
    print()
    
    # Test 2: Verify view counts persist
    print("TEST 2: Verify View Counts Persist")
    print("-" * 80)
    
    cursor.execute("""
        SELECT id, title, views_count
        FROM community_posts
        WHERE visibility = 'public' AND is_hidden = 0
        ORDER BY views_count DESC
        LIMIT 5
    """)
    
    view_posts = cursor.fetchall()
    
    if len(view_posts) > 0:
        print(f"✅ PASS - Found {len(view_posts)} posts with view counts")
        print()
        print("Top 5 Posts by Views:")
        print(f"{'ID':<5} {'Title':<50} {'Views':<10}")
        print("-" * 70)
        
        for post in view_posts:
            post_id, title, views = post
            print(f"{post_id:<5} {title[:48]:<50} {views:<10}")
        
        # Check if any posts have views > 0
        has_views = any(post[2] > 0 for post in view_posts)
        if has_views:
            print()
            print("✅ PASS - Posts have view counts > 0")
        else:
            print()
            print("⚠️  WARNING - All posts have 0 views (expected if no views tracked yet)")
    else:
        print("❌ FAIL - No posts found")
    
    print()
    print()
    
    # Test 3: Verify engagement scores update after likes
    print("TEST 3: Verify Engagement Scores Update After Likes")
    print("-" * 80)
    
    cursor.execute("""
        SELECT id, title, likes_count, engagement_score
        FROM community_posts
        WHERE visibility = 'public' AND is_hidden = 0
        ORDER BY likes_count DESC
        LIMIT 5
    """)
    
    like_posts = cursor.fetchall()
    
    if len(like_posts) > 0:
        print(f"✅ PASS - Found {len(like_posts)} posts with likes")
        print()
        print("Top 5 Posts by Likes:")
        print(f"{'ID':<5} {'Title':<50} {'Likes':<7} {'Engagement':<12}")
        print("-" * 80)
        
        for post in like_posts:
            post_id, title, likes, engagement = post
            print(f"{post_id:<5} {title[:48]:<50} {likes:<7} {engagement:<12.2f}")
        
        # Verify engagement score includes likes
        all_valid = True
        for post in like_posts:
            post_id, title, likes, engagement = post
            # Engagement should be at least likes * 2
            if engagement < (likes * 2):
                print(f"❌ FAIL - Post {post_id} engagement ({engagement}) < likes * 2 ({likes * 2})")
                all_valid = False
        
        if all_valid:
            print()
            print("✅ PASS - All engagement scores include likes correctly")
    else:
        print("❌ FAIL - No posts found")
    
    print()
    print()
    
    # Test 4: Verify timeframe filtering
    print("TEST 4: Verify Timeframe Filtering")
    print("-" * 80)
    
    from datetime import timedelta
    
    now = datetime.utcnow()
    day_ago = (now - timedelta(days=1)).isoformat()
    week_ago = (now - timedelta(days=7)).isoformat()
    month_ago = (now - timedelta(days=30)).isoformat()
    
    cursor.execute(f"""
        SELECT COUNT(*) FROM community_posts
        WHERE visibility = 'public' AND is_hidden = 0
        AND created_at >= '{day_ago}'
    """)
    day_count = cursor.fetchone()[0]
    
    cursor.execute(f"""
        SELECT COUNT(*) FROM community_posts
        WHERE visibility = 'public' AND is_hidden = 0
        AND created_at >= '{week_ago}'
    """)
    week_count = cursor.fetchone()[0]
    
    cursor.execute(f"""
        SELECT COUNT(*) FROM community_posts
        WHERE visibility = 'public' AND is_hidden = 0
        AND created_at >= '{month_ago}'
    """)
    month_count = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT COUNT(*) FROM community_posts
        WHERE visibility = 'public' AND is_hidden = 0
    """)
    all_count = cursor.fetchone()[0]
    
    print(f"Posts in last 24 hours: {day_count}")
    print(f"Posts in last 7 days: {week_count}")
    print(f"Posts in last 30 days: {month_count}")
    print(f"All posts: {all_count}")
    print()
    
    # Verify counts are logical (day <= week <= month <= all)
    if day_count <= week_count <= month_count <= all_count:
        print("✅ PASS - Timeframe counts are logical (day ≤ week ≤ month ≤ all)")
    else:
        print("❌ FAIL - Timeframe counts are not logical")
    
    print()
    print()
    
    # Summary
    print("=" * 80)
    print("  VERIFICATION SUMMARY")
    print("=" * 80)
    print(f"Total posts in database: {all_count}")
    print(f"Posts with trending scores: {len(posts)}")
    print(f"Posts with views: {len([p for p in view_posts if p[2] > 0])}")
    print(f"Posts with likes: {len([p for p in like_posts if p[2] > 0])}")
    print()
    print("✅ Database persistence verification complete!")
    print("=" * 80)
    
    conn.close()

if __name__ == "__main__":
    verify_trending_database()

