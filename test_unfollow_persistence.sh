#!/bin/bash

echo "=========================================="
echo "UNFOLLOW PERSISTENCE TEST"
echo "=========================================="

# Login as admin
echo ""
echo "1. Logging in as admin..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"naveenvide@gmail.com","password":"admin123"}')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "❌ Login failed!"
  exit 1
fi

echo "✅ Login successful"

# Check database before unfollow
echo ""
echo "2. Checking database BEFORE unfollow..."
python3 -c "
import sqlite3
conn = sqlite3.connect('backend/app.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM user_follows')
count = cursor.fetchone()[0]
print(f'   Follow relationships in database: {count}')
conn.close()
"

# Unfollow user 2
echo ""
echo "3. Unfollowing user 2..."
UNFOLLOW_RESPONSE=$(curl -s -X POST http://localhost:8000/api/follows/unfollow \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"user_id":2}')

echo "   Response: $UNFOLLOW_RESPONSE"

# Wait for database commit
echo ""
echo "4. Waiting 2 seconds for database commit..."
sleep 2

# Check database after unfollow
echo ""
echo "5. Checking database AFTER unfollow..."
python3 -c "
import sqlite3
conn = sqlite3.connect('backend/app.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM user_follows')
count = cursor.fetchone()[0]
print(f'   Follow relationships in database: {count}')

if count == 0:
    print('   ✅ SUCCESS! Unfollow persisted - database is empty')
else:
    cursor.execute('SELECT follower_id, following_id, created_at FROM user_follows')
    rows = cursor.fetchall()
    print(f'   Records still in database:')
    for row in rows:
        print(f'      User {row[0]} follows User {row[1]} (created: {row[2]})')
conn.close()
"

echo ""
echo "=========================================="
echo "TEST COMPLETE"
echo "=========================================="

