# 🚀 Quick Test: Following System

**Feature**: Phase 2A Feature #1 - User Following System  
**Status**: Ready for Testing  
**Time Required**: 5-10 minutes

---

## 🎯 Quick Start

### 1. Start the Application

**Terminal 1 - Backend**:
```bash
cd backend
source venv/bin/activate  # or just: cd backend && uvicorn app.main:app --reload
uvicorn app.main:app --reload
```

**Terminal 2 - Frontend**:
```bash
cd frontend
npm run dev
```

**Access**:
- Frontend: http://localhost:3000
- Backend API Docs: http://localhost:8000/docs

---

### 2. Login

**Test Users** (from seed data):
- Email: `user1@test.com` / Password: `password123`
- Email: `user2@test.com` / Password: `password123`
- Email: `user3@test.com` / Password: `password123`

**Login URL**: http://localhost:3000/login

---

### 3. Navigate to User Profile

**Option A - Via Community Feed**:
1. Go to http://localhost:3000/studio/community
2. Click on any post
3. Click on the author's name
4. You'll be on their profile page

**Option B - Direct URL**:
1. Go to http://localhost:3000/studio/users/2
   (Replace `2` with any user ID)

---

### 4. Test Follow Button

**What to Look For**:
- ✅ "Follow" button appears in the profile header (top right)
- ✅ Click "Follow" → Button changes to "Following"
- ✅ Success toast appears: "You are now following [Name]"
- ✅ Follower count increases by 1
- ✅ Click "Following" → Button changes back to "Follow"
- ✅ Success toast appears: "You unfollowed [Name]"
- ✅ Follower count decreases by 1

---

### 5. Test Followers/Following Lists

**What to Look For**:
- ✅ "Connections" card appears below the profile header
- ✅ Two tabs: "Followers" and "Following"
- ✅ Each tab shows the count: "Followers (5)"
- ✅ User cards display:
  - Avatar with initials
  - Full name and username
  - Bio (if available)
  - Follower count and post count
  - Social media links (if available)
  - "Follows you" badge (if they follow you back)
  - Follow/Following button
- ✅ Click "Follow" on a user in the list → Button updates
- ✅ Switch between tabs → Data loads correctly

---

### 6. Test Stats Display

**What to Look For**:
- ✅ Profile header shows 5 stats:
  - Posts
  - Followers
  - Following
  - Likes
  - Remixes
- ✅ Follower count updates when you follow/unfollow
- ✅ Stats are accurate

---

## ✅ Quick Checklist

Test these scenarios:

- [ ] Follow a user → Button changes to "Following"
- [ ] Unfollow a user → Button changes to "Follow"
- [ ] View Followers list → Shows users correctly
- [ ] View Following list → Shows users correctly
- [ ] Follow from Followers list → Works correctly
- [ ] Stats update in real-time → Follower count changes
- [ ] Cannot follow yourself → No button on your own profile
- [ ] Navigate away and back → Follow status persists

---

## 🐛 Report Issues

If you find any issues, please note:
1. **What you did** (steps to reproduce)
2. **What you expected** (expected behavior)
3. **What happened** (actual behavior)
4. **Screenshots** (if applicable)
5. **Console errors** (open browser DevTools → Console)

---

## 📊 Backend API Testing (Optional)

If you want to test the API directly:

**Open**: http://localhost:8000/docs

**Try These Endpoints**:
1. `POST /api/follows/follow` - Follow a user
2. `POST /api/follows/unfollow` - Unfollow a user
3. `GET /api/follows/followers/{user_id}` - Get followers
4. `GET /api/follows/following/{user_id}` - Get following
5. `GET /api/follows/stats/{user_id}` - Get stats

**Note**: You need to be logged in (use the "Authorize" button in Swagger UI)

---

## 🎉 Success Criteria

The feature is working correctly if:
- ✅ All items in the Quick Checklist pass
- ✅ No console errors in browser DevTools
- ✅ No errors in backend terminal
- ✅ UI is responsive and smooth
- ✅ Data persists across page refreshes

---

## 📞 Next Steps

After testing:
1. **If everything works**: Reply "Following System works! ✅"
2. **If you find issues**: Report them with details
3. **Then**: I'll move to Feature #2 (Trending Algorithm)

---

**Happy Testing! 🚀**

