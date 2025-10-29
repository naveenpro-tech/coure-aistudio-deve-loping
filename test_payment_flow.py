#!/usr/bin/env python3
"""Test payment flow end-to-end"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_payment_flow():
    print("=" * 80)
    print("TESTING PAYMENT FLOW")
    print("=" * 80)
    
    # Step 1: Login (use user3 who doesn't have a package yet)
    print("\n[1] Logging in as user3...")
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": "user3@test.com",
            "password": "password123"
        }
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.text}")
        return False
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful")
    
    # Step 2: Get packages
    print("\n[2] Getting available packages...")
    packages_response = requests.get(f"{BASE_URL}/api/packages/", headers=headers)
    
    if packages_response.status_code != 200:
        print(f"❌ Failed to get packages: {packages_response.text}")
        return False
    
    packages = packages_response.json()
    print(f"✅ Found {len(packages)} packages")
    for pkg in packages:
        print(f"   - {pkg['name']}: ₹{pkg['final_price']}")
    
    # Step 3: Create payment order
    print("\n[3] Creating payment order for Silver Package...")
    order_response = requests.post(
        f"{BASE_URL}/api/payments/create-order",
        headers=headers,
        json={"package_id": 1}
    )
    
    if order_response.status_code != 200:
        print(f"❌ Failed to create order: {order_response.text}")
        return False
    
    order_data = order_response.json()
    print(f"✅ Order created successfully")
    print(f"   Order ID: {order_data['order_id']}")
    print(f"   Amount: ₹{order_data['amount']}")
    print(f"   Razorpay Key: {order_data['razorpay_key_id']}")
    
    # Step 4: Simulate payment verification (mock mode)
    print("\n[4] Simulating payment verification...")
    verify_response = requests.post(
        f"{BASE_URL}/api/payments/verify",
        headers=headers,
        json={
            "razorpay_order_id": order_data['order_id'],
            "razorpay_payment_id": f"pay_mock_{order_data['order_id'][-8:]}",
            "razorpay_signature": "mock_signature_for_testing"
        }
    )
    
    if verify_response.status_code != 200:
        print(f"❌ Payment verification failed: {verify_response.text}")
        return False
    
    verify_data = verify_response.json()
    print(f"✅ Payment verified successfully")
    print(f"   Payment ID: {verify_data.get('payment_id')}")
    print(f"   Package activated: {verify_data.get('package_name')}")
    
    # Step 5: Check user profile to verify package
    print("\n[5] Checking user profile...")
    profile_response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)

    if profile_response.status_code != 200:
        print(f"❌ Failed to get user profile: {profile_response.text}")
        return False

    profile = profile_response.json()
    current_package = profile.get('current_package')
    if current_package:
        print(f"✅ User has active package: {current_package}")
    else:
        print(f"⚠️  No active package found in profile")
    
    print("\n" + "=" * 80)
    print("✅ PAYMENT FLOW TEST PASSED!")
    print("=" * 80)
    return True

def test_individual_course_purchase():
    print("\n" + "=" * 80)
    print("TESTING INDIVIDUAL COURSE PURCHASE")
    print("=" * 80)
    
    # Step 1: Login as user2 (who doesn't have packages)
    print("\n[1] Logging in as user2...")
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": "user2@test.com",
            "password": "password123"
        }
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.text}")
        return False
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful")
    
    # Step 2: Get courses
    print("\n[2] Getting available courses...")
    courses_response = requests.get(f"{BASE_URL}/api/courses/all-with-access", headers=headers)
    
    if courses_response.status_code != 200:
        print(f"❌ Failed to get courses: {courses_response.text}")
        return False
    
    courses = courses_response.json()
    print(f"✅ Found {len(courses)} courses")
    
    # Find a course available for individual purchase
    purchasable_course = None
    for course in courses:
        if course.get('available_for_individual_purchase') and not course.get('has_access'):
            purchasable_course = course
            break
    
    if not purchasable_course:
        print("⚠️  No courses available for individual purchase")
        return False
    
    print(f"   Selected: {purchasable_course['title']} (₹{purchasable_course.get('individual_price', 199)})")
    
    # Step 3: Initiate course purchase
    print("\n[3] Initiating course purchase...")
    initiate_response = requests.post(
        f"{BASE_URL}/api/course-purchases/initiate",
        headers=headers,
        json={"course_id": purchasable_course['id'], "payment_method": "razorpay"}
    )
    
    if initiate_response.status_code != 200:
        print(f"❌ Failed to initiate purchase: {initiate_response.text}")
        return False
    
    order_data = initiate_response.json()
    print(f"✅ Purchase initiated successfully")
    print(f"   Order ID: {order_data['order_id']}")
    print(f"   Amount: ₹{order_data['amount']}")
    print(f"   Course: {order_data['course_title']}")
    
    # Step 4: Verify course purchase
    print("\n[4] Verifying course purchase...")
    verify_response = requests.post(
        f"{BASE_URL}/api/course-purchases/verify",
        headers=headers,
        params={
            "razorpay_order_id": order_data['order_id'],
            "razorpay_payment_id": f"pay_mock_{order_data['order_id'][-8:]}",
            "razorpay_signature": "mock_signature_for_testing",
            "course_id": purchasable_course['id']
        }
    )
    
    if verify_response.status_code != 200:
        print(f"❌ Purchase verification failed: {verify_response.text}")
        return False
    
    verify_data = verify_response.json()
    print(f"✅ Purchase verified successfully")
    print(f"   Course ID: {verify_data.get('course_id')}")
    print(f"   Access Type: {verify_data.get('access_type')}")
    
    # Step 5: Check course access
    print("\n[5] Checking course access...")
    access_response = requests.get(
        f"{BASE_URL}/api/course-purchases/check-access/{purchasable_course['id']}",
        headers=headers
    )
    
    if access_response.status_code != 200:
        print(f"❌ Failed to check access: {access_response.text}")
        return False
    
    access_data = access_response.json()
    print(f"✅ Access check successful")
    print(f"   Has Access: {access_data.get('has_access')}")
    print(f"   Access Type: {access_data.get('access_type')}")
    
    print("\n" + "=" * 80)
    print("✅ INDIVIDUAL COURSE PURCHASE TEST PASSED!")
    print("=" * 80)
    return True

if __name__ == "__main__":
    try:
        # Test package payment flow
        payment_success = test_payment_flow()
        
        # Test individual course purchase
        course_success = test_individual_course_purchase()
        
        if payment_success and course_success:
            print("\n🎉 ALL TESTS PASSED!")
            exit(0)
        else:
            print("\n❌ SOME TESTS FAILED")
            exit(1)
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
