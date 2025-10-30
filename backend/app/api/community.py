"""
Community Features API Routes
Endpoints for community posts, likes, reports, remixes, and trending
"""

import logging
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func, and_, or_
from app.core.database import get_db
<<<<<<< HEAD
from app.core.dependencies import get_current_user, get_current_admin_user, get_optional_current_user
from app.models import User, GeneratedImage, CommunityPost, PostLike, PostReport, PromptReuseEvent, ImageCategory, CreditTransaction
from app.models.credit_transaction import TransactionType
=======
from app.core.dependencies import get_current_user, get_current_admin_user
from app.models import User, GeneratedImage, CommunityPost, PostLike, PostReport, PromptReuseEvent, ImageCategory, Profile, Comment
>>>>>>> 1a8e6c7cd7a34495cb9228b01c0f76864655a776
from app.schemas.studio import (
    PublishPostRequest, PublishPostResponse,
    CommunityPostCard, CommunityFeedResponse, CommunityPostDetail,
    LikePostRequest, LikePostResponse,
    ReportPostRequest, ReportPostResponse,
    RemixOpenResponse, RemixRecordRequest, RemixRecordResponse,
)
from app.services.notification_service import notify_post_liked
from app.services.reward_service import (
    check_first_post_reward,
    check_post_milestone_rewards,
    check_likes_milestone_reward,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/community", tags=["community"])


# ============================================================================
# PUBLISH POST
# ============================================================================

@router.post("/publish", response_model=PublishPostResponse)
async def publish_post(
    request: PublishPostRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Publish a generated image to the community feed
    POST /api/studio/community/publish
    """
    try:
        # Verify image exists and belongs to user
        image = db.query(GeneratedImage).filter(
            GeneratedImage.id == request.image_id,
            GeneratedImage.user_id == current_user.id,
            GeneratedImage.status == "succeeded",
        ).first()
        
        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found or not owned by you"
            )
        
        # Check if already published
        existing_post = db.query(CommunityPost).filter(
            CommunityPost.image_id == request.image_id
        ).first()
        
        if existing_post:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image already published to community"
            )
        
        # Verify category exists
        category = db.query(ImageCategory).filter(
            ImageCategory.id == request.category_id,
            ImageCategory.is_active == True
        ).first()
        
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )
        
        # Create community post
        post = CommunityPost(
            image_id=request.image_id,
            user_id=current_user.id,
            title=request.title,
            description=request.description,
            category_id=request.category_id,
            tags=request.tags or [],
            visibility=request.visibility,
        )
        
        db.add(post)
        db.commit()
        db.refresh(post)

        logger.info(f"User {current_user.id} published post {post.id}")

        # Check for rewards
        try:
            check_first_post_reward(db, current_user.id)
            check_post_milestone_rewards(db, current_user.id)
        except Exception as e:
            logger.warning(f"Failed to check post rewards: {e}")

        return PublishPostResponse(
            post_id=post.id,
            image_id=post.image_id,
            title=post.title,
            created_at=post.created_at,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error publishing post: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to publish post"
        )


# ============================================================================
# COMMUNITY FEED
# ============================================================================

@router.get("/feed", response_model=CommunityFeedResponse)
async def get_community_feed(
    cursor: int = 0,
    limit: int = 20,
    category_id: int | None = None,
    search: str | None = None,
    tier: str | None = None,
    provider: str | None = None,
    sort_by: str = "newest",  # newest, popular, trending, most_remixed
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get community feed with pagination, search, and filters
    GET /api/studio/community/feed

    Query Parameters:
    - cursor: Pagination cursor (default: 0)
    - limit: Number of items per page (default: 20, max: 50)
    - category_id: Filter by category ID
    - search: Search in title and description
    - tier: Filter by quality tier (standard, premium, premium4)
    - provider: Filter by provider (mock, huggingface, openai_dalle, gemini_nano_banana)
    - sort_by: Sort order (newest, popular, trending, most_remixed)
    """
    try:
        # Limit max items per page
        limit = min(limit, 50)

        # Build base query with joins
        query = db.query(CommunityPost).join(
            GeneratedImage, CommunityPost.image_id == GeneratedImage.id
        ).filter(
            CommunityPost.visibility == "public",
            CommunityPost.is_hidden == False,
        )

        # Filter by category if provided
        if category_id:
            query = query.filter(CommunityPost.category_id == category_id)

        # Search in title and description
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                (CommunityPost.title.ilike(search_term)) |
                (CommunityPost.description.ilike(search_term))
            )

        # Filter by tier
        if tier:
            query = query.filter(GeneratedImage.tier == tier)

        # Filter by provider
        if provider:
            query = query.filter(GeneratedImage.provider == provider)

        # Apply sorting
        if sort_by == "popular":
            # Sort by likes count
            query = query.order_by(desc(CommunityPost.likes_count))
        elif sort_by == "trending":
            # Sort by likes in last 7 days (simplified: just by likes for now)
            query = query.order_by(desc(CommunityPost.likes_count))
        elif sort_by == "most_remixed":
            # Sort by reuse count
            query = query.order_by(desc(CommunityPost.reuse_count))
        else:  # newest (default)
            query = query.order_by(desc(CommunityPost.created_at))

        # Paginate
        posts = query.offset(cursor).limit(limit + 1).all()
        
        has_next = len(posts) > limit
        items = posts[:limit]
        
        # Build response with enriched data
        result_items = []
        for post in items:
            # Get user info
            user = db.query(User).filter(User.id == post.user_id).first()

            # Get user profile for avatar
            profile = db.query(Profile).filter(Profile.user_id == post.user_id).first()

            # Get category info
            category = db.query(ImageCategory).filter(ImageCategory.id == post.category_id).first()

            # Check if current user liked this post
            user_liked = db.query(PostLike).filter(
                PostLike.post_id == post.id,
                PostLike.user_id == current_user.id
            ).first() is not None

            # Count comments for this post
            comments_count = db.query(Comment).filter(
                Comment.post_id == post.id,
                Comment.is_deleted == False
            ).count()

            result_items.append(CommunityPostCard(
                id=post.id,
                image_url=post.image.image_url if post.image else "",
                title=post.title,
                author_id=post.user_id,
                author_name=user.full_name if user else "Unknown",
                author_avatar_url=profile.avatar_url if profile else None,
                category_name=category.name if category else "Uncategorized",
                likes_count=post.likes_count,
                reuse_count=post.reuse_count,
                comments_count=comments_count,
                user_liked=user_liked,
                created_at=post.created_at,
            ))
        
        return CommunityFeedResponse(
            items=result_items,
            next_cursor=str(cursor + limit) if has_next else None,
        )
        
    except Exception as e:
        logger.error(f"Error getting community feed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get community feed"
        )


# ============================================================================
# TRENDING ALGORITHM (Phase 2A Feature #2)
# ============================================================================
# NOTE: These routes MUST come BEFORE /posts/{post_id} to avoid route conflicts

def calculate_trending_score(post: CommunityPost) -> float:
    """
    Calculate trending score for a post using time-decay algorithm

    Formula:
    trending_score = (
        (likes_count * 2) +
        (comments_count * 3) +
        (reuse_count * 5) +
        (views_count * 0.1)
    ) / (hours_since_creation + 2) ** 1.5

    This gives higher weight to:
    - Recent posts (time decay)
    - Engagement (likes, comments, remixes)
    - Viral potential (reuse_count has highest weight)
    """
    try:
        # Calculate hours since creation
        now = datetime.utcnow()
        hours_since_creation = (now - post.created_at).total_seconds() / 3600

        # Calculate engagement score
        engagement = (
            (post.likes_count * 2) +
            (post.comments_count * 3) +
            (post.reuse_count * 5) +
            (post.views_count * 0.1)
        )

        # Apply time decay (posts lose relevance over time)
        # Adding 2 to prevent division by zero for very new posts
        time_decay = (hours_since_creation + 2) ** 1.5

        trending_score = engagement / time_decay

        return round(trending_score, 4)

    except Exception as e:
        logger.error(f"Error calculating trending score for post {post.id}: {e}")
        return 0.0


def update_post_trending_score(db: Session, post_id: int) -> float:
    """Update trending score for a specific post"""
    try:
        post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
        if not post:
            return 0.0

        # Calculate new trending score
        new_score = calculate_trending_score(post)

        # Update engagement score (raw engagement without time decay)
        engagement_score = (
            (post.likes_count * 2) +
            (post.comments_count * 3) +
            (post.reuse_count * 5) +
            (post.views_count * 0.1)
        )

        post.trending_score = new_score
        post.engagement_score = engagement_score

        db.commit()

        logger.info(f"Updated trending score for post {post_id}: {new_score}")
        return new_score

    except Exception as e:
        logger.error(f"Error updating trending score for post {post_id}: {e}")
        db.rollback()
        return 0.0


@router.get("/posts/trending")
async def get_trending_posts(
    timeframe: str = Query("week", regex="^(day|week|month|all)$"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    category_id: Optional[int] = None,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    """
    Get trending posts based on engagement and time decay

    GET /api/community/posts/trending?timeframe=week&limit=20&offset=0

    Timeframes:
    - day: Posts from last 24 hours
    - week: Posts from last 7 days (default)
    - month: Posts from last 30 days
    - all: All posts

    Returns posts sorted by trending_score (descending)
    """
    try:
        # Determine time cutoff based on timeframe
        now = datetime.utcnow()
        if timeframe == "day":
            cutoff = now - timedelta(days=1)
        elif timeframe == "week":
            cutoff = now - timedelta(days=7)
        elif timeframe == "month":
            cutoff = now - timedelta(days=30)
        else:  # all
            cutoff = datetime(2000, 1, 1)  # Very old date to include all posts

        # Build query
        query = db.query(CommunityPost).filter(
            CommunityPost.visibility == "public",
            CommunityPost.is_hidden == False,
            CommunityPost.created_at >= cutoff
        )

        # Filter by category if specified
        if category_id:
            query = query.filter(CommunityPost.category_id == category_id)

        # Get total count
        total = query.count()

        # Get posts sorted by trending score
        posts = query.order_by(
            desc(CommunityPost.trending_score),
            desc(CommunityPost.created_at)
        ).offset(offset).limit(limit).all()

        # Enrich posts with user and category data
        items = []
        for post in posts:
            user = db.query(User).filter(User.id == post.user_id).first()
            category = db.query(ImageCategory).filter(ImageCategory.id == post.category_id).first()

            # Check if current user liked this post
            user_liked = False
            if current_user:
                like = db.query(PostLike).filter(
                    PostLike.post_id == post.id,
                    PostLike.user_id == current_user.id
                ).first()
                user_liked = like is not None

            items.append({
                'id': post.id,
                'image_url': post.image.image_url if post.image else None,
                'title': post.title,
                'author_id': post.user_id,
                'author_name': user.full_name if user else 'Unknown',
                'category_name': category.name if category else None,
                'likes_count': post.likes_count,
                'reuse_count': post.reuse_count,
                'views_count': post.views_count,
                'comments_count': post.comments_count,
                'trending_score': post.trending_score,
                'user_liked': user_liked,
                'created_at': post.created_at.isoformat()
            })

        logger.info(f"Retrieved {len(items)} trending posts (timeframe: {timeframe}, offset: {offset})")

        return {
            'items': items,
            'total': total,
            'timeframe': timeframe,
            'offset': offset,
            'limit': limit,
            'has_more': offset + limit < total
        }

    except Exception as e:
        logger.error(f"Error getting trending posts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get trending posts"
        )


@router.post("/posts/update-trending-scores")
async def update_all_trending_scores(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    """
    Update trending scores for all posts (admin only)

    POST /api/community/posts/update-trending-scores

    This should be called periodically (e.g., every hour) by a background job
    For now, it's a manual endpoint for testing
    """
    try:
        # Get all public, non-hidden posts from last 30 days
        cutoff = datetime.utcnow() - timedelta(days=30)
        posts = db.query(CommunityPost).filter(
            CommunityPost.visibility == "public",
            CommunityPost.is_hidden == False,
            CommunityPost.created_at >= cutoff
        ).all()

        updated_count = 0
        for post in posts:
            update_post_trending_score(db, post.id)
            updated_count += 1

        logger.info(f"Updated trending scores for {updated_count} posts")

        return {
            'success': True,
            'updated_count': updated_count,
            'message': f'Updated trending scores for {updated_count} posts'
        }

    except Exception as e:
        logger.error(f"Error updating trending scores: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update trending scores"
        )


# ============================================================================
# POST DETAILS & INTERACTIONS
# ============================================================================
# NOTE: /posts/{post_id}/view must come BEFORE /posts/{post_id} to avoid conflicts

@router.post("/posts/{post_id}/view")
async def track_post_view(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """
    Track a post view for analytics and trending algorithm

    POST /api/community/posts/{post_id}/view

    This increments the views_count and updates the trending score
    """
    try:
        # Get post
        post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()

        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        # Increment views count
        post.views_count += 1
        db.commit()

        # Update trending score (async in background would be better for production)
        update_post_trending_score(db, post_id)

        logger.info(f"Tracked view for post {post_id} (total views: {post.views_count})")

        return {
            'success': True,
            'post_id': post_id,
            'views_count': post.views_count
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error tracking post view: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to track post view"
        )

@router.get("/posts/{post_id}", response_model=CommunityPostDetail)
async def get_post_details(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get detailed information about a community post
    GET /api/studio/community/posts/{post_id}
    """
    try:
        post = db.query(CommunityPost).filter(
            CommunityPost.id == post_id,
            CommunityPost.is_hidden == False,
        ).first()
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Check visibility
        if post.visibility == "private" and post.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to view this post"
            )
        
        # Get enriched data
        user = db.query(User).filter(User.id == post.user_id).first()
        category = db.query(ImageCategory).filter(ImageCategory.id == post.category_id).first()
        image = db.query(GeneratedImage).filter(GeneratedImage.id == post.image_id).first()
        
        # Check if current user liked this post
        is_liked = db.query(PostLike).filter(
            PostLike.post_id == post.id,
            PostLike.user_id == current_user.id
        ).first() is not None
        
        return CommunityPostDetail(
            id=post.id,
            image_id=post.image_id,
            user_id=post.user_id,
            title=post.title,
            description=post.description,
            category_id=post.category_id,
            category_name=category.name if category else None,
            tags=post.tags or [],
            likes_count=post.likes_count,
            reuse_count=post.reuse_count,
            visibility=post.visibility,
            is_hidden=post.is_hidden,
            created_at=post.created_at,
            updated_at=post.updated_at,
            image_url=image.image_url if image else None,
            prompt_text=image.prompt_text if image else None,
            enhanced_prompt=image.enhanced_prompt if image else None,
            tier=image.tier if image else None,
            provider=image.provider if image else None,
            user_name=user.full_name if user else None,
            is_liked_by_me=is_liked,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting post details: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get post details"
        )


# ============================================================================
# LIKES
# ============================================================================

@router.post("/posts/{post_id}/like", response_model=LikePostResponse)
async def toggle_like(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Toggle like on a community post
    POST /api/studio/community/posts/{post_id}/like
    """
    try:
        # Verify post exists
        post = db.query(CommunityPost).filter(
            CommunityPost.id == post_id,
            CommunityPost.is_hidden == False,
        ).first()
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Check if already liked
        existing_like = db.query(PostLike).filter(
            PostLike.post_id == post_id,
            PostLike.user_id == current_user.id
        ).first()
        
        if existing_like:
            # Unlike
            db.delete(existing_like)
            post.likes_count = max(0, post.likes_count - 1)
            liked = False
        else:
            # Like
            new_like = PostLike(
                post_id=post_id,
                user_id=current_user.id
            )
            db.add(new_like)
            post.likes_count += 1
            liked = True

            # Send notification to post owner (if not liking own post)
            if post.user_id != current_user.id:
                try:
                    liker_name = current_user.full_name or current_user.email
                    notify_post_liked(
                        db=db,
                        post_owner_id=post.user_id,
                        liker_name=liker_name,
                        post_id=post_id,
                        from_user_id=current_user.id
                    )
                except Exception as e:
                    logger.warning(f"Failed to send like notification: {e}")

        db.commit()
        db.refresh(post)

        # Update trending score after like/unlike
        try:
            update_post_trending_score(db, post_id)
        except Exception as e:
            logger.warning(f"Failed to update trending score: {e}")

        # Check for likes milestone reward (if liked, not unliked)
        if liked:
            try:
                check_likes_milestone_reward(db, post_id)
            except Exception as e:
                logger.warning(f"Failed to check likes milestone reward: {e}")

        return LikePostResponse(
            liked=liked,
            likes_count=post.likes_count
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error toggling like: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to toggle like"
        )


# ============================================================================
# REPORTS
# ============================================================================

@router.post("/posts/{post_id}/report", response_model=ReportPostResponse)
async def report_post(
    post_id: int,
    request: ReportPostRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Report a community post for moderation
    POST /api/studio/community/posts/{post_id}/report
    """
    try:
        # Verify post exists
        post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()

        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        # Check if user already reported this post
        existing_report = db.query(PostReport).filter(
            PostReport.post_id == post_id,
            PostReport.user_id == current_user.id,
            PostReport.status == "open"
        ).first()

        if existing_report:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You have already reported this post"
            )

        # Create report
        report = PostReport(
            post_id=post_id,
            user_id=current_user.id,
            reason=request.reason,
            description=request.description,
            status="open"
        )

        db.add(report)
        db.commit()
        db.refresh(report)

        logger.info(f"User {current_user.id} reported post {post_id}")

        return ReportPostResponse(
            id=report.id,
            post_id=report.post_id,
            reason=report.reason,
            status=report.status,
            created_at=report.created_at
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reporting post: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to report post"
        )


# ============================================================================
# REMIX / REUSE
# ============================================================================

@router.get("/posts/{post_id}/remix", response_model=RemixOpenResponse)
async def get_remix_prompt(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get prompt from a community post for remixing
    GET /api/studio/community/posts/{post_id}/remix
    """
    try:
        post = db.query(CommunityPost).filter(
            CommunityPost.id == post_id,
            CommunityPost.is_hidden == False,
        ).first()

        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        # Get image details
        image = db.query(GeneratedImage).filter(GeneratedImage.id == post.image_id).first()

        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found"
            )

        return RemixOpenResponse(
            template_prompt=image.prompt_text or "",
            enhanced_prompt=image.enhanced_prompt or "",
            source_post_id=post.id
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting remix prompt: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get remix prompt"
        )


@router.post("/posts/{post_id}/remix/record", response_model=RemixRecordResponse)
async def record_remix(
    post_id: int,
    request: RemixRecordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Record that a user remixed a post (after generating new image)
    POST /api/studio/community/posts/{post_id}/remix/record
    """
    try:
        # Verify source post exists
        source_post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()

        if not source_post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Source post not found"
            )

        # Verify new image exists and belongs to current user
        new_image = db.query(GeneratedImage).filter(
            GeneratedImage.id == request.generated_image_id,
            GeneratedImage.user_id == current_user.id
        ).first()

        if not new_image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Generated image not found"
            )

        # Validation: Prevent self-remixing
        if source_post.user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot remix your own post"
            )

        # Check if already recorded
        existing_reuse = db.query(PromptReuseEvent).filter(
            PromptReuseEvent.source_post_id == post_id,
            PromptReuseEvent.remixer_user_id == current_user.id,
            PromptReuseEvent.remixed_image_id == request.generated_image_id
        ).first()

        if existing_reuse:
            return RemixRecordResponse(
                rewarded=existing_reuse.rewarded,
                reward_credits=existing_reuse.reward_credits,
                creator_total_for_asset=source_post.reuse_count
            )

        # Credit reward configuration
        REMIX_REWARD_CREDITS = 1  # 1 credit per remix

        # Get original creator
        original_creator = db.query(User).filter(User.id == source_post.user_id).first()

        if not original_creator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Original creator not found"
            )

        # Create reuse event with reward
        reuse_event = PromptReuseEvent(
            source_post_id=post_id,
            remixer_user_id=current_user.id,
            remixed_image_id=request.generated_image_id,
            rewarded=True,
            reward_credits=float(REMIX_REWARD_CREDITS)
        )

        db.add(reuse_event)

        # Increment reuse count on source post
        source_post.reuse_count += 1

        # Award credits to original creator
        original_creator.credits_balance = (original_creator.credits_balance or 0) + REMIX_REWARD_CREDITS
        original_creator.total_credits_earned = (original_creator.total_credits_earned or 0) + REMIX_REWARD_CREDITS

        # Create credit transaction record
        credit_transaction = CreditTransaction(
            user_id=original_creator.id,
            transaction_type=TransactionType.REMIX_REWARD,
            amount=REMIX_REWARD_CREDITS,
            balance_after=original_creator.credits_balance,
            reference_type="remix",
            reference_id=reuse_event.id,
            description=f"Remix reward: Your post '{source_post.title}' was remixed by {current_user.full_name}"
        )

        db.add(credit_transaction)

        db.commit()
        db.refresh(source_post)
        db.refresh(reuse_event)

        logger.info(f"User {current_user.id} remixed post {post_id}, awarded {REMIX_REWARD_CREDITS} credits to user {original_creator.id}")

        return RemixRecordResponse(
            rewarded=True,
            reward_credits=float(REMIX_REWARD_CREDITS),
            creator_total_for_asset=source_post.reuse_count
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error recording remix: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to record remix"
        )


@router.get("/posts/{post_id}/remix-history")
async def get_remix_history(
    post_id: int,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """
    Get all posts that remixed this post
    GET /api/studio/community/posts/{post_id}/remix-history
    """
    try:
        # Verify source post exists
        source_post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()

        if not source_post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        # Get all remix events for this post
        remix_events = db.query(PromptReuseEvent).filter(
            PromptReuseEvent.source_post_id == post_id
        ).order_by(
            desc(PromptReuseEvent.created_at)
        ).offset(offset).limit(limit).all()

        # Get total count
        total = db.query(PromptReuseEvent).filter(
            PromptReuseEvent.source_post_id == post_id
        ).count()

        # Build response with remixer details
        items = []
        for event in remix_events:
            remixer = db.query(User).filter(User.id == event.remixer_user_id).first()
            remixed_image = db.query(GeneratedImage).filter(GeneratedImage.id == event.remixed_image_id).first()

            # Check if remixed image was published as a post
            remixed_post = db.query(CommunityPost).filter(
                CommunityPost.image_id == event.remixed_image_id
            ).first()

            items.append({
                'remix_event_id': event.id,
                'remixer_user_id': event.remixer_user_id,
                'remixer_name': remixer.full_name if remixer else 'Unknown',
                'remixed_image_id': event.remixed_image_id,
                'remixed_image_url': remixed_image.image_url if remixed_image else None,
                'remixed_post_id': remixed_post.id if remixed_post else None,
                'remixed_post_title': remixed_post.title if remixed_post else None,
                'created_at': event.created_at.isoformat(),
                'rewarded': event.rewarded,
                'reward_credits': event.reward_credits
            })

        logger.info(f"Retrieved {len(items)} remix events for post {post_id}")

        return {
            'items': items,
            'total': total,
            'offset': offset,
            'limit': limit,
            'has_more': offset + limit < total
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting remix history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get remix history"
        )


@router.get("/posts/{post_id}/remix-chain")
async def get_remix_chain(
    post_id: int,
    db: Session = Depends(get_db),
):
    """
    Get the full remix attribution chain for a post
    GET /api/studio/community/posts/{post_id}/remix-chain

    Returns the chain: Original → Remix 1 → Remix 2 → Current Post
    """
    try:
        # Get current post
        current_post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()

        if not current_post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        # Build chain by tracing back through remix events
        chain = []

        # Check if current post is a remix
        current_image = db.query(GeneratedImage).filter(GeneratedImage.id == current_post.image_id).first()

        if current_image:
            remix_event = db.query(PromptReuseEvent).filter(
                PromptReuseEvent.remixed_image_id == current_image.id
            ).first()

            if remix_event:
                # This post is a remix, trace back to original
                source_post_id = remix_event.source_post_id
                depth = 0
                max_depth = 10  # Prevent infinite loops

                while source_post_id and depth < max_depth:
                    source_post = db.query(CommunityPost).filter(CommunityPost.id == source_post_id).first()

                    if not source_post:
                        break

                    source_user = db.query(User).filter(User.id == source_post.user_id).first()

                    chain.insert(0, {
                        'post_id': source_post.id,
                        'title': source_post.title,
                        'image_url': source_post.image.image_url if source_post.image else None,
                        'user_id': source_post.user_id,
                        'user_name': source_user.full_name if source_user else 'Unknown',
                        'created_at': source_post.created_at.isoformat(),
                        'depth': depth
                    })

                    # Check if this post is also a remix
                    source_image = db.query(GeneratedImage).filter(GeneratedImage.id == source_post.image_id).first()

                    if source_image:
                        parent_remix_event = db.query(PromptReuseEvent).filter(
                            PromptReuseEvent.remixed_image_id == source_image.id
                        ).first()

                        if parent_remix_event:
                            source_post_id = parent_remix_event.source_post_id
                            depth += 1
                        else:
                            break
                    else:
                        break

        # Add current post to chain
        current_user = db.query(User).filter(User.id == current_post.user_id).first()

        chain.append({
            'post_id': current_post.id,
            'title': current_post.title,
            'image_url': current_post.image.image_url if current_post.image else None,
            'user_id': current_post.user_id,
            'user_name': current_user.full_name if current_user else 'Unknown',
            'created_at': current_post.created_at.isoformat(),
            'depth': len(chain),
            'is_current': True
        })

        logger.info(f"Retrieved remix chain for post {post_id} (depth: {len(chain)})")

        return {
            'chain': chain,
            'total_depth': len(chain),
            'is_remix': len(chain) > 1
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting remix chain: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get remix chain"
        )


# ============================================================================
# USER PROFILES
# ============================================================================

@router.get("/users/{user_id}/profile")
def get_user_profile(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get user profile with statistics"""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get statistics
        total_posts = db.query(CommunityPost).filter(
            CommunityPost.user_id == user_id,
            CommunityPost.visibility == 'public',
            CommunityPost.is_hidden == False
        ).count()

        total_likes = db.query(func.sum(CommunityPost.likes_count)).filter(
            CommunityPost.user_id == user_id
        ).scalar() or 0

        total_remixes = db.query(func.sum(CommunityPost.reuse_count)).filter(
            CommunityPost.user_id == user_id
        ).scalar() or 0

        # Calculate credits earned from remixes
        credits_from_remixes = db.query(func.sum(CreditTransaction.amount)).filter(
            CreditTransaction.user_id == user_id,
            CreditTransaction.transaction_type == TransactionType.REMIX_REWARD
        ).scalar() or 0

        return {
            'user_id': user.id,
            'user_name': user.full_name,
            'total_posts': total_posts,
            'total_likes_received': total_likes,
            'total_remixes': total_remixes,
            'credits_earned_from_remixes': int(credits_from_remixes),
            'member_since': user.created_at.isoformat() if hasattr(user, 'created_at') else None
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user profile: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user profile"
        )


@router.get("/users/{user_id}/posts")
def get_user_posts(
    user_id: int,
    cursor: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get user's public posts"""
    try:
        # Build query
        query = db.query(CommunityPost).filter(
            CommunityPost.user_id == user_id,
            CommunityPost.visibility == 'public',
            CommunityPost.is_hidden == False
        )

        # Pagination
        total = query.count()
        posts = query.order_by(desc(CommunityPost.created_at)).offset(cursor).limit(limit).all()

        # Enrich posts
        items = []
        for post in posts:
            user = db.query(User).filter(User.id == post.user_id).first()
            category = db.query(ImageCategory).filter(ImageCategory.id == post.category_id).first()

            items.append({
                'id': post.id,
                'image_url': post.image.image_url if post.image else None,
                'title': post.title,
                'author_name': user.full_name if user else 'Unknown',
                'category_name': category.name if category else None,
                'likes_count': post.likes_count,
                'reuse_count': post.reuse_count,
                'user_liked': False,  # Not checking for specific user
                'created_at': post.created_at.isoformat()
            })

        next_cursor = cursor + limit if cursor + limit < total else None

        return {
            'items': items,
            'total': total,
            'cursor': cursor,
            'next_cursor': next_cursor
        }

    except Exception as e:
        logger.error(f"Error getting user posts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user posts"
        )


@router.get("/users/{user_id}/remix-analytics")
async def get_user_remix_analytics(
    user_id: int,
    db: Session = Depends(get_db),
):
    """
    Get detailed remix analytics for a user
    GET /api/studio/community/users/{user_id}/remix-analytics

    Returns:
    - Total remixes of user's content
    - Credits earned from remixes
    - Most remixed posts
    - Recent remix activity
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Total remixes of user's content
        total_remixes = db.query(func.sum(CommunityPost.reuse_count)).filter(
            CommunityPost.user_id == user_id
        ).scalar() or 0

        # Credits earned from remixes
        credits_earned = db.query(func.sum(CreditTransaction.amount)).filter(
            CreditTransaction.user_id == user_id,
            CreditTransaction.transaction_type == TransactionType.REMIX_REWARD
        ).scalar() or 0

        # Most remixed posts (top 5)
        most_remixed_posts = db.query(CommunityPost).filter(
            CommunityPost.user_id == user_id,
            CommunityPost.reuse_count > 0
        ).order_by(
            desc(CommunityPost.reuse_count)
        ).limit(5).all()

        most_remixed = []
        for post in most_remixed_posts:
            most_remixed.append({
                'post_id': post.id,
                'title': post.title,
                'image_url': post.image.image_url if post.image else None,
                'reuse_count': post.reuse_count,
                'created_at': post.created_at.isoformat()
            })

        # Recent remix activity (last 10 remixes)
        recent_remixes = db.query(PromptReuseEvent).join(
            CommunityPost, PromptReuseEvent.source_post_id == CommunityPost.id
        ).filter(
            CommunityPost.user_id == user_id
        ).order_by(
            desc(PromptReuseEvent.created_at)
        ).limit(10).all()

        recent_activity = []
        for event in recent_remixes:
            remixer = db.query(User).filter(User.id == event.remixer_user_id).first()
            source_post = db.query(CommunityPost).filter(CommunityPost.id == event.source_post_id).first()

            recent_activity.append({
                'remix_event_id': event.id,
                'source_post_id': event.source_post_id,
                'source_post_title': source_post.title if source_post else 'Unknown',
                'remixer_user_id': event.remixer_user_id,
                'remixer_name': remixer.full_name if remixer else 'Unknown',
                'created_at': event.created_at.isoformat(),
                'reward_credits': event.reward_credits
            })

        # Remix rate (remixes per post)
        total_posts = db.query(CommunityPost).filter(
            CommunityPost.user_id == user_id,
            CommunityPost.visibility == 'public',
            CommunityPost.is_hidden == False
        ).count()

        remix_rate = round(total_remixes / total_posts, 2) if total_posts > 0 else 0

        logger.info(f"Retrieved remix analytics for user {user_id}")

        return {
            'user_id': user_id,
            'user_name': user.full_name,
            'total_remixes': int(total_remixes),
            'credits_earned': int(credits_earned),
            'remix_rate': remix_rate,
            'most_remixed_posts': most_remixed,
            'recent_activity': recent_activity
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user remix analytics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get remix analytics"
        )
