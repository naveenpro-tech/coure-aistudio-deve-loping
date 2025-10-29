"""
User Following System API Routes
Endpoints for follow/unfollow, followers list, following list, and follow suggestions
"""

import logging
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func, and_, or_
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import User, UserFollow, CommunityPost
from app.schemas.follow import (
    FollowUserRequest, UnfollowUserRequest,
    FollowResponse, FollowStatusResponse,
    UserProfileMinimal, FollowerItem, FollowingItem,
    FollowersListResponse, FollowingListResponse,
    FollowStatsResponse, SuggestedUser, SuggestedUsersResponse
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/follows", tags=["follows"])


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_user_stats(db: Session, user_id: int) -> dict:
    """Get follower/following/post counts for a user"""
    follower_count = db.query(func.count(UserFollow.id)).filter(
        UserFollow.following_id == user_id
    ).scalar() or 0
    
    following_count = db.query(func.count(UserFollow.id)).filter(
        UserFollow.follower_id == user_id
    ).scalar() or 0
    
    post_count = db.query(func.count(CommunityPost.id)).filter(
        CommunityPost.user_id == user_id
    ).scalar() or 0
    
    return {
        "follower_count": follower_count,
        "following_count": following_count,
        "post_count": post_count
    }


def is_following(db: Session, follower_id: int, following_id: int) -> bool:
    """Check if follower_id is following following_id"""
    return db.query(UserFollow).filter(
        UserFollow.follower_id == follower_id,
        UserFollow.following_id == following_id
    ).first() is not None


def build_user_profile_minimal(user: User, db: Session, current_user_id: Optional[int] = None) -> dict:
    """Build minimal user profile with stats and follow status"""
    stats = get_user_stats(db, user.id)
    
    profile = {
        "id": user.id,
        "full_name": user.full_name,
        "username": user.username,
        "email": user.email,
        "bio": user.bio,
        "instagram_url": user.instagram_url,
        "twitter_url": user.twitter_url,
        "linkedin_url": user.linkedin_url,
        "created_at": user.created_at,
        "follower_count": stats["follower_count"],
        "following_count": stats["following_count"],
        "post_count": stats["post_count"],
    }
    
    if current_user_id:
        profile["is_following"] = is_following(db, current_user_id, user.id)
        profile["follows_you"] = is_following(db, user.id, current_user_id)
    
    return profile


# ============================================================================
# FOLLOW / UNFOLLOW
# ============================================================================

@router.post("/follow", response_model=FollowResponse)
async def follow_user(
    request: FollowUserRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Follow a user
    POST /api/follows/follow
    """
    try:
        # Validate user exists
        target_user = db.query(User).filter(User.id == request.user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Can't follow yourself
        if request.user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot follow yourself"
            )
        
        # Check if already following
        existing_follow = db.query(UserFollow).filter(
            UserFollow.follower_id == current_user.id,
            UserFollow.following_id == request.user_id
        ).first()
        
        if existing_follow:
            # Already following - return current stats
            stats = get_user_stats(db, current_user.id)
            return FollowResponse(
                success=True,
                message=f"You are already following {target_user.full_name}",
                is_following=True,
                follower_count=stats["follower_count"],
                following_count=stats["following_count"]
            )
        
        # Create follow relationship
        follow = UserFollow(
            follower_id=current_user.id,
            following_id=request.user_id
        )
        db.add(follow)
        db.commit()

        logger.info(f"User {current_user.id} followed user {request.user_id}")

        # Get updated stats
        stats = get_user_stats(db, current_user.id)
        
        return FollowResponse(
            success=True,
            message=f"You are now following {target_user.full_name}",
            is_following=True,
            follower_count=stats["follower_count"],
            following_count=stats["following_count"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error following user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to follow user"
        )


@router.post("/unfollow", response_model=FollowResponse)
async def unfollow_user(
    request: UnfollowUserRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Unfollow a user
    POST /api/follows/unfollow
    """
    try:
        # Validate user exists
        target_user = db.query(User).filter(User.id == request.user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Find follow relationship
        follow = db.query(UserFollow).filter(
            UserFollow.follower_id == current_user.id,
            UserFollow.following_id == request.user_id
        ).first()
        
        if not follow:
            # Not following - return current stats
            stats = get_user_stats(db, current_user.id)
            return FollowResponse(
                success=True,
                message=f"You are not following {target_user.full_name}",
                is_following=False,
                follower_count=stats["follower_count"],
                following_count=stats["following_count"]
            )
        
        # Delete follow relationship
        db.delete(follow)
        db.commit()
        
        logger.info(f"User {current_user.id} unfollowed user {request.user_id}")
        
        # Get updated stats
        stats = get_user_stats(db, current_user.id)
        
        return FollowResponse(
            success=True,
            message=f"You unfollowed {target_user.full_name}",
            is_following=False,
            follower_count=stats["follower_count"],
            following_count=stats["following_count"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error unfollowing user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to unfollow user"
        )


# ============================================================================
# FOLLOW STATUS
# ============================================================================

@router.get("/status/{user_id}", response_model=FollowStatusResponse)
async def get_follow_status(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Check if current user is following another user
    GET /api/follows/status/{user_id}
    """
    try:
        follow = db.query(UserFollow).filter(
            UserFollow.follower_id == current_user.id,
            UserFollow.following_id == user_id
        ).first()
        
        return FollowStatusResponse(
            is_following=follow is not None,
            followed_at=follow.created_at if follow else None
        )
        
    except Exception as e:
        logger.error(f"Error checking follow status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to check follow status"
        )


# ============================================================================
# FOLLOWERS LIST
# ============================================================================

@router.get("/followers/{user_id}", response_model=FollowersListResponse)
async def get_followers(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get list of users following a specific user
    GET /api/follows/followers/{user_id}?page=1&page_size=20
    """
    try:
        # Validate user exists
        target_user = db.query(User).filter(User.id == user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Get total count
        total = db.query(func.count(UserFollow.id)).filter(
            UserFollow.following_id == user_id
        ).scalar() or 0

        # Get followers with pagination
        offset = (page - 1) * page_size
        follows = db.query(UserFollow).filter(
            UserFollow.following_id == user_id
        ).order_by(desc(UserFollow.created_at)).offset(offset).limit(page_size).all()

        # Build follower items
        followers = []
        for follow in follows:
            follower_user = db.query(User).filter(User.id == follow.follower_id).first()
            if follower_user:
                user_profile = build_user_profile_minimal(follower_user, db, current_user.id)
                followers.append(FollowerItem(
                    user=UserProfileMinimal(**user_profile),
                    followed_at=follow.created_at
                ))

        has_more = (offset + page_size) < total

        return FollowersListResponse(
            user_id=user_id,
            username=target_user.username,
            full_name=target_user.full_name,
            followers=followers,
            total=total,
            page=page,
            page_size=page_size,
            has_more=has_more
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting followers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get followers"
        )


# ============================================================================
# FOLLOWING LIST
# ============================================================================

@router.get("/following/{user_id}", response_model=FollowingListResponse)
async def get_following(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get list of users that a specific user is following
    GET /api/follows/following/{user_id}?page=1&page_size=20
    """
    try:
        # Validate user exists
        target_user = db.query(User).filter(User.id == user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Get total count
        total = db.query(func.count(UserFollow.id)).filter(
            UserFollow.follower_id == user_id
        ).scalar() or 0

        # Get following with pagination
        offset = (page - 1) * page_size
        follows = db.query(UserFollow).filter(
            UserFollow.follower_id == user_id
        ).order_by(desc(UserFollow.created_at)).offset(offset).limit(page_size).all()

        # Build following items
        following = []
        for follow in follows:
            following_user = db.query(User).filter(User.id == follow.following_id).first()
            if following_user:
                user_profile = build_user_profile_minimal(following_user, db, current_user.id)
                following.append(FollowingItem(
                    user=UserProfileMinimal(**user_profile),
                    followed_at=follow.created_at
                ))

        has_more = (offset + page_size) < total

        return FollowingListResponse(
            user_id=user_id,
            username=target_user.username,
            full_name=target_user.full_name,
            following=following,
            total=total,
            page=page,
            page_size=page_size,
            has_more=has_more
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting following: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get following"
        )


# ============================================================================
# FOLLOW STATS
# ============================================================================

@router.get("/stats/{user_id}", response_model=FollowStatsResponse)
async def get_follow_stats(
    user_id: int,
    db: Session = Depends(get_db),
):
    """
    Get follow statistics for a user
    GET /api/follows/stats/{user_id}
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        stats = get_user_stats(db, user_id)

        # Calculate mutual followers (users who follow each other)
        mutual_count = db.query(func.count(UserFollow.id)).filter(
            UserFollow.follower_id == user_id,
            UserFollow.following_id.in_(
                db.query(UserFollow.following_id).filter(
                    UserFollow.follower_id == user_id
                )
            )
        ).scalar() or 0

        return FollowStatsResponse(
            user_id=user_id,
            username=user.username,
            full_name=user.full_name,
            follower_count=stats["follower_count"],
            following_count=stats["following_count"],
            post_count=stats["post_count"],
            mutual_followers_count=mutual_count
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting follow stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get follow stats"
        )


# ============================================================================
# SUGGESTED USERS
# ============================================================================

@router.get("/suggestions", response_model=SuggestedUsersResponse)
async def get_suggested_users(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get suggested users to follow
    GET /api/follows/suggestions?limit=10

    Suggestions based on:
    1. Users with most followers (popular creators)
    2. Users with mutual followers
    3. Users not already following
    """
    try:
        # Get users current user is already following
        following_ids = [
            f.following_id for f in db.query(UserFollow.following_id).filter(
                UserFollow.follower_id == current_user.id
            ).all()
        ]
        following_ids.append(current_user.id)  # Exclude self

        # Get popular users (most followers) that current user is not following
        popular_users = db.query(
            User.id,
            func.count(UserFollow.id).label('follower_count')
        ).join(
            UserFollow, UserFollow.following_id == User.id, isouter=True
        ).filter(
            User.id.notin_(following_ids),
            User.is_active == True
        ).group_by(User.id).order_by(
            desc('follower_count')
        ).limit(limit).all()

        suggestions = []
        for user_id, follower_count in popular_users:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user_profile = build_user_profile_minimal(user, db, current_user.id)
                suggestions.append(SuggestedUser(
                    user=UserProfileMinimal(**user_profile),
                    reason="popular" if follower_count > 10 else "new_creator",
                    mutual_followers=0
                ))

        return SuggestedUsersResponse(
            suggestions=suggestions,
            total=len(suggestions)
        )

    except Exception as e:
        logger.error(f"Error getting suggested users: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get suggested users"
        )

