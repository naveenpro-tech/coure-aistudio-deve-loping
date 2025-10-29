"""Check users in database"""
import sys
from pathlib import Path

backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.models import User

db = SessionLocal()

try:
    users = db.query(User).limit(10).all()
    
    print(f"Total users: {db.query(User).count()}")
    print("\nFirst 10 users:")
    print(f"{'ID':<5} {'Email':<40} {'Full Name':<30}")
    print("=" * 80)
    
    for user in users:
        print(f"{user.id:<5} {user.email:<40} {user.full_name:<30}")
        
finally:
    db.close()

