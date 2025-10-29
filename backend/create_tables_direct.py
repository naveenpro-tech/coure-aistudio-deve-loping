#!/usr/bin/env python3
"""
Create all database tables directly using SQLAlchemy models
Bypasses Alembic migrations for quick setup
"""

import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import Base, engine
from app.models.user import User
from app.models.package import Package
from app.models.user_package import UserPackage
from app.models.referral import Referral
from app.models.commission import Commission
from app.models.payout import Payout
from app.models.course import Course
from app.models.module import Module
from app.models.topic import Topic
from app.models.video import Video
from app.models.payment import Payment
from app.models.bank_details import BankDetails
from app.models.video_progress import VideoProgress
from app.models.profile import Profile
from app.models.certificate import Certificate
from app.models.notification import Notification
from app.models.wallet import Wallet
from app.models.studio import (
    ImageTemplate, ImageCategory, GeneratedImage, CommunityPost,
    PostLike, PostReport, PromptReuseEvent, CreditLedger, ReferralEvent
)
from app.models.comment import Comment
from app.models.user_course_purchase import UserCoursePurchase

print("Creating all database tables...")

# Create all tables
Base.metadata.create_all(bind=engine)

print("✅ All tables created successfully!")

# Verify tables
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()

print(f"\n📊 Created {len(tables)} tables:")
for table in sorted(tables):
    print(f"  - {table}")

