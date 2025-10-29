#!/usr/bin/env python3
"""Create test users for following system testing"""
import sys
sys.path.insert(0, 'backend')

from app.core.database import SessionLocal
from app.models.user import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

db = SessionLocal()

# Check if test users exist
user1 = db.query(User).filter(User.email == "testuser1@test.com").first()
user2 = db.query(User).filter(User.email == "testuser2@test.com").first()
user3 = db.query(User).filter(User.email == "testuser3@test.com").first()

if not user1:
    user1 = User(
        email="testuser1@test.com",
        full_name="Test User 1",
        hashed_password=pwd_context.hash("password123"),
        is_active=True,
        is_verified=True
    )
    db.add(user1)
    print("✅ Created testuser1@test.com")
else:
    print(f"✅ testuser1@test.com already exists (ID: {user1.id})")

if not user2:
    user2 = User(
        email="testuser2@test.com",
        full_name="Test User 2",
        hashed_password=pwd_context.hash("password123"),
        is_active=True,
        is_verified=True
    )
    db.add(user2)
    print("✅ Created testuser2@test.com")
else:
    print(f"✅ testuser2@test.com already exists (ID: {user2.id})")

if not user3:
    user3 = User(
        email="testuser3@test.com",
        full_name="Test User 3",
        hashed_password=pwd_context.hash("password123"),
        is_active=True,
        is_verified=True
    )
    db.add(user3)
    print("✅ Created testuser3@test.com")
else:
    print(f"✅ testuser3@test.com already exists (ID: {user3.id})")

db.commit()

# Print all test users
print("\n" + "=" * 80)
print("TEST USERS:")
print("=" * 80)
users = db.query(User).filter(User.email.like("testuser%")).all()
for user in users:
    print(f"ID: {user.id}, Email: {user.email}, Name: {user.full_name}")

db.close()

