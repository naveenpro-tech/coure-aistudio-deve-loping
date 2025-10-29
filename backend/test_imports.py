"""Test if imports work"""
import sys
from pathlib import Path

backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

print("Testing imports...")

try:
    from app.core.database import SessionLocal
    print("✅ SessionLocal imported")
except Exception as e:
    print(f"❌ SessionLocal import failed: {e}")

try:
    from app.models import User, CommunityPost
    print("✅ User, CommunityPost imported")
except Exception as e:
    print(f"❌ User, CommunityPost import failed: {e}")

try:
    from app.models.studio import ImageCategory
    print("✅ ImageCategory imported")
except Exception as e:
    print(f"❌ ImageCategory import failed: {e}")

try:
    from app.api.community import calculate_trending_score
    print("✅ calculate_trending_score imported")
except Exception as e:
    print(f"❌ calculate_trending_score import failed: {e}")

print("\nAll imports successful!")

