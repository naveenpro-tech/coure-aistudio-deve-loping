"""Quick script to check if community posts exist in database"""
import sys
from pathlib import Path

backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.models import CommunityPost

db = SessionLocal()

try:
    # Count total posts
    total = db.query(CommunityPost).count()
    print(f"Total community posts: {total}")
    
    if total > 0:
        # Get top 5 by trending score
        posts = db.query(CommunityPost).order_by(CommunityPost.trending_score.desc()).limit(5).all()
        
        print("\nTop 5 posts by trending score:")
        print(f"{'ID':<5} {'Title':<50} {'Trending Score':<15}")
        print("=" * 70)
        
        for post in posts:
            print(f"{post.id:<5} {post.title[:48]:<50} {post.trending_score:<15.4f}")
    else:
        print("\n⚠️  No posts found in database!")
        
finally:
    db.close()

