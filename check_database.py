#!/usr/bin/env python3
"""Check database for follow relationships"""
import sqlite3
import sys

# Connect to database
conn = sqlite3.connect('backend/app.db')
cursor = conn.cursor()

print("=" * 80)
print("DATABASE PERSISTENCE CHECK - Following System")
print("=" * 80)

# Check user_follows table
print("\n1. USER_FOLLOWS TABLE:")
print("-" * 80)
cursor.execute("SELECT COUNT(*) FROM user_follows")
count = cursor.fetchone()[0]
print(f"Total follow relationships: {count}")

if count > 0:
    print("\nAll follow relationships:")
    cursor.execute("SELECT follower_id, following_id, created_at FROM user_follows ORDER BY created_at DESC")
    rows = cursor.fetchall()
    for row in rows:
        print(f"  User {row[0]} follows User {row[1]} (created: {row[2]})")
else:
    print("  ⚠️  No follow relationships found in database!")

# Check users table
print("\n2. USERS TABLE (follower/following counts):")
print("-" * 80)
cursor.execute("""
    SELECT id, email, follower_count, following_count 
    FROM users 
    WHERE id IN (1, 2, 3, 4, 5)
    ORDER BY id
""")
users = cursor.fetchall()
for user in users:
    print(f"  User {user[0]} ({user[1]}): {user[2]} followers, {user[3]} following")

# Test query: Get followers of user 2
print("\n3. FOLLOWERS OF USER 2:")
print("-" * 80)
cursor.execute("""
    SELECT u.id, u.email, uf.created_at
    FROM user_follows uf
    JOIN users u ON u.id = uf.follower_id
    WHERE uf.following_id = 2
    ORDER BY uf.created_at DESC
""")
followers = cursor.fetchall()
if followers:
    for follower in followers:
        print(f"  User {follower[0]} ({follower[1]}) - followed at {follower[2]}")
else:
    print("  No followers found for User 2")

# Test query: Users that user 1 is following
print("\n4. USERS THAT USER 1 IS FOLLOWING:")
print("-" * 80)
cursor.execute("""
    SELECT u.id, u.email, uf.created_at
    FROM user_follows uf
    JOIN users u ON u.id = uf.following_id
    WHERE uf.follower_id = 1
    ORDER BY uf.created_at DESC
""")
following = cursor.fetchall()
if following:
    for followed in following:
        print(f"  User {followed[0]} ({followed[1]}) - followed at {followed[2]}")
else:
    print("  User 1 is not following anyone")

print("\n" + "=" * 80)
print("DATABASE CHECK COMPLETE")
print("=" * 80)

conn.close()

