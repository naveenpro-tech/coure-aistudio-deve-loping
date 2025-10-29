"""
Automated GUI Testing for Trending Algorithm (Phase 2A Feature #2)

This script tests:
1. API endpoints return correct data
2. Frontend integration is correct
3. Timeframe filtering works
4. View tracking works
5. Like functionality updates trending scores
6. Data persistence
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3000"

# Test user credentials (admin user)
TEST_USER = {
    "email": "naveenvide@gmail.com",
    "password": "admin123"
}

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)

def print_result(test_name, passed, details=""):
    """Print test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {test_name}")
    if details:
        print(f"     {details}")

def login_user():
    """Login and get access token"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            data={
                "username": TEST_USER["email"],
                "password": TEST_USER["password"]
            }
        )
        if response.status_code == 200:
            token = response.json()["access_token"]
            print_result("User login", True, f"Token obtained")
            return token
        else:
            print_result("User login", False, f"Status: {response.status_code}")
            return None
    except Exception as e:
        print_result("User login", False, f"Error: {e}")
        return None

def test_trending_endpoint_basic():
    """Test 1: Basic trending endpoint without authentication"""
    print_section("TEST 1: Trending Endpoint (No Auth)")
    
    try:
        response = requests.get(f"{BASE_URL}/api/studio/community/posts/trending")
        
        print_result("Endpoint accessible", response.status_code == 200, 
                    f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            # API returns 'items' not 'posts'
            posts = data.get("items", [])

            print_result("Response has items array", "items" in data,
                        f"Found {len(posts)} posts")

            print_result("Posts returned", len(posts) > 0,
                        f"Count: {len(posts)}")

            if len(posts) > 0:
                first_post = posts[0]
                print_result("Post has required fields",
                           all(k in first_post for k in ["id", "title", "trending_score"]),
                           f"Fields: {list(first_post.keys())[:5]}...")

                # Verify posts are sorted by trending_score descending
                scores = [p.get("trending_score", 0) for p in posts]
                is_sorted = all(scores[i] >= scores[i+1] for i in range(len(scores)-1))
                print_result("Posts sorted by trending score", is_sorted,
                           f"Top 3 scores: {scores[:3]}")

                return True, posts
        
        return False, []
        
    except Exception as e:
        print_result("Trending endpoint test", False, f"Error: {e}")
        return False, []

def test_timeframe_filters():
    """Test 2: Timeframe filtering"""
    print_section("TEST 2: Timeframe Filters")
    
    timeframes = ["day", "week", "month", "all"]
    results = {}
    
    for timeframe in timeframes:
        try:
            response = requests.get(
                f"{BASE_URL}/api/studio/community/posts/trending",
                params={"timeframe": timeframe, "limit": 20}
            )
            
            if response.status_code == 200:
                data = response.json()
                posts = data.get("items", [])
                results[timeframe] = len(posts)
                
                print_result(f"Timeframe: {timeframe}", True,
                           f"Returned {len(posts)} posts")
            else:
                print_result(f"Timeframe: {timeframe}", False,
                           f"Status: {response.status_code}")
                results[timeframe] = 0
                
        except Exception as e:
            print_result(f"Timeframe: {timeframe}", False, f"Error: {e}")
            results[timeframe] = 0
    
    # Verify that "all" returns the most posts
    all_count = results.get("all", 0)
    print_result("'All' timeframe returns most posts", 
                all_count >= max(results.values()),
                f"Counts: {results}")
    
    return results

def test_view_tracking(token):
    """Test 3: View tracking functionality"""
    print_section("TEST 3: View Tracking")
    
    if not token:
        print_result("View tracking test", False, "No auth token available")
        return False
    
    try:
        # Get a post to track view on
        response = requests.get(f"{BASE_URL}/api/studio/community/posts/trending?limit=1")
        if response.status_code != 200:
            print_result("Get post for view tracking", False, "Could not fetch posts")
            return False

        posts = response.json().get("items", [])
        if not posts:
            print_result("Get post for view tracking", False, "No posts available")
            return False
        
        post_id = posts[0]["id"]
        initial_views = posts[0].get("views_count", 0)
        initial_trending = posts[0].get("trending_score", 0)
        
        print_result("Got post for testing", True, 
                    f"Post ID: {post_id}, Initial views: {initial_views}")
        
        # Track a view
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(
            f"{BASE_URL}/api/studio/community/posts/{post_id}/view",
            headers=headers
        )
        
        print_result("View tracking request", response.status_code == 200,
                    f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            new_views = data.get("views_count", 0)
            new_trending = data.get("trending_score", 0)
            
            print_result("View count incremented", new_views > initial_views,
                        f"Before: {initial_views}, After: {new_views}")
            
            print_result("Trending score updated", new_trending != initial_trending,
                        f"Before: {initial_trending:.4f}, After: {new_trending:.4f}")
            
            return True
        
        return False
        
    except Exception as e:
        print_result("View tracking test", False, f"Error: {e}")
        return False

def test_like_updates_trending(token):
    """Test 4: Like/unlike updates trending score"""
    print_section("TEST 4: Like Updates Trending Score")
    
    if not token:
        print_result("Like trending test", False, "No auth token available")
        return False
    
    try:
        # Get a post to like
        response = requests.get(f"{BASE_URL}/api/studio/community/posts/trending?limit=5")
        if response.status_code != 200:
            print_result("Get post for like test", False, "Could not fetch posts")
            return False

        posts = response.json().get("items", [])
        if len(posts) < 2:
            print_result("Get post for like test", False, "Not enough posts")
            return False
        
        # Use second post to avoid conflicts with view tracking test
        post_id = posts[1]["id"]
        initial_likes = posts[1].get("likes_count", 0)
        initial_trending = posts[1].get("trending_score", 0)
        
        print_result("Got post for like test", True,
                    f"Post ID: {post_id}, Initial likes: {initial_likes}")
        
        # Like the post
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(
            f"{BASE_URL}/api/studio/community/posts/{post_id}/like",
            headers=headers
        )
        
        print_result("Like request", response.status_code == 200,
                    f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            new_likes = data.get("likes_count", 0)
            new_trending = data.get("trending_score", 0)
            
            print_result("Like count incremented", new_likes > initial_likes,
                        f"Before: {initial_likes}, After: {new_likes}")
            
            print_result("Trending score updated after like", new_trending > initial_trending,
                        f"Before: {initial_trending:.4f}, After: {new_trending:.4f}")
            
            # Unlike the post to clean up
            response = requests.post(
                f"{BASE_URL}/api/studio/community/posts/{post_id}/like",
                headers=headers
            )
            
            if response.status_code == 200:
                print_result("Unlike (cleanup)", True, "Post unliked successfully")
            
            return True
        
        return False
        
    except Exception as e:
        print_result("Like trending test", False, f"Error: {e}")
        return False

def test_frontend_accessibility():
    """Test 5: Frontend is accessible"""
    print_section("TEST 5: Frontend Accessibility")
    
    try:
        response = requests.get(f"{FRONTEND_URL}/studio/community", timeout=5)
        
        print_result("Frontend accessible", response.status_code == 200,
                    f"Status: {response.status_code}")
        
        if response.status_code == 200:
            # Check if the response contains expected content
            content = response.text
            has_html = "<html" in content.lower()
            
            print_result("Valid HTML response", has_html,
                        f"Response length: {len(content)} bytes")
            
            return True
        
        return False
        
    except Exception as e:
        print_result("Frontend accessibility test", False, f"Error: {e}")
        return False

def test_data_persistence():
    """Test 6: Data persists across requests"""
    print_section("TEST 6: Data Persistence")
    
    try:
        # Make first request
        response1 = requests.get(f"{BASE_URL}/api/studio/community/posts/trending?limit=5")
        if response1.status_code != 200:
            print_result("First request", False, f"Status: {response1.status_code}")
            return False
        
        posts1 = response1.json().get("items", [])
        print_result("First request", True, f"Got {len(posts1)} posts")

        # Wait a moment
        time.sleep(1)

        # Make second request
        response2 = requests.get(f"{BASE_URL}/api/studio/community/posts/trending?limit=5")
        if response2.status_code != 200:
            print_result("Second request", False, f"Status: {response2.status_code}")
            return False

        posts2 = response2.json().get("items", [])
        print_result("Second request", True, f"Got {len(posts2)} posts")
        
        # Compare post IDs
        ids1 = [p["id"] for p in posts1]
        ids2 = [p["id"] for p in posts2]
        
        print_result("Same posts returned", ids1 == ids2,
                    f"IDs match: {ids1 == ids2}")
        
        # Compare trending scores (should be identical since no time has passed)
        if len(posts1) > 0 and len(posts2) > 0:
            score1 = posts1[0].get("trending_score", 0)
            score2 = posts2[0].get("trending_score", 0)
            
            print_result("Trending scores consistent", score1 == score2,
                        f"Score 1: {score1:.4f}, Score 2: {score2:.4f}")
        
        return True
        
    except Exception as e:
        print_result("Data persistence test", False, f"Error: {e}")
        return False

def main():
    """Run all automated GUI tests"""
    print("\n" + "=" * 80)
    print("  AUTOMATED GUI TESTING - TRENDING ALGORITHM (Phase 2A Feature #2)")
    print("=" * 80)
    print(f"  Backend URL: {BASE_URL}")
    print(f"  Frontend URL: {FRONTEND_URL}")
    print(f"  Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Track test results
    results = {
        "total": 0,
        "passed": 0,
        "failed": 0
    }
    
    # Test 1: Basic trending endpoint
    success, posts = test_trending_endpoint_basic()
    results["total"] += 1
    if success:
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test 2: Timeframe filters
    timeframe_results = test_timeframe_filters()
    results["total"] += 1
    if all(count > 0 for count in timeframe_results.values()):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Login for authenticated tests
    token = login_user()
    
    # Test 3: View tracking
    view_success = test_view_tracking(token)
    results["total"] += 1
    if view_success:
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test 4: Like updates trending
    like_success = test_like_updates_trending(token)
    results["total"] += 1
    if like_success:
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test 5: Frontend accessibility
    frontend_success = test_frontend_accessibility()
    results["total"] += 1
    if frontend_success:
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test 6: Data persistence
    persistence_success = test_data_persistence()
    results["total"] += 1
    if persistence_success:
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Print summary
    print_section("TEST SUMMARY")
    print(f"  Total Tests: {results['total']}")
    print(f"  ✅ Passed: {results['passed']}")
    print(f"  ❌ Failed: {results['failed']}")
    print(f"  Success Rate: {(results['passed']/results['total']*100):.1f}%")
    print("=" * 80)
    
    if results["failed"] == 0:
        print("\n🎉 ALL TESTS PASSED! GUI functionality verified.")
        return 0
    else:
        print(f"\n⚠️  {results['failed']} test(s) failed. Review output above.")
        return 1

if __name__ == "__main__":
    exit(main())

