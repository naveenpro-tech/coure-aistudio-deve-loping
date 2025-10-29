#!/usr/bin/env python3
"""
Seed database with remix test data
Creates posts with remix chains for testing Feature #3
"""

import sys
sys.path.insert(0, '.')

from sqlalchemy.orm import Session
from app.core.database import engine
from app.models import User, GeneratedImage, CommunityPost, ImageCategory, PromptReuseEvent, CreditTransaction
from app.models.credit_transaction import TransactionType
from datetime import datetime, timedelta
import random

print("=" * 80)
print("FEATURE #3: CONTENT REMIX SYSTEM - TEST DATA SEEDING")
print("=" * 80)

db = Session(bind=engine)

try:
    # Get or create test users
    print("\n[1] Setting up test users...")
    
    users = db.query(User).limit(5).all()
    
    if len(users) < 5:
        print("  ⚠️  Need at least 5 users in database. Please create users first.")
        sys.exit(1)
    
    print(f"  ✅ Found {len(users)} users")
    for i, user in enumerate(users):
        print(f"     User {i+1}: {user.full_name} (ID: {user.id})")
    
    # Get or create category
    print("\n[2] Setting up category...")
    
    category = db.query(ImageCategory).filter(ImageCategory.name == "General").first()
    
    if not category:
        category = ImageCategory(
            name="General",
            description="General category for testing",
            icon="✨"
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        print("  ✅ Created 'General' category")
    else:
        print(f"  ✅ Using existing category: {category.name}")
    
    # Create original posts (no remixes)
    print("\n[3] Creating original posts...")
    
    original_posts = []
    
    for i in range(3):
        user = users[i]
        
        # Create generated image
        image = GeneratedImage(
            user_id=user.id,
            prompt_text=f"Original prompt {i+1}: A beautiful landscape",
            enhanced_prompt=f"Enhanced: A stunning, photorealistic landscape with mountains and lakes, {i+1}",
            image_url=f"/static/test_images/original_{i+1}.jpg",
            tier="pro",
            provider="openai",
            status="completed"
        )
        db.add(image)
        db.flush()
        
        # Create community post
        post = CommunityPost(
            image_id=image.id,
            user_id=user.id,
            title=f"Original Post {i+1}",
            description=f"This is an original post by {user.full_name}",
            category_id=category.id,
            tags=["original", "landscape", f"test{i+1}"],
            visibility="public",
            is_hidden=False,
            likes_count=random.randint(5, 20),
            reuse_count=0,
            created_at=datetime.utcnow() - timedelta(days=10-i)
        )
        db.add(post)
        db.flush()
        
        original_posts.append(post)
        print(f"  ✅ Created original post: '{post.title}' by {user.full_name}")
    
    db.commit()
    
    # Create 1st generation remixes
    print("\n[4] Creating 1st generation remixes...")
    
    first_gen_remixes = []
    
    for i, original_post in enumerate(original_posts):
        # User 3 remixes posts from users 0, 1, 2
        remixer = users[3]
        
        # Create remixed image
        remix_image = GeneratedImage(
            user_id=remixer.id,
            prompt_text=original_post.image.prompt_text,
            enhanced_prompt=f"Remixed: {original_post.image.enhanced_prompt} with new style",
            image_url=f"/static/test_images/remix_1gen_{i+1}.jpg",
            tier="pro",
            provider="openai",
            status="completed"
        )
        db.add(remix_image)
        db.flush()
        
        # Create remix post
        remix_post = CommunityPost(
            image_id=remix_image.id,
            user_id=remixer.id,
            title=f"Remix of '{original_post.title}'",
            description=f"My remix of {original_post.user.full_name}'s amazing work!",
            category_id=category.id,
            tags=["remix", "landscape", f"gen1_{i+1}"],
            visibility="public",
            is_hidden=False,
            likes_count=random.randint(3, 15),
            reuse_count=0,
            created_at=datetime.utcnow() - timedelta(days=7-i)
        )
        db.add(remix_post)
        db.flush()
        
        # Record remix event
        remix_event = PromptReuseEvent(
            source_post_id=original_post.id,
            remixer_user_id=remixer.id,
            remixed_image_id=remix_image.id,
            rewarded=True,
            reward_credits=1.0
        )
        db.add(remix_event)
        
        # Update original post reuse count
        original_post.reuse_count += 1
        
        # Award credits to original creator
        original_creator = original_post.user
        original_creator.credits_balance = (original_creator.credits_balance or 0) + 1
        original_creator.total_credits_earned = (original_creator.total_credits_earned or 0) + 1
        
        # Create credit transaction
        credit_tx = CreditTransaction(
            user_id=original_creator.id,
            transaction_type=TransactionType.REMIX_REWARD,
            amount=1,
            balance_after=original_creator.credits_balance,
            reference_type="remix",
            reference_id=remix_event.id,
            description=f"Remix reward: Your post '{original_post.title}' was remixed by {remixer.full_name}"
        )
        db.add(credit_tx)
        
        first_gen_remixes.append(remix_post)
        print(f"  ✅ Created 1st gen remix: '{remix_post.title}' by {remixer.full_name}")
        print(f"     → Awarded 1 credit to {original_creator.full_name}")
    
    db.commit()
    
    # Create 2nd generation remixes (remixes of remixes)
    print("\n[5] Creating 2nd generation remixes...")
    
    second_gen_remixes = []
    
    for i, first_gen_post in enumerate(first_gen_remixes[:2]):  # Only remix first 2
        # User 4 remixes posts from user 3
        remixer = users[4]
        
        # Create remixed image
        remix_image = GeneratedImage(
            user_id=remixer.id,
            prompt_text=first_gen_post.image.prompt_text,
            enhanced_prompt=f"2nd Gen Remix: {first_gen_post.image.enhanced_prompt} with artistic flair",
            image_url=f"/static/test_images/remix_2gen_{i+1}.jpg",
            tier="pro",
            provider="openai",
            status="completed"
        )
        db.add(remix_image)
        db.flush()
        
        # Create remix post
        remix_post = CommunityPost(
            image_id=remix_image.id,
            user_id=remixer.id,
            title=f"2nd Gen Remix: {first_gen_post.title}",
            description=f"Building on {first_gen_post.user.full_name}'s remix!",
            category_id=category.id,
            tags=["remix", "landscape", f"gen2_{i+1}"],
            visibility="public",
            is_hidden=False,
            likes_count=random.randint(2, 10),
            reuse_count=0,
            created_at=datetime.utcnow() - timedelta(days=3-i)
        )
        db.add(remix_post)
        db.flush()
        
        # Record remix event
        remix_event = PromptReuseEvent(
            source_post_id=first_gen_post.id,
            remixer_user_id=remixer.id,
            remixed_image_id=remix_image.id,
            rewarded=True,
            reward_credits=1.0
        )
        db.add(remix_event)
        
        # Update first gen post reuse count
        first_gen_post.reuse_count += 1
        
        # Award credits to first gen creator
        first_gen_creator = first_gen_post.user
        first_gen_creator.credits_balance = (first_gen_creator.credits_balance or 0) + 1
        first_gen_creator.total_credits_earned = (first_gen_creator.total_credits_earned or 0) + 1
        
        # Create credit transaction
        credit_tx = CreditTransaction(
            user_id=first_gen_creator.id,
            transaction_type=TransactionType.REMIX_REWARD,
            amount=1,
            balance_after=first_gen_creator.credits_balance,
            reference_type="remix",
            reference_id=remix_event.id,
            description=f"Remix reward: Your post '{first_gen_post.title}' was remixed by {remixer.full_name}"
        )
        db.add(credit_tx)
        
        second_gen_remixes.append(remix_post)
        print(f"  ✅ Created 2nd gen remix: '{remix_post.title}' by {remixer.full_name}")
        print(f"     → Awarded 1 credit to {first_gen_creator.full_name}")
    
    db.commit()
    
    # Summary
    print("\n" + "=" * 80)
    print("SEEDING COMPLETE!")
    print("=" * 80)
    print(f"\n✅ Created {len(original_posts)} original posts")
    print(f"✅ Created {len(first_gen_remixes)} 1st generation remixes")
    print(f"✅ Created {len(second_gen_remixes)} 2nd generation remixes")
    print(f"✅ Total posts: {len(original_posts) + len(first_gen_remixes) + len(second_gen_remixes)}")
    
    # Show credit balances
    print("\n📊 Credit Balances:")
    for user in users:
        db.refresh(user)
        print(f"   {user.full_name}: {user.credits_balance} credits (earned: {user.total_credits_earned})")
    
    print("\n✅ Test data ready for Feature #3 testing!")
    
except Exception as e:
    print(f"\n❌ Error seeding data: {e}")
    import traceback
    traceback.print_exc()
    db.rollback()
finally:
    db.close()

