#!/bin/bash

echo "=========================================="
echo "FOLLOW PERSISTENCE TEST (using curl)"
echo "=========================================="

# Step 1: Login as user 1
echo ""
echo "1. Logging in as user1@test.com..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user1@test.com","password":"password123"}')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "❌ Login failed!"
  echo "Response: $LOGIN_RESPONSE"
  exit 1
fi

echo "✅ Login successful"
echo "Token: ${TOKEN:0:20}..."

# Step 2: Check database before follow
echo ""
echo "2. Checking database BEFORE follow..."
python3 -c "
import sqlite3
conn = sqlite3.connect('backend/app.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM user_follows')
count = cursor.fetchone()[0]
print(f'   Follow relationships in database: {count}')
conn.close()
"

# Step 3: Follow user 2
echo ""
echo "3. Following user 2..."
FOLLOW_RESPONSE=$(curl -s -X POST http://localhost:8000/api/follows/follow \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"user_id":2}')

echo "   Response: $FOLLOW_RESPONSE"

# Step 4: Wait for database commit
echo ""
echo "4. Waiting 2 seconds for database commit..."
sleep 2

# Step 5: Check database after follow
echo ""
echo "5. Checking database AFTER follow..."
python3 -c "
import sqlite3
conn = sqlite3.connect('backend/app.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM user_follows')
count = cursor.fetchone()[0]
print(f'   Follow relationships in database: {count}')

if count > 0:
    cursor.execute('SELECT follower_id, following_id, created_at FROM user_follows')
    rows = cursor.fetchall()
    print(f'   Records:')
    for row in rows:
        print(f'      User {row[0]} follows User {row[1]} (created: {row[2]})')
else:
    print('   ❌ NO RECORDS FOUND - DATA NOT PERSISTING!')
conn.close()
"

echo ""
echo "=========================================="
echo "TEST COMPLETE"
echo "=========================================="

