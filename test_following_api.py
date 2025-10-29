#!/usr/bin/env python3
"""
Test script for Following System API endpoints
Run this to verify all API endpoints work correctly
"""

import requests
import json

BASE_URL = "http://localhost:8000"

# Test credentials
USER1_EMAIL = "user1@test.com"
USER1_PASSWORD = "password123"
USER2_EMAIL = "user2@test.com"
USER2_PASSWORD = "password123"

def login(email, password):
    """Login and get access token"""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": email, "password": password}
    )
    if response.status_code == 200:
        data = response.json()
        return data.get("access_token")
    else:
        print(f"❌ Login failed: {response.status_code}")
        print(response.text)
        return None

def test_follow_endpoints():
    """Test all following system endpoints"""
    
    print("=" * 60)
    print("🧪 TESTING FOLLOWING SYSTEM API ENDPOINTS")
    print("=" * 60)
    
    # Login as user1
    print("\n1️⃣ Logging in as user1...")
    token1 = login(USER1_EMAIL, USER1_PASSWORD)
    if not token1:
        print("❌ Failed to login as user1")
        return
    print(f"✅ Logged in as user1")
    
    headers1 = {"Authorization": f"Bearer {token1}"}
    
    # Login as user2
    print("\n2️⃣ Logging in as user2...")
    token2 = login(USER2_EMAIL, USER2_PASSWORD)
    if not token2:
        print("❌ Failed to login as user2")
        return
    print(f"✅ Logged in as user2")
    
    headers2 = {"Authorization": f"Bearer {token2}"}
    
    # Test 1: Follow user2 as user1
    print("\n3️⃣ Testing: User1 follows User2...")
    response = requests.post(
        f"{BASE_URL}/api/follows/follow",
        json={"user_id": 2},
        headers=headers1
    )
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Follow successful!")
        print(f"   Message: {data.get('message')}")
        print(f"   Is Following: {data.get('is_following')}")
        print(f"   Follower Count: {data.get('follower_count')}")
    else:
        print(f"❌ Follow failed: {response.status_code}")
        print(response.text)
    
    # Test 2: Check follow status
    print("\n4️⃣ Testing: Check follow status...")
    response = requests.get(
        f"{BASE_URL}/api/follows/status/2",
        headers=headers1
    )
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Status check successful!")
        print(f"   Is Following: {data.get('is_following')}")
        print(f"   Follows You: {data.get('follows_you')}")
    else:
        print(f"❌ Status check failed: {response.status_code}")
        print(response.text)
    
    # Test 3: Get followers of user2
    print("\n5️⃣ Testing: Get followers of User2...")
    response = requests.get(
        f"{BASE_URL}/api/follows/followers/2",
        headers=headers1
    )
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Get followers successful!")
        print(f"   Total Followers: {data.get('total')}")
        print(f"   Followers in this page: {len(data.get('followers', []))}")
        if data.get('followers'):
            print(f"   First follower: {data['followers'][0]['user']['full_name']}")
    else:
        print(f"❌ Get followers failed: {response.status_code}")
        print(response.text)
    
    # Test 4: Get following of user1
    print("\n6️⃣ Testing: Get following of User1...")
    response = requests.get(
        f"{BASE_URL}/api/follows/following/1",
        headers=headers1
    )
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Get following successful!")
        print(f"   Total Following: {data.get('total')}")
        print(f"   Following in this page: {len(data.get('following', []))}")
        if data.get('following'):
            print(f"   First following: {data['following'][0]['user']['full_name']}")
    else:
        print(f"❌ Get following failed: {response.status_code}")
        print(response.text)
    
    # Test 5: Get follow stats
    print("\n7️⃣ Testing: Get follow stats of User2...")
    response = requests.get(
        f"{BASE_URL}/api/follows/stats/2",
        headers=headers1
    )
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Get stats successful!")
        print(f"   Follower Count: {data.get('follower_count')}")
        print(f"   Following Count: {data.get('following_count')}")
        print(f"   Post Count: {data.get('post_count')}")
    else:
        print(f"❌ Get stats failed: {response.status_code}")
        print(response.text)
    
    # Test 6: Get suggested users
    print("\n8️⃣ Testing: Get suggested users...")
    response = requests.get(
        f"{BASE_URL}/api/follows/suggestions?limit=5",
        headers=headers1
    )
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Get suggestions successful!")
        print(f"   Suggested Users: {len(data.get('users', []))}")
        for user in data.get('users', [])[:3]:
            print(f"   - {user['full_name']} ({user['follower_count']} followers)")
    else:
        print(f"❌ Get suggestions failed: {response.status_code}")
        print(response.text)
    
    # Test 7: Unfollow user2 as user1
    print("\n9️⃣ Testing: User1 unfollows User2...")
    response = requests.post(
        f"{BASE_URL}/api/follows/unfollow",
        json={"user_id": 2},
        headers=headers1
    )
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Unfollow successful!")
        print(f"   Message: {data.get('message')}")
        print(f"   Is Following: {data.get('is_following')}")
        print(f"   Follower Count: {data.get('follower_count')}")
    else:
        print(f"❌ Unfollow failed: {response.status_code}")
        print(response.text)
    
    # Test 8: Verify unfollow
    print("\n🔟 Testing: Verify unfollow status...")
    response = requests.get(
        f"{BASE_URL}/api/follows/status/2",
        headers=headers1
    )
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Status check successful!")
        print(f"   Is Following: {data.get('is_following')} (should be False)")
    else:
        print(f"❌ Status check failed: {response.status_code}")
        print(response.text)
    
    print("\n" + "=" * 60)
    print("✅ ALL API TESTS COMPLETED!")
    print("=" * 60)

if __name__ == "__main__":
    test_follow_endpoints()

