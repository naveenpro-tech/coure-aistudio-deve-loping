#!/usr/bin/env python3
"""Test follow persistence by making API calls and checking database"""
import requests
import sqlite3
import time

BASE_URL = "http://localhost:8000"

def check_database():
    """Check database for follow relationships"""
    conn = sqlite3.connect('backend/app.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user_follows")
    count = cursor.fetchone()[0]
    
    if count > 0:
        cursor.execute("SELECT follower_id, following_id, created_at FROM user_follows")
        rows = cursor.fetchall()
        print(f"\n✅ Found {count} follow relationship(s) in database:")
        for row in rows:
            print(f"   User {row[0]} follows User {row[1]} (created: {row[2]})")
    else:
        print(f"\n❌ No follow relationships found in database (count: {count})")
    
    conn.close()
    return count

print("=" * 80)
print("FOLLOW PERSISTENCE TEST")
print("=" * 80)

# Step 1: Login as user 1
print("\n1. Logging in as user1@test.com...")
login_response = requests.post(
    f"{BASE_URL}/api/auth/login",
    json={"email": "user1@test.com", "password": "password123"}
)
if login_response.status_code != 200:
    print(f"❌ Login failed: {login_response.status_code}")
    print(login_response.text)
    exit(1)

token = login_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print("✅ Login successful")

# Step 2: Check database before follow
print("\n2. Checking database BEFORE follow...")
count_before = check_database()

# Step 3: Follow user 2
print("\n3. Following user 2...")
follow_response = requests.post(
    f"{BASE_URL}/api/follows/follow",
    json={"user_id": 2},
    headers=headers
)
print(f"   Response status: {follow_response.status_code}")
print(f"   Response body: {follow_response.json()}")

if follow_response.status_code != 200:
    print(f"❌ Follow failed!")
    exit(1)

print("✅ Follow API call successful")

# Step 4: Wait a moment for database to commit
print("\n4. Waiting 2 seconds for database commit...")
time.sleep(2)

# Step 5: Check database after follow
print("\n5. Checking database AFTER follow...")
count_after = check_database()

# Step 6: Verify persistence
print("\n6. VERIFICATION:")
print("=" * 80)
if count_after > count_before:
    print(f"✅ SUCCESS! Follow relationship persisted to database")
    print(f"   Before: {count_before} relationships")
    print(f"   After: {count_after} relationships")
    print(f"   New relationships: {count_after - count_before}")
else:
    print(f"❌ FAILURE! Follow relationship NOT persisted to database")
    print(f"   Before: {count_before} relationships")
    print(f"   After: {count_after} relationships")
    print(f"   Expected: {count_before + 1}, Got: {count_after}")
    print("\n🔍 DEBUGGING INFO:")
    print("   - API returned 200 OK")
    print("   - Backend logs show 'User 1 followed user 2'")
    print("   - But database has no records")
    print("   - This indicates a transaction commit issue")

print("=" * 80)

