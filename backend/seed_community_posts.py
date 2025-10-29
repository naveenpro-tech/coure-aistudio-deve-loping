"""
Seed community posts for testing the Trending Algorithm (Phase 2A Feature #2)

This script creates 20 sample community posts with:
- Varied creation timestamps (0-30 days old)
- Varied engagement metrics (likes, comments, views, reuse)
- Calculated trending scores and engagement scores
"""

import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# Add the backend directory to the path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.models import User, CommunityPost
from app.models.studio import ImageCategory, GeneratedImage


def calculate_trending_score_local(post):
    """
    Calculate trending score for a post using time-decay algorithm
    (Local copy to avoid import issues)
    """
    try:
        now = datetime.utcnow()
        hours_since_creation = (now - post.created_at).total_seconds() / 3600

        engagement = (
            (post.likes_count * 2) +
            (post.comments_count * 3) +
            (post.reuse_count * 5) +
            (post.views_count * 0.1)
        )

        time_decay = (hours_since_creation + 2) ** 1.5
        trending_score = engagement / time_decay

        return round(trending_score, 4)
    except Exception as e:
        print(f"Error calculating trending score: {e}")
        return 0.0


def get_existing_users(db: Session):
    """Get existing users from the database"""
    users = db.query(User).limit(5).all()
    if not users:
        print("❌ No users found in database. Please create users first.")
        sys.exit(1)
    return users


def get_existing_categories(db: Session):
    """Get existing categories from the database"""
    categories = db.query(ImageCategory).limit(10).all()
    if not categories:
        print("⚠️  No categories found. Creating a default category...")
        # Create a default category
        default_category = ImageCategory(
            name="General",
            description="General community posts",
            display_order=0,
            is_active=True
        )
        db.add(default_category)
        db.commit()
        categories = [default_category]
        print(f"✅ Created default category: {default_category.name}")
    return categories


def create_sample_posts(db: Session):
    """Create 20 sample community posts with varied engagement and timestamps"""
    
    print("🔍 Fetching existing users and categories...")
    users = get_existing_users(db)
    categories = get_existing_categories(db)
    
    print(f"✅ Found {len(users)} users and {len(categories)} categories")
    
    # Sample post data with varied engagement and timestamps
    sample_posts = [
        # Recent posts (0-24 hours) - High recency
        {
            "title": "How I built my first AI video in 10 minutes",
            "description": "Just created my first AI-generated video using the studio! The results are amazing. Here's what I learned along the way.",
            "hours_ago": 2,
            "likes": 35,
            "comments": 12,
            "reuse": 8,
            "views": 150
        },
        {
            "title": "Tips for creating engaging content with AI",
            "description": "After creating 50+ videos, I've discovered some patterns that work really well. Sharing my top 5 tips here.",
            "hours_ago": 8,
            "likes": 28,
            "comments": 8,
            "reuse": 5,
            "views": 120
        },
        {
            "title": "My AI video went viral! 10K views in 24 hours",
            "description": "Can't believe this happened! My video about productivity hacks got picked up by a major influencer. Here's the story.",
            "hours_ago": 12,
            "likes": 50,
            "comments": 18,
            "reuse": 10,
            "views": 200
        },
        {
            "title": "Beginner's guide to AI video creation",
            "description": "New to AI video creation? Start here! I'll walk you through the basics step by step.",
            "hours_ago": 18,
            "likes": 15,
            "comments": 5,
            "reuse": 3,
            "views": 80
        },
        {
            "title": "Quick tutorial: Adding music to AI videos",
            "description": "Music makes such a difference! Here's how I add background music to my AI-generated videos.",
            "hours_ago": 22,
            "likes": 20,
            "comments": 6,
            "reuse": 4,
            "views": 95
        },
        
        # Medium recency (2-3 days ago)
        {
            "title": "5 mistakes I made when starting with AI videos",
            "description": "Learn from my mistakes! These are the top 5 things I wish I knew when I started creating AI videos.",
            "hours_ago": 48,
            "likes": 25,
            "comments": 10,
            "reuse": 6,
            "views": 110
        },
        {
            "title": "How to optimize your AI video prompts",
            "description": "The quality of your prompts directly affects your video output. Here's my framework for writing better prompts.",
            "hours_ago": 52,
            "likes": 18,
            "comments": 7,
            "reuse": 4,
            "views": 90
        },
        {
            "title": "AI video creation workflow that saves me 10 hours/week",
            "description": "I've streamlined my process to be super efficient. Here's my complete workflow from idea to published video.",
            "hours_ago": 60,
            "likes": 30,
            "comments": 11,
            "reuse": 7,
            "views": 130
        },
        {
            "title": "Best practices for AI-generated thumbnails",
            "description": "Thumbnails are crucial for click-through rates. Here's how I create eye-catching thumbnails using AI.",
            "hours_ago": 68,
            "likes": 12,
            "comments": 4,
            "reuse": 2,
            "views": 70
        },
        {
            "title": "My first month with AI video creation: Results",
            "description": "It's been one month since I started. Here are my stats, learnings, and what I'd do differently.",
            "hours_ago": 72,
            "likes": 22,
            "comments": 9,
            "reuse": 5,
            "views": 105
        },
        
        # Low recency (4-7 days ago)
        {
            "title": "Case study: How AI videos boosted my engagement by 300%",
            "description": "Real data from my social media accounts. AI-generated videos are outperforming everything else I post.",
            "hours_ago": 96,
            "likes": 40,
            "comments": 15,
            "reuse": 9,
            "views": 180
        },
        {
            "title": "Comparing different AI video platforms",
            "description": "I tested 5 different AI video platforms. Here's my honest comparison and which one I recommend.",
            "hours_ago": 108,
            "likes": 16,
            "comments": 6,
            "reuse": 3,
            "views": 85
        },
        {
            "title": "How to repurpose one video into 10 pieces of content",
            "description": "Content repurposing is a game-changer. Here's my system for getting maximum value from each video.",
            "hours_ago": 120,
            "likes": 19,
            "comments": 7,
            "reuse": 6,
            "views": 100
        },
        {
            "title": "AI video trends to watch in 2025",
            "description": "The AI video space is evolving rapidly. Here are the trends I'm keeping an eye on this year.",
            "hours_ago": 144,
            "likes": 14,
            "comments": 5,
            "reuse": 2,
            "views": 75
        },
        {
            "title": "Behind the scenes: My AI video creation setup",
            "description": "People keep asking about my setup. Here's everything I use to create AI videos, from hardware to software.",
            "hours_ago": 160,
            "likes": 21,
            "comments": 8,
            "reuse": 4,
            "views": 95
        },
        
        # Very low recency (8-30 days ago)
        {
            "title": "Why I switched from traditional video to AI",
            "description": "Traditional video editing was taking too much time. Here's why I made the switch to AI-generated videos.",
            "hours_ago": 200,
            "likes": 26,
            "comments": 10,
            "reuse": 5,
            "views": 115
        },
        {
            "title": "Monetizing AI-generated content: My strategy",
            "description": "Yes, you can make money with AI videos! Here's my complete monetization strategy and results so far.",
            "hours_ago": 300,
            "likes": 32,
            "comments": 13,
            "reuse": 7,
            "views": 140
        },
        {
            "title": "Common myths about AI video creation (debunked)",
            "description": "There's a lot of misinformation out there. Let me debunk the most common myths about AI video creation.",
            "hours_ago": 400,
            "likes": 10,
            "comments": 3,
            "reuse": 1,
            "views": 60
        },
        {
            "title": "How to maintain authenticity with AI videos",
            "description": "AI doesn't mean losing your personal touch. Here's how I keep my content authentic while using AI tools.",
            "hours_ago": 500,
            "likes": 17,
            "comments": 6,
            "reuse": 3,
            "views": 88
        },
        {
            "title": "My AI video creation journey: From zero to 100K views",
            "description": "It's been an incredible journey. Here's how I went from complete beginner to reaching 100K total views.",
            "hours_ago": 600,
            "likes": 45,
            "comments": 20,
            "reuse": 12,
            "views": 220
        },
    ]
    
    print(f"\n📝 Creating {len(sample_posts)} community posts...")
    
    created_count = 0
    
    for i, post_data in enumerate(sample_posts):
        try:
            # Calculate creation timestamp
            created_at = datetime.utcnow() - timedelta(hours=post_data["hours_ago"])

            # Rotate through users
            user = users[i % len(users)]

            # Rotate through categories (if available)
            category = categories[i % len(categories)] if categories else None

            # First, create a dummy GeneratedImage (required for CommunityPost)
            generated_image = GeneratedImage(
                user_id=user.id,
                prompt_text=post_data["title"],  # Use title as prompt
                image_url=f"https://via.placeholder.com/600x400?text=Post+{i+1}",  # Placeholder image
                status="succeeded",  # Mark as succeeded
                created_at=created_at,
                updated_at=created_at
            )
            db.add(generated_image)
            db.flush()  # Get the ID

            # Now create the post
            post = CommunityPost(
                user_id=user.id,
                image_id=generated_image.id,
                category_id=categories[0].id,  # Use first category
                title=post_data["title"],
                description=post_data["description"],
                likes_count=post_data["likes"],
                comments_count=post_data["comments"],
                reuse_count=post_data["reuse"],
                views_count=post_data["views"],
                created_at=created_at,
                updated_at=created_at
            )
            
            # Add to session (don't commit yet, we need to calculate scores)
            db.add(post)
            db.flush()  # Flush to get the ID and make the post available for calculation
            
            # Calculate engagement score (raw engagement without time decay)
            engagement_score = (
                (post.likes_count * 2) +
                (post.comments_count * 3) +
                (post.reuse_count * 5) +
                (post.views_count * 0.1)
            )
            post.engagement_score = engagement_score
            
            # Calculate trending score (with time decay)
            trending_score = calculate_trending_score_local(post)
            post.trending_score = trending_score
            
            created_count += 1
            
            print(f"  ✅ Created post {created_count}/20: '{post.title[:50]}...' "
                  f"(trending_score: {trending_score:.2f}, {post_data['hours_ago']}h ago)")
            
        except Exception as e:
            print(f"  ❌ Error creating post {i+1}: {e}")
            db.rollback()
            continue
    
    # Commit all posts
    try:
        db.commit()
        print(f"\n✅ Successfully created {created_count} community posts!")
    except Exception as e:
        print(f"\n❌ Error committing posts to database: {e}")
        db.rollback()
        return 0
    
    return created_count


def verify_posts(db: Session):
    """Verify that posts were created and display top 10 by trending score"""
    print("\n🔍 Verifying created posts...")
    
    posts = db.query(CommunityPost).order_by(CommunityPost.trending_score.desc()).limit(10).all()
    
    if not posts:
        print("❌ No posts found in database!")
        return
    
    print(f"\n📊 Top 10 posts by trending score:\n")
    print(f"{'ID':<5} {'Title':<50} {'Likes':<7} {'Comments':<9} {'Views':<7} {'Trending':<10} {'Age':<15}")
    print("=" * 120)
    
    for post in posts:
        age = datetime.utcnow() - post.created_at
        age_str = f"{int(age.total_seconds() / 3600)}h ago"
        
        print(f"{post.id:<5} {post.title[:48]:<50} {post.likes_count:<7} "
              f"{post.comments_count:<9} {post.views_count:<7} "
              f"{post.trending_score:<10.2f} {age_str:<15}")
    
    total_posts = db.query(CommunityPost).count()
    print(f"\n✅ Total posts in database: {total_posts}")


def main():
    """Main function to seed community posts"""
    print("=" * 80)
    print("🌱 SEEDING COMMUNITY POSTS FOR TRENDING ALGORITHM TESTING")
    print("=" * 80)
    
    db = SessionLocal()
    
    try:
        # Create sample posts
        created_count = create_sample_posts(db)
        
        if created_count > 0:
            # Verify posts were created
            verify_posts(db)
            
            print("\n" + "=" * 80)
            print("✅ SEEDING COMPLETE!")
            print("=" * 80)
            print("\nNext steps:")
            print("1. Refresh the browser at http://localhost:3000/studio/community")
            print("2. Click the '🔥 Trending' tab")
            print("3. Test the timeframe filters (Today, This Week, This Month, All Time)")
            print("4. Verify posts are sorted by trending score")
            print("=" * 80)
        else:
            print("\n❌ No posts were created. Please check the errors above.")
            
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()

