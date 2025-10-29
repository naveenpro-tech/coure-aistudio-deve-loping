#!/usr/bin/env python3
"""Check users in database"""
import sqlite3

conn = sqlite3.connect('backend/app.db')
cursor = conn.cursor()

print("=" * 80)
print("USERS IN DATABASE")
print("=" * 80)

cursor.execute("SELECT id, email, full_name FROM users ORDER BY id LIMIT 10")
users = cursor.fetchall()

for user in users:
    print(f"User {user[0]}: {user[1]} ({user[2]})")

conn.close()

