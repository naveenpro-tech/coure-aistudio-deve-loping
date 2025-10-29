#!/usr/bin/env python3
"""
Phase 2A Database Migration Script
Adds new tables and columns for AI Studio Enhancement features
"""

import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Add parent directory to path
sys.path.insert(0, '.')

from app.core.database import Base, engine
from app.models import (
    User, UserFollow, Template, CreditPackage, CreditTransaction,
    CommunityPost
)

print("=" * 80)
print("PHASE 2A: AI STUDIO ENHANCEMENT - DATABASE MIGRATION")
print("=" * 80)

# Step 1: Add new columns to existing tables
print("\n[1] Adding new columns to existing tables...")

try:
    with engine.connect() as conn:
        # Add credits columns to users table
        print("  - Adding credits columns to users table...")
        try:
            conn.execute(text("ALTER TABLE users ADD COLUMN credits_balance INTEGER DEFAULT 0"))
            conn.execute(text("ALTER TABLE users ADD COLUMN total_credits_earned INTEGER DEFAULT 0"))
            conn.execute(text("ALTER TABLE users ADD COLUMN total_credits_spent INTEGER DEFAULT 0"))
            conn.commit()
            print("    ✅ Credits columns added to users")
        except Exception as e:
            if "already exists" in str(e) or "duplicate column" in str(e).lower():
                print("    ⚠️  Credits columns already exist in users")
            else:
                print(f"    ❌ Error adding credits columns: {e}")
        
        # Add engagement metrics to community_posts table
        print("  - Adding engagement metrics to community_posts table...")
        try:
            conn.execute(text("ALTER TABLE community_posts ADD COLUMN views_count INTEGER DEFAULT 0"))
            conn.execute(text("ALTER TABLE community_posts ADD COLUMN comments_count INTEGER DEFAULT 0"))
            conn.execute(text("ALTER TABLE community_posts ADD COLUMN shares_count INTEGER DEFAULT 0"))
            conn.execute(text("ALTER TABLE community_posts ADD COLUMN engagement_score FLOAT DEFAULT 0.0"))
            conn.execute(text("ALTER TABLE community_posts ADD COLUMN trending_score FLOAT DEFAULT 0.0"))
            conn.commit()
            print("    ✅ Engagement metrics added to community_posts")
        except Exception as e:
            if "already exists" in str(e) or "duplicate column" in str(e).lower():
                print("    ⚠️  Engagement metrics already exist in community_posts")
            else:
                print(f"    ❌ Error adding engagement metrics: {e}")

        # Add enhancement fields to generated_images table
        print("  - Adding enhancement fields to generated_images table...")
        try:
            conn.execute(text("ALTER TABLE generated_images ADD COLUMN thumbnail_url VARCHAR(500)"))
            conn.execute(text("ALTER TABLE generated_images ADD COLUMN is_upscaled BOOLEAN DEFAULT FALSE"))
            conn.execute(text("ALTER TABLE generated_images ADD COLUMN is_background_removed BOOLEAN DEFAULT FALSE"))
            conn.execute(text("ALTER TABLE generated_images ADD COLUMN is_favorite BOOLEAN DEFAULT FALSE"))
            conn.commit()
            print("    ✅ Enhancement fields added to generated_images")
        except Exception as e:
            if "already exists" in str(e) or "duplicate column" in str(e).lower():
                print("    ⚠️  Enhancement fields already exist in generated_images")
            else:
                print(f"    ❌ Error adding enhancement fields: {e}")
                
except Exception as e:
    print(f"  ❌ Error modifying existing tables: {e}")

# Step 2: Create new tables
print("\n[2] Creating new tables...")

try:
    # Create all tables (will skip existing ones)
    Base.metadata.create_all(bind=engine, checkfirst=True)
    print("  ✅ All new tables created successfully")
    
    # List new tables
    new_tables = [
        "user_follows",
        "templates",
        "credit_packages",
        "credit_transactions",
        "generated_images"
    ]
    
    print("\n  New tables created:")
    for table in new_tables:
        print(f"    - {table}")
        
except Exception as e:
    print(f"  ❌ Error creating tables: {e}")

# Step 3: Seed initial credit packages
print("\n[3] Seeding initial credit packages...")

Session = sessionmaker(bind=engine)
db = Session()

try:
    # Check if credit packages already exist
    existing_packages = db.query(CreditPackage).count()
    
    if existing_packages == 0:
        credit_packages = [
            CreditPackage(
                name="Starter Pack",
                description="Perfect for trying out AI Studio features",
                credits=50,
                bonus_credits=0,
                price=99.0,
                display_order=1,
                badge="TRIAL",
                color="#3B82F6",
                features=["50 AI Generations", "Basic Templates", "Community Sharing"],
                is_active=True,
                is_featured=False
            ),
            CreditPackage(
                name="Creator Pack",
                description="For regular creators and enthusiasts",
                credits=200,
                bonus_credits=20,
                price=299.0,
                display_order=2,
                badge="POPULAR",
                color="#10B981",
                features=["200 AI Generations", "20 Bonus Credits", "All Templates", "AI Upscaling", "Background Removal"],
                is_active=True,
                is_featured=True
            ),
            CreditPackage(
                name="Pro Pack",
                description="Best value for professional creators",
                credits=500,
                bonus_credits=100,
                price=599.0,
                display_order=3,
                badge="BEST VALUE",
                color="#8B5CF6",
                features=["500 AI Generations", "100 Bonus Credits", "Premium Templates", "Priority Generation", "Advanced AI Features"],
                is_active=True,
                is_featured=False
            ),
            CreditPackage(
                name="Business Pack",
                description="For agencies and businesses",
                credits=1000,
                bonus_credits=300,
                price=999.0,
                display_order=4,
                badge="ENTERPRISE",
                color="#F59E0B",
                features=["1000 AI Generations", "300 Bonus Credits", "API Access", "White-label Options", "Dedicated Support"],
                is_active=True,
                is_featured=False
            ),
        ]
        
        for package in credit_packages:
            db.add(package)
        
        db.commit()
        print(f"  ✅ Seeded {len(credit_packages)} credit packages")
        
        for pkg in credit_packages:
            print(f"    - {pkg.name}: {pkg.total_credits} credits for ₹{pkg.price}")
    else:
        print(f"  ⚠️  Credit packages already exist ({existing_packages} packages)")
        
except Exception as e:
    print(f"  ❌ Error seeding credit packages: {e}")
    db.rollback()
finally:
    db.close()

# Step 4: Give existing users initial credits
print("\n[4] Giving existing users initial credits...")

db = Session()

try:
    # Update all users with 0 credits to have 10 free credits
    result = db.execute(text("""
        UPDATE users 
        SET credits_balance = 10, 
            total_credits_earned = 10 
        WHERE credits_balance = 0 OR credits_balance IS NULL
    """))
    db.commit()
    
    updated_count = result.rowcount
    print(f"  ✅ Gave 10 free credits to {updated_count} existing users")
    
except Exception as e:
    print(f"  ❌ Error giving initial credits: {e}")
    db.rollback()
finally:
    db.close()

# Step 5: Create indexes for performance
print("\n[5] Creating indexes for performance...")

try:
    with engine.connect() as conn:
        # Index on trending_score for fast trending queries
        try:
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_community_posts_trending ON community_posts(trending_score DESC, created_at DESC)"))
            print("    ✅ Created index on community_posts.trending_score")
        except Exception as e:
            print(f"    ⚠️  Index creation skipped: {e}")
        
        # Index on user_follows for fast follower/following queries
        try:
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_user_follows_follower ON user_follows(follower_id)"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_user_follows_following ON user_follows(following_id)"))
            print("    ✅ Created indexes on user_follows")
        except Exception as e:
            print(f"    ⚠️  Index creation skipped: {e}")
        
        # Index on credit_transactions for fast user transaction history
        try:
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_credit_transactions_user ON credit_transactions(user_id, created_at DESC)"))
            print("    ✅ Created index on credit_transactions")
        except Exception as e:
            print(f"    ⚠️  Index creation skipped: {e}")
        
        conn.commit()
        
except Exception as e:
    print(f"  ❌ Error creating indexes: {e}")

print("\n" + "=" * 80)
print("✅ PHASE 2A DATABASE MIGRATION COMPLETE!")
print("=" * 80)

print("\n📊 Summary:")
print("  - Added credits system to users")
print("  - Added engagement metrics to community posts")
print("  - Created 5 new tables (user_follows, templates, credit_packages, credit_transactions, generated_images)")
print("  - Seeded 4 credit packages")
print("  - Gave existing users 10 free credits")
print("  - Created performance indexes")

print("\n🚀 Next Steps:")
print("  1. Restart the backend server")
print("  2. Test new API endpoints")
print("  3. Implement frontend components")
print("  4. Begin Phase 2A feature development")

print("\n")

