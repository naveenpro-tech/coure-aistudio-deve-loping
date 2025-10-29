"""Check visibility of community posts"""
import sys
from pathlib import Path

backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.models import CommunityPost

db = SessionLocal()

try:
    posts = db.query(CommunityPost).limit(5).all()
    
    print(f"Total posts: {db.query(CommunityPost).count()}")
    print("\nFirst 5 posts:")
    print(f"{'ID':<5} {'Title':<40} {'Visibility':<12} {'Hidden':<8}")
    print("=" * 70)
    
    for post in posts:
        print(f"{post.id:<5} {post.title[:38]:<40} {post.visibility:<12} {post.is_hidden}")
        
finally:
    db.close()

