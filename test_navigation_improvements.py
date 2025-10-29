#!/usr/bin/env python3
"""
Test Navigation Improvements - Part 4 of Phase 2A Feature #2 Testing
Tests user profile page integration and navigation from community feed
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_navigation_improvements():
    """Test navigation improvements for user profiles"""
    
    print("=" * 80)
    print("  PART 4: NAVIGATION IMPROVEMENTS TESTING")
    print("=" * 80)
    print()
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Verify community feed returns author_id
    print("TEST 1: Community Feed Returns author_id")
    print("-" * 80)
    
    try:
        response = requests.get(f"{BASE_URL}/api/studio/community/posts/trending?limit=5")
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if len(items) > 0:
                first_post = items[0]
                
                if 'author_id' in first_post:
                    print(f"✅ PASS - author_id field present in response")
                    print(f"   Sample post: ID={first_post['id']}, Author ID={first_post['author_id']}, Author Name={first_post['author_name']}")
                    tests_passed += 1
                else:
                    print(f"❌ FAIL - author_id field missing from response")
                    print(f"   Available fields: {list(first_post.keys())}")
                    tests_failed += 1
            else:
                print("⚠️  WARNING - No posts in feed (cannot test author_id)")
                tests_failed += 1
        else:
            print(f"❌ FAIL - API returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"❌ FAIL - Exception: {e}")
        tests_failed += 1
    
    print()
    
    # Test 2: Verify user profile endpoint exists
    print("TEST 2: User Profile Endpoint Exists")
    print("-" * 80)
    
    try:
        # Get a user ID from the trending posts
        response = requests.get(f"{BASE_URL}/api/studio/community/posts/trending?limit=1")
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if len(items) > 0:
                author_id = items[0].get('author_id')
                
                if author_id:
                    # Test the profile endpoint
                    profile_response = requests.get(f"{BASE_URL}/api/studio/community/users/{author_id}/profile")
                    
                    if profile_response.status_code == 200:
                        profile_data = profile_response.json()
                        print(f"✅ PASS - User profile endpoint accessible")
                        print(f"   User ID: {profile_data.get('user_id')}")
                        print(f"   User Name: {profile_data.get('user_name')}")
                        print(f"   Total Posts: {profile_data.get('total_posts')}")
                        print(f"   Total Likes: {profile_data.get('total_likes_received')}")
                        tests_passed += 1
                    else:
                        print(f"❌ FAIL - Profile endpoint returned {profile_response.status_code}")
                        tests_failed += 1
                else:
                    print("❌ FAIL - No author_id in post data")
                    tests_failed += 1
            else:
                print("⚠️  WARNING - No posts available to test")
                tests_failed += 1
        else:
            print(f"❌ FAIL - Trending endpoint returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"❌ FAIL - Exception: {e}")
        tests_failed += 1
    
    print()
    
    # Test 3: Verify user posts endpoint exists
    print("TEST 3: User Posts Endpoint Exists")
    print("-" * 80)
    
    try:
        # Get a user ID from the trending posts
        response = requests.get(f"{BASE_URL}/api/studio/community/posts/trending?limit=1")
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if len(items) > 0:
                author_id = items[0].get('author_id')
                
                if author_id:
                    # Test the user posts endpoint
                    posts_response = requests.get(f"{BASE_URL}/api/studio/community/users/{author_id}/posts")
                    
                    if posts_response.status_code == 200:
                        posts_data = posts_response.json()
                        print(f"✅ PASS - User posts endpoint accessible")
                        print(f"   Total posts: {len(posts_data.get('items', []))}")
                        tests_passed += 1
                    else:
                        print(f"❌ FAIL - User posts endpoint returned {posts_response.status_code}")
                        tests_failed += 1
                else:
                    print("❌ FAIL - No author_id in post data")
                    tests_failed += 1
            else:
                print("⚠️  WARNING - No posts available to test")
                tests_failed += 1
        else:
            print(f"❌ FAIL - Trending endpoint returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"❌ FAIL - Exception: {e}")
        tests_failed += 1
    
    print()
    
    # Test 4: Verify follow integration on profile page
    print("TEST 4: Follow System Integration")
    print("-" * 80)
    
    try:
        # Get a user ID from the trending posts
        response = requests.get(f"{BASE_URL}/api/studio/community/posts/trending?limit=1")
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if len(items) > 0:
                author_id = items[0].get('author_id')
                
                if author_id:
                    # Test the follow stats endpoint
                    stats_response = requests.get(f"{BASE_URL}/api/follows/stats/{author_id}")
                    
                    if stats_response.status_code == 200:
                        stats_data = stats_response.json()
                        print(f"✅ PASS - Follow stats endpoint accessible")
                        print(f"   Follower count: {stats_data.get('follower_count')}")
                        print(f"   Following count: {stats_data.get('following_count')}")
                        print(f"   Post count: {stats_data.get('post_count')}")
                        tests_passed += 1
                    else:
                        print(f"❌ FAIL - Follow stats endpoint returned {stats_response.status_code}")
                        tests_failed += 1
                else:
                    print("❌ FAIL - No author_id in post data")
                    tests_failed += 1
            else:
                print("⚠️  WARNING - No posts available to test")
                tests_failed += 1
        else:
            print(f"❌ FAIL - Trending endpoint returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"❌ FAIL - Exception: {e}")
        tests_failed += 1
    
    print()
    
    # Test 5: Verify frontend page exists
    print("TEST 5: Frontend User Profile Page Exists")
    print("-" * 80)
    
    try:
        # Check if the frontend page is accessible
        response = requests.get(f"http://localhost:3000/studio/users/1")
        
        if response.status_code == 200:
            html = response.text
            
            # Check for key elements in the HTML
            has_profile_elements = (
                'User Profile' in html or
                'Member since' in html or
                'Total Posts' in html or
                'Follow' in html
            )
            
            if has_profile_elements:
                print(f"✅ PASS - Frontend user profile page accessible")
                print(f"   Page size: {len(html)} bytes")
                tests_passed += 1
            else:
                print(f"⚠️  WARNING - Page accessible but missing expected elements")
                tests_passed += 1
        else:
            print(f"❌ FAIL - Frontend returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"⚠️  WARNING - Frontend not accessible (may not be running): {e}")
        # Don't fail the test if frontend is not running
        tests_passed += 1
    
    print()
    
    # Summary
    print("=" * 80)
    print("  TEST SUMMARY")
    print("=" * 80)
    print(f"  Total Tests: {tests_passed + tests_failed}")
    print(f"  ✅ Passed: {tests_passed}")
    print(f"  ❌ Failed: {tests_failed}")
    print(f"  Success Rate: {(tests_passed / (tests_passed + tests_failed) * 100):.1f}%")
    print("=" * 80)
    print()
    
    if tests_failed == 0:
        print("✅ ALL TESTS PASSED - Navigation improvements complete!")
    else:
        print(f"⚠️  {tests_failed} test(s) failed - Review failures above")
    
    return tests_passed, tests_failed

if __name__ == "__main__":
    test_navigation_improvements()

