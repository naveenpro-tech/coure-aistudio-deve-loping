#!/usr/bin/env python3
"""
Seed test data for comprehensive testing
Creates packages, courses, modules, topics, videos, and test users
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.package import Package
from app.models.course import Course
from app.models.module import Module
from app.models.topic import Topic
from app.models.video import Video
from app.models.user import User
from app.core.security import get_password_hash
import random

db = SessionLocal()

print("🌱 Seeding test data...\n")

# Create Packages
print("📦 Creating packages...")
packages_data = [
    {
        "name": "Silver",
        "slug": "silver",
        "description": "Basic package with essential courses",
        "base_price": 2500.0,
        "gst_amount": 450.0,
        "final_price": 2950.0,
        "display_order": 1,
        "is_active": True
    },
    {
        "name": "Gold",
        "slug": "gold",
        "description": "Advanced package with premium courses",
        "base_price": 4500.0,
        "gst_amount": 810.0,
        "final_price": 5310.0,
        "display_order": 2,
        "is_active": True
    },
    {
        "name": "Platinum",
        "slug": "platinum",
        "description": "Ultimate package with all courses and features",
        "base_price": 7500.0,
        "gst_amount": 1350.0,
        "final_price": 8850.0,
        "display_order": 3,
        "is_active": True
    }
]

packages = []
for pkg_data in packages_data:
    pkg = db.query(Package).filter(Package.name == pkg_data["name"]).first()
    if not pkg:
        pkg = Package(**pkg_data)
        db.add(pkg)
        db.commit()
        db.refresh(pkg)
    packages.append(pkg)
    print(f"  ✅ {pkg.name} - ₹{pkg.final_price}")

# Create Courses
print("\n📚 Creating courses...")
courses_data = [
    {
        "title": "Digital Marketing Mastery",
        "slug": "digital-marketing-mastery",
        "description": "Complete guide to digital marketing strategies",
        "package_id": packages[0].id,
        "individual_price": 199.0,
        "is_published": True,
        "display_order": 1
    },
    {
        "title": "Social Media Marketing",
        "slug": "social-media-marketing",
        "description": "Master social media platforms for business growth",
        "package_id": packages[0].id,
        "individual_price": 199.0,
        "is_published": True,
        "display_order": 2
    },
    {
        "title": "SEO & Content Marketing",
        "slug": "seo-content-marketing",
        "description": "Learn SEO techniques and content strategies",
        "package_id": packages[1].id,
        "individual_price": 299.0,
        "is_published": True,
        "display_order": 3
    },
    {
        "title": "Email Marketing Automation",
        "slug": "email-marketing-automation",
        "description": "Automate your email marketing campaigns",
        "package_id": packages[1].id,
        "individual_price": 299.0,
        "is_published": True,
        "display_order": 4
    },
    {
        "title": "Advanced Analytics & Data Science",
        "slug": "advanced-analytics-data-science",
        "description": "Master data analytics for business decisions",
        "package_id": packages[2].id,
        "individual_price": 499.0,
        "is_published": True,
        "display_order": 5
    }
]

courses = []
for course_data in courses_data:
    course = db.query(Course).filter(Course.title == course_data["title"]).first()
    if not course:
        course = Course(**course_data)
        db.add(course)
        db.commit()
        db.refresh(course)
    courses.append(course)
    print(f"  ✅ {course.title}")

# Create Modules and Topics for each course
print("\n📖 Creating modules and topics...")
for course in courses:
    # Create 3 modules per course
    for i in range(1, 4):
        module_data = {
            "title": f"{course.title} - Module {i}",
            "description": f"Module {i} content for {course.title}",
            "course_id": course.id,
            "display_order": i,
            "is_published": True
        }
        
        module = db.query(Module).filter(
            Module.title == module_data["title"],
            Module.course_id == course.id
        ).first()
        
        if not module:
            module = Module(**module_data)
            db.add(module)
            db.commit()
            db.refresh(module)
        
        # Create 3 topics per module
        for j in range(1, 4):
            topic_data = {
                "title": f"Topic {j}: {course.title[:20]}",
                "description": f"Topic {j} content",
                "module_id": module.id,
                "display_order": j,
                "is_published": True,
                "external_video_url": f"https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "duration": random.randint(300, 1800)
            }
            
            topic = db.query(Topic).filter(
                Topic.title == topic_data["title"],
                Topic.module_id == module.id
            ).first()
            
            if not topic:
                topic = Topic(**topic_data)
                db.add(topic)
                db.commit()
                db.refresh(topic)

print(f"  ✅ Created modules, topics, and videos for {len(courses)} courses")

# Create Test Users
print("\n👥 Creating test users...")
test_users_data = [
    {
        "email": "user1@test.com",
        "full_name": "Test User 1",
        "password": "password123",
        "phone": "9876543210"
    },
    {
        "email": "user2@test.com",
        "full_name": "Test User 2",
        "password": "password123",
        "phone": "9876543211"
    },
    {
        "email": "user3@test.com",
        "full_name": "Test User 3",
        "password": "password123",
        "phone": "9876543212"
    }
]

test_users = []
for user_data in test_users_data:
    user = db.query(User).filter(User.email == user_data["email"]).first()
    if not user:
        # Generate unique referral code
        import string
        referral_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

        user = User(
            email=user_data["email"],
            full_name=user_data["full_name"],
            hashed_password=get_password_hash(user_data["password"]),
            phone=user_data["phone"],
            is_active=True,
            email_verified=True,
            referral_code=referral_code
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    test_users.append(user)
    print(f"  ✅ {user.email} (password: password123)")

db.close()

print("\n✅ Test data seeded successfully!\n")
print("📊 Summary:")
print(f"  - Packages: {len(packages)}")
print(f"  - Courses: {len(courses)}")
print(f"  - Test Users: {len(test_users)}")
print("\n🚀 You can now test the application!")
print("\n📝 Test Credentials:")
print("  Admin: naveenvide@gmail.com / admin123")
print("  User 1: user1@test.com / password123")
print("  User 2: user2@test.com / password123")
print("  User 3: user3@test.com / password123")

