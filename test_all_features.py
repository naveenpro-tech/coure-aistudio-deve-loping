#!/usr/bin/env python3
"""
Automated testing script for all platform features
Tests API endpoints and generates a comprehensive report
"""

import requests
import json
from datetime import datetime
from typing import Dict, List, Tuple

BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3000"

# Test results storage
test_results = []

def log_test(name: str, passed: bool, details: str = ""):
    """Log test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    test_results.append({
        "name": name,
        "passed": passed,
        "details": details,
        "timestamp": datetime.now().isoformat()
    })
    print(f"{status} - {name}")
    if details and not passed:
        print(f"  Details: {details}")

def test_health_check():
    """Test API health check"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        log_test("Health Check", response.status_code == 200, f"Status: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        log_test("Health Check", False, str(e))
        return False

def test_user_registration():
    """Test user registration"""
    try:
        payload = {
            "email": f"testuser_{datetime.now().timestamp()}@test.com",
            "password": "Test123!@#",
            "full_name": "Test User",
            "phone": "9876543210"
        }
        response = requests.post(f"{BASE_URL}/api/auth/register", json=payload)
        success = response.status_code in [200, 201]
        log_test("User Registration", success, f"Status: {response.status_code}")
        if success:
            return response.json()
        return None
    except Exception as e:
        log_test("User Registration", False, str(e))
        return None

def test_user_login(email: str, password: str):
    """Test user login"""
    try:
        payload = {
            "username": email,
            "password": password
        }
        response = requests.post(f"{BASE_URL}/api/auth/login", data=payload)
        success = response.status_code == 200
        log_test(f"User Login ({email})", success, f"Status: {response.status_code}")
        if success:
            return response.json().get("access_token")
        return None
    except Exception as e:
        log_test(f"User Login ({email})", False, str(e))
        return None

def test_get_packages(token: str = None):
    """Test getting packages"""
    try:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        response = requests.get(f"{BASE_URL}/api/packages", headers=headers)
        success = response.status_code == 200
        packages = response.json() if success else []
        log_test("Get Packages", success, f"Found {len(packages)} packages")
        return packages if success else []
    except Exception as e:
        log_test("Get Packages", False, str(e))
        return []

def test_get_courses(token: str = None):
    """Test getting courses"""
    try:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        response = requests.get(f"{BASE_URL}/api/courses", headers=headers)
        success = response.status_code == 200
        courses = response.json() if success else []
        log_test("Get Courses", success, f"Found {len(courses)} courses")
        return courses if success else []
    except Exception as e:
        log_test("Get Courses", False, str(e))
        return []

def test_get_user_profile(token: str):
    """Test getting user profile"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/api/users/me", headers=headers)
        success = response.status_code == 200
        log_test("Get User Profile", success, f"Status: {response.status_code}")
        return response.json() if success else None
    except Exception as e:
        log_test("Get User Profile", False, str(e))
        return None

def test_referral_code(token: str):
    """Test referral code generation"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/api/users/me", headers=headers)
        if response.status_code == 200:
            user = response.json()
            has_referral = "referral_code" in user and user["referral_code"]
            log_test("Referral Code Generation", has_referral, 
                    f"Code: {user.get('referral_code', 'N/A')}")
            return user.get("referral_code")
        log_test("Referral Code Generation", False, f"Status: {response.status_code}")
        return None
    except Exception as e:
        log_test("Referral Code Generation", False, str(e))
        return None

def test_studio_credits(token: str):
    """Test Studio credits system"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/api/studio/credits", headers=headers)
        success = response.status_code == 200
        if success:
            credits = response.json()
            log_test("Studio Credits", True, f"Balance: {credits.get('balance', 0)} credits")
            return credits
        log_test("Studio Credits", False, f"Status: {response.status_code}")
        return None
    except Exception as e:
        log_test("Studio Credits", False, str(e))
        return None

def test_community_posts(token: str = None):
    """Test community posts"""
    try:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        response = requests.get(f"{BASE_URL}/api/community/posts", headers=headers)
        success = response.status_code == 200
        posts = response.json() if success else []
        log_test("Community Posts", success, f"Found {len(posts)} posts")
        return posts if success else []
    except Exception as e:
        log_test("Community Posts", False, str(e))
        return []

def test_admin_dashboard(token: str):
    """Test admin dashboard access"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/api/admin/dashboard", headers=headers)
        success = response.status_code == 200
        log_test("Admin Dashboard", success, f"Status: {response.status_code}")
        return response.json() if success else None
    except Exception as e:
        log_test("Admin Dashboard", False, str(e))
        return None

def generate_report():
    """Generate test report"""
    total = len(test_results)
    passed = sum(1 for r in test_results if r["passed"])
    failed = total - passed
    
    print("\n" + "="*60)
    print("📊 TEST REPORT")
    print("="*60)
    print(f"Total Tests: {total}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"Success Rate: {(passed/total*100):.1f}%")
    print("="*60)
    
    if failed > 0:
        print("\n❌ Failed Tests:")
        for result in test_results:
            if not result["passed"]:
                print(f"  - {result['name']}: {result['details']}")
    
    # Save to file
    with open("test_report.json", "w") as f:
        json.dump({
            "summary": {
                "total": total,
                "passed": passed,
                "failed": failed,
                "success_rate": f"{(passed/total*100):.1f}%",
                "timestamp": datetime.now().isoformat()
            },
            "results": test_results
        }, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: test_report.json")

def main():
    print("🚀 Starting Automated Feature Testing\n")
    print(f"Backend URL: {BASE_URL}")
    print(f"Frontend URL: {FRONTEND_URL}\n")
    
    # Test 1: Health Check
    print("=" * 60)
    print("Phase 1: Basic API Tests")
    print("=" * 60)
    if not test_health_check():
        print("\n❌ Backend is not running! Please start the backend first.")
        return
    
    # Test 2: Public endpoints
    packages = test_get_packages()
    courses = test_get_courses()
    
    # Test 3: User Registration & Login
    print("\n" + "=" * 60)
    print("Phase 2: Authentication Tests")
    print("=" * 60)
    
    # Test with existing user
    admin_token = test_user_login("naveenvide@gmail.com", "admin123")
    user1_token = test_user_login("user1@test.com", "password123")
    
    # Test 4: Authenticated endpoints
    if user1_token:
        print("\n" + "=" * 60)
        print("Phase 3: User Feature Tests")
        print("=" * 60)
        test_get_user_profile(user1_token)
        test_referral_code(user1_token)
        test_studio_credits(user1_token)
        test_community_posts(user1_token)
    
    # Test 5: Admin endpoints
    if admin_token:
        print("\n" + "=" * 60)
        print("Phase 4: Admin Feature Tests")
        print("=" * 60)
        test_admin_dashboard(admin_token)
    
    # Generate report
    generate_report()
    
    print("\n✅ Testing Complete!")
    print(f"\n🌐 Access the application:")
    print(f"  Frontend: {FRONTEND_URL}")
    print(f"  Backend API Docs: {BASE_URL}/docs")

if __name__ == "__main__":
    main()

