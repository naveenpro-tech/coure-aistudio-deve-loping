#!/bin/bash

echo "=========================================="
echo "FOLLOW PERSISTENCE TEST"
echo "=========================================="

# Login as admin (naveenvide@gmail.com)
echo ""
echo "1. Logging in as admin (naveenvide@gmail.com)..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"naveenvide@gmail.com","password":"admin123"}')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "❌ Login failed!"
  echo "Response: $LOGIN_RESPONSE"
  exit 1
fi

echo "✅ Login successful"

# Get current user info
echo ""
echo "2. Getting current user info..."
ME_RESPONSE=$(curl -s -X GET http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer $TOKEN")

MY_ID=$(echo $ME_RESPONSE | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)
echo "   My user ID: $MY_ID"

# Calculate a different user ID to follow
TARGET_ID=$((MY_ID + 1))
echo "   Target user ID to follow: $TARGET_ID"

# Check database before follow
echo ""
echo "3. Checking database BEFORE follow..."
python3 -c "
import sqlite3
conn = sqlite3.connect('backend/app.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM user_follows')
count = cursor.fetchone()[0]
print(f'   Follow relationships in database: {count}')
conn.close()
"

# Follow the target user
echo ""
echo "4. Following user $TARGET_ID..."
FOLLOW_RESPONSE=$(curl -s -X POST http://localhost:8000/api/follows/follow \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d "{\"user_id\":$TARGET_ID}")

echo "   Response: $FOLLOW_RESPONSE"

# Wait for database commit
echo ""
echo "5. Waiting 3 seconds for database commit..."
sleep 3

# Check database after follow
echo ""
echo "6. Checking database AFTER follow..."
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
echo "Check backend logs for detailed logging"
echo "=========================================="

