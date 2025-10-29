"""
Pydantic schemas for User Following System
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ============================================================================
# FOLLOW REQUESTS
# ============================================================================

class FollowUserRequest(BaseModel):
    """Request to follow a user"""
    user_id: int


class UnfollowUserRequest(BaseModel):
    """Request to unfollow a user"""
    user_id: int


# ============================================================================
# FOLLOW RESPONSES
# ============================================================================

class FollowResponse(BaseModel):
    """Response after following/unfollowing a user"""
    success: bool
    message: str
    is_following: bool
    follower_count: int
    following_count: int


class FollowStatusResponse(BaseModel):
    """Check if current user is following another user"""
    is_following: bool
    followed_at: Optional[datetime] = None


# ============================================================================
# USER PROFILE FOR FOLLOW LISTS
# ============================================================================

class UserProfileMinimal(BaseModel):
    """Minimal user profile for followers/following lists"""
    id: int
    full_name: str
    username: Optional[str] = None
    email: str
    bio: Optional[str] = None
    instagram_url: Optional[str] = None
    twitter_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    created_at: datetime
    
    # Follow stats
    follower_count: int = 0
    following_count: int = 0
    post_count: int = 0
    
    # Current user's relationship to this user
    is_following: Optional[bool] = None  # Is current user following this user?
    follows_you: Optional[bool] = None   # Does this user follow current user?
    
    class Config:
        from_attributes = True


class FollowerItem(BaseModel):
    """Single follower item with follow date"""
    user: UserProfileMinimal
    followed_at: datetime
    
    class Config:
        from_attributes = True


class FollowingItem(BaseModel):
    """Single following item with follow date"""
    user: UserProfileMinimal
    followed_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# FOLLOW LISTS
# ============================================================================

class FollowersListResponse(BaseModel):
    """List of users following a specific user"""
    user_id: int
    username: Optional[str] = None
    full_name: str
    followers: list[FollowerItem]
    total: int
    page: int
    page_size: int
    has_more: bool


class FollowingListResponse(BaseModel):
    """List of users that a specific user is following"""
    user_id: int
    username: Optional[str] = None
    full_name: str
    following: list[FollowingItem]
    total: int
    page: int
    page_size: int
    has_more: bool


# ============================================================================
# FOLLOW STATS
# ============================================================================

class FollowStatsResponse(BaseModel):
    """Follow statistics for a user"""
    user_id: int
    username: Optional[str] = None
    full_name: str
    follower_count: int
    following_count: int
    post_count: int
    mutual_followers_count: int = 0  # Users who follow each other
    
    class Config:
        from_attributes = True


# ============================================================================
# SUGGESTED USERS
# ============================================================================

class SuggestedUser(BaseModel):
    """Suggested user to follow"""
    user: UserProfileMinimal
    reason: str  # "popular", "mutual_followers", "similar_interests"
    mutual_followers: int = 0
    
    class Config:
        from_attributes = True


class SuggestedUsersResponse(BaseModel):
    """List of suggested users to follow"""
    suggestions: list[SuggestedUser]
    total: int

