# 🧪 Phase 2A Feature #1: Following System - Testing Guide

**Feature**: User Following System  
**Status**: ✅ Implementation Complete - Ready for GUI Testing  
**Date**: October 28, 2025

---

## 📋 IMPLEMENTATION SUMMARY

### ✅ Backend API (Complete)
**File**: `backend/app/api/follows.py`

**Endpoints Created**:
1. `POST /api/follows/follow` - Follow a user
2. `POST /api/follows/unfollow` - Unfollow a user
3. `GET /api/follows/status/{user_id}` - Check follow status
4. `GET /api/follows/followers/{user_id}` - Get followers list (paginated)
5. `GET /api/follows/following/{user_id}` - Get following list (paginated)
6. `GET /api/follows/stats/{user_id}` - Get follow statistics
7. `GET /api/follows/suggestions` - Get suggested users to follow

**Schemas Created**:
- `backend/app/schemas/follow.py` - All request/response models

**Database**:
- `UserFollow` model already exists (created in Phase 2A database migration)
- Relationships properly configured with User model

---

### ✅ Frontend UI (Complete)

**Components Created**:
1. **FollowButton** (`frontend/components/studio/FollowButton.tsx`)
   - Reusable follow/unfollow button
   - Auto-checks follow status on mount
   - Loading states and error handling
   - Customizable variant, size, icon display

2. **FollowList** (`frontend/components/studio/FollowList.tsx`)
   - Tabbed interface (Followers / Following)
   - Paginated lists with "Load More" functionality
   - User cards with profile info, stats, social links
   - Integrated FollowButton for each user
   - Empty states for no followers/following

**Pages Enhanced**:
- `frontend/app/studio/users/[id]/page.tsx` - User profile page
  - Added FollowButton in header
  - Added follower/following counts in stats
  - Added FollowList component below profile
  - Real-time stat updates on follow/unfollow

**API Integration**:
- `frontend/lib/api.ts` - Added `followsAPI` with all endpoints

---

## 🧪 TESTING INSTRUCTIONS

### Prerequisites
1. **Backend Running**: `cd backend && uvicorn app.main:app --reload`
2. **Frontend Running**: `cd frontend && npm run dev`
3. **Test Users**: You need at least 2 user accounts to test following

---

### Test Case 1: Follow a User ✅

**Steps**:
1. Login as User A
2. Navigate to `/studio/community` (Community Feed)
3. Click on any post to view post details
4. Click on the author's name to go to their profile
5. You should see a **"Follow"** button in the profile header
6. Click the **"Follow"** button

**Expected Results**:
- ✅ Button changes to **"Following"** with outline style
- ✅ Success toast: "You are now following [User Name]"
- ✅ Follower count increases by 1
- ✅ Button shows loading spinner during request
- ✅ No page refresh required

**API Call**:
```
POST /api/follows/follow
Body: { "user_id": 2 }
Response: {
  "success": true,
  "message": "You are now following John Doe",
  "is_following": true,
  "follower_count": 5,
  "following_count": 3
}
```

---

### Test Case 2: Unfollow a User ✅

**Steps**:
1. While on the same user profile (from Test Case 1)
2. Click the **"Following"** button

**Expected Results**:
- ✅ Button changes back to **"Follow"** with default style
- ✅ Success toast: "You unfollowed [User Name]"
- ✅ Follower count decreases by 1
- ✅ Button shows loading spinner during request

**API Call**:
```
POST /api/follows/unfollow
Body: { "user_id": 2 }
Response: {
  "success": true,
  "message": "You unfollowed John Doe",
  "is_following": false,
  "follower_count": 4,
  "following_count": 2
}
```

---

### Test Case 3: View Followers List ✅

**Steps**:
1. On any user profile page
2. Scroll down to the **"Connections"** card
3. Click on the **"Followers"** tab (should be active by default)

**Expected Results**:
- ✅ Shows list of users following this profile
- ✅ Each user card displays:
  - Avatar with initials
  - Full name and username
  - Bio (if available)
  - Follower count and post count
  - Social media links (Instagram, Twitter, LinkedIn)
  - "Follows you" badge if they follow you back
  - Follow/Following button (if not current user)
- ✅ Shows total count in tab: "Followers (5)"
- ✅ Shows "Load More" button if more than 20 followers
- ✅ Shows empty state if no followers

**API Call**:
```
GET /api/follows/followers/2?page=1&page_size=20
Response: {
  "user_id": 2,
  "username": "johndoe",
  "full_name": "John Doe",
  "followers": [
    {
      "user": {
        "id": 1,
        "full_name": "Alice Smith",
        "username": "alice",
        "follower_count": 10,
        "following_count": 5,
        "post_count": 15,
        "is_following": true,
        "follows_you": false
      },
      "followed_at": "2025-10-28T10:30:00"
    }
  ],
  "total": 5,
  "page": 1,
  "page_size": 20,
  "has_more": false
}
```

---

### Test Case 4: View Following List ✅

**Steps**:
1. On the same **"Connections"** card
2. Click on the **"Following"** tab

**Expected Results**:
- ✅ Shows list of users this profile is following
- ✅ Same user card format as followers list
- ✅ Shows total count in tab: "Following (3)"
- ✅ Shows "Load More" button if more than 20
- ✅ Shows empty state if not following anyone

**API Call**:
```
GET /api/follows/following/2?page=1&page_size=20
```

---

### Test Case 5: Follow from Followers/Following List ✅

**Steps**:
1. In the Followers or Following list
2. Find a user you're not following
3. Click their **"Follow"** button

**Expected Results**:
- ✅ Button changes to **"Following"**
- ✅ Success toast appears
- ✅ User card updates immediately (no page refresh)
- ✅ Follow status persists across tabs

---

### Test Case 6: Pagination (Load More) ✅

**Steps**:
1. On a user profile with more than 20 followers/following
2. Scroll to bottom of the list
3. Click **"Load More"** button

**Expected Results**:
- ✅ Button shows loading spinner
- ✅ Next 20 users are appended to the list
- ✅ No duplicate users
- ✅ Button disappears when all users loaded

---

### Test Case 7: Follow Stats Display ✅

**Steps**:
1. Navigate to any user profile
2. Check the stats section in the profile header

**Expected Results**:
- ✅ Shows 5 stats: Posts, Followers, Following, Likes, Remixes
- ✅ Follower count updates when you follow/unfollow
- ✅ Stats are accurate and match the API response

**API Call**:
```
GET /api/follows/stats/2
Response: {
  "user_id": 2,
  "username": "johndoe",
  "full_name": "John Doe",
  "follower_count": 5,
  "following_count": 3,
  "post_count": 12,
  "mutual_followers_count": 2
}
```

---

### Test Case 8: Cannot Follow Yourself ✅

**Steps**:
1. Login as User A
2. Navigate to your own profile (`/studio/users/{your_user_id}`)

**Expected Results**:
- ✅ No Follow button is displayed
- ✅ Only stats are shown

---

### Test Case 9: Follow Status Persistence ✅

**Steps**:
1. Follow a user
2. Navigate away from their profile
3. Come back to their profile

**Expected Results**:
- ✅ Follow button still shows **"Following"**
- ✅ Follow status is checked on page load
- ✅ Follower count is accurate

---

### Test Case 10: Error Handling ✅

**Test Scenarios**:

**A. Follow Non-Existent User**:
- Try to follow user ID 99999
- Expected: Error toast "User not found"

**B. Network Error**:
- Disconnect internet
- Try to follow a user
- Expected: Error toast "Failed to update follow status"

**C. Unauthorized**:
- Logout
- Try to access `/api/follows/follow` directly
- Expected: Redirect to login page

---

## 🎨 UI/UX Features to Verify

### FollowButton Component
- ✅ Loading spinner during API calls
- ✅ Disabled state while loading
- ✅ Icon changes (UserPlus → UserMinus)
- ✅ Text changes (Follow → Following)
- ✅ Variant changes (default → outline when following)
- ✅ Smooth transitions

### FollowList Component
- ✅ Tabbed interface (Followers / Following)
- ✅ User cards with hover effects
- ✅ Avatar with initials
- ✅ "Follows you" badge
- ✅ Social media icons (clickable links)
- ✅ Empty states with icons
- ✅ Loading states (spinner)
- ✅ Pagination (Load More button)

### User Profile Page
- ✅ Follow button in header (right side)
- ✅ Stats grid with 5 columns
- ✅ Real-time stat updates
- ✅ Smooth animations (framer-motion)
- ✅ Responsive design

---

## 📊 Database Verification

**Check UserFollow Table**:
```sql
SELECT * FROM user_follows;
```

**Expected Columns**:
- `id` - Primary key
- `follower_id` - User who is following
- `following_id` - User being followed
- `created_at` - Timestamp

**Constraints**:
- Unique constraint on (follower_id, following_id)
- Cannot follow yourself
- Cascade delete when user is deleted

---

## 🐛 Known Issues / Edge Cases

1. **Mutual Followers**: Currently calculated but not displayed in UI (future enhancement)
2. **Suggested Users**: API endpoint exists but not integrated in UI yet (future enhancement)
3. **Notifications**: Following a user doesn't send notification yet (future enhancement)

---

## ✅ TESTING CHECKLIST

Before marking this feature as complete, verify:

- [ ] All 10 test cases pass
- [ ] Follow button works correctly
- [ ] Unfollow button works correctly
- [ ] Followers list loads and displays correctly
- [ ] Following list loads and displays correctly
- [ ] Pagination works (Load More)
- [ ] Stats update in real-time
- [ ] Cannot follow yourself
- [ ] Error handling works
- [ ] UI is responsive on mobile
- [ ] No console errors
- [ ] No API errors in backend logs

---

## 🚀 NEXT STEPS

After you confirm this feature works through GUI testing:

1. **Mark as Complete**: I'll update the task status
2. **Move to Feature #2**: Trending Algorithm
3. **Document Any Issues**: Report any bugs found during testing

---

## 📞 TESTING SUPPORT

**Backend API Docs**: http://localhost:8000/docs  
**Frontend**: http://localhost:3000  
**Test User Profile**: http://localhost:3000/studio/users/2

**Quick Test Flow**:
1. Login as user1@test.com
2. Go to http://localhost:3000/studio/users/2
3. Click "Follow" button
4. Check Followers/Following tabs
5. Verify stats update

---

**Status**: ⏳ Awaiting User GUI Testing  
**Next Action**: User to test and confirm feature works as expected

