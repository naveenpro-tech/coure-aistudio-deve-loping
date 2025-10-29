# 🎨 PHASE 2: AI STUDIO ENHANCEMENT - IMPLEMENTATION PLAN

**Status**: 📋 Planning Phase  
**Priority**: High  
**Estimated Timeline**: 4-6 weeks  
**Dependencies**: Phase 1 Testing Complete

---

## 📊 OVERVIEW

This document outlines the comprehensive plan to enhance the AI Studio feature from its current MVP state to a production-grade, feature-rich creative platform.

---

## 🎯 ENHANCEMENT CATEGORIES

### 1. Community Feed Enhancements
### 2. Image Enhancement Tools
### 3. Template System
### 4. Advanced Studio Features
### 5. Social & Engagement
### 6. Monetization & Credits

---

## 1️⃣ COMMUNITY FEED ENHANCEMENTS

### 1.1 Trending Algorithm
**Priority**: Must-Have  
**Estimated Time**: 3-4 days

#### Database Changes
```sql
-- Add engagement metrics to community_posts
ALTER TABLE community_posts ADD COLUMN engagement_score FLOAT DEFAULT 0.0;
ALTER TABLE community_posts ADD COLUMN trending_score FLOAT DEFAULT 0.0;
ALTER TABLE community_posts ADD COLUMN views_count INTEGER DEFAULT 0;

-- Create trending_posts materialized view
CREATE MATERIALIZED VIEW trending_posts AS
SELECT 
    id,
    title,
    engagement_score,
    trending_score,
    created_at,
    (likes_count * 2 + comments_count * 3 + remixes_count * 5) / 
    (EXTRACT(EPOCH FROM (NOW() - created_at)) / 3600 + 2) as trend_value
FROM community_posts
WHERE created_at > NOW() - INTERVAL '7 days'
ORDER BY trend_value DESC;
```

#### New API Endpoints
```python
# backend/app/api/community.py

@router.get("/posts/trending")
async def get_trending_posts(
    limit: int = 20,
    offset: int = 0,
    timeframe: str = "week",  # day, week, month, all
    db: Session = Depends(get_db)
):
    """Get trending posts based on engagement"""
    pass

@router.post("/posts/{post_id}/view")
async def track_post_view(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Track post view for analytics"""
    pass
```

#### Frontend Components
- `TrendingFeed.tsx` - Trending posts grid
- `TrendingIndicator.tsx` - Trending badge/icon
- `TimeframeSelector.tsx` - Day/Week/Month filter

---

### 1.2 Following System
**Priority**: Must-Have  
**Estimated Time**: 4-5 days

#### Database Schema
```python
# backend/app/models/follow.py

class UserFollow(Base):
    __tablename__ = "user_follows"
    
    id = Column(Integer, primary_key=True)
    follower_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    following_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    follower = relationship("User", foreign_keys=[follower_id])
    following = relationship("User", foreign_keys=[following_id])
    
    __table_args__ = (
        UniqueConstraint('follower_id', 'following_id', name='unique_follow'),
    )
```

#### API Endpoints
```python
@router.post("/users/{user_id}/follow")
async def follow_user(user_id: int, ...)

@router.delete("/users/{user_id}/unfollow")
async def unfollow_user(user_id: int, ...)

@router.get("/users/{user_id}/followers")
async def get_followers(user_id: int, ...)

@router.get("/users/{user_id}/following")
async def get_following(user_id: int, ...)

@router.get("/feed/following")
async def get_following_feed(...)
```

---

### 1.3 Personalized Feed
**Priority**: Nice-to-Have  
**Estimated Time**: 5-6 days

#### Algorithm Components
1. **User Preferences** - Track liked categories, styles
2. **Engagement History** - Weight based on past interactions
3. **Collaborative Filtering** - "Users like you also liked..."
4. **Content Diversity** - Ensure variety in feed

#### Implementation
```python
# backend/app/services/recommendation.py

class RecommendationEngine:
    def get_personalized_feed(self, user_id: int, limit: int = 20):
        # 1. Get user preferences
        preferences = self.get_user_preferences(user_id)
        
        # 2. Get following feed (40%)
        following_posts = self.get_following_posts(user_id, limit * 0.4)
        
        # 3. Get category-based posts (30%)
        category_posts = self.get_category_posts(preferences, limit * 0.3)
        
        # 4. Get trending posts (20%)
        trending_posts = self.get_trending_posts(limit * 0.2)
        
        # 5. Get discovery posts (10%)
        discovery_posts = self.get_random_quality_posts(limit * 0.1)
        
        # 6. Merge and deduplicate
        return self.merge_and_rank(
            following_posts, category_posts, 
            trending_posts, discovery_posts
        )
```

---

### 1.4 Search & Filter
**Priority**: Must-Have  
**Estimated Time**: 3-4 days

#### Database Indexes
```sql
CREATE INDEX idx_posts_search ON community_posts 
USING GIN(to_tsvector('english', title || ' ' || description));

CREATE INDEX idx_posts_category ON community_posts(category_id);
CREATE INDEX idx_posts_user ON community_posts(user_id);
CREATE INDEX idx_posts_created ON community_posts(created_at DESC);
```

#### API Endpoints
```python
@router.get("/posts/search")
async def search_posts(
    q: str = None,  # Search query
    category: int = None,
    user_id: int = None,
    style: str = None,
    sort_by: str = "recent",  # recent, popular, trending
    limit: int = 20,
    offset: int = 0
):
    """Advanced search with filters"""
    pass
```

#### Frontend Components
- `SearchBar.tsx` - Search input with autocomplete
- `FilterPanel.tsx` - Advanced filters sidebar
- `SearchResults.tsx` - Search results grid

---

## 2️⃣ IMAGE ENHANCEMENT TOOLS

### 2.1 AI Upscaling
**Priority**: Must-Have  
**Estimated Time**: 4-5 days

#### Third-Party Integration
**Recommended Service**: Replicate.ai (Real-ESRGAN model)

```python
# backend/app/services/image_enhancement.py

import replicate

class ImageEnhancer:
    async def upscale_image(self, image_url: str, scale: int = 2):
        """Upscale image using Real-ESRGAN"""
        output = await replicate.run(
            "nightmareai/real-esrgan:42fed1c4974146d4d2414e2be2c5277c7fcf05fcc3a73abf41610695738c1d7b",
            input={
                "image": image_url,
                "scale": scale,  # 2x or 4x
                "face_enhance": True
            }
        )
        return output
```

#### API Endpoints
```python
@router.post("/studio/enhance/upscale")
async def upscale_image(
    image_id: int,
    scale: int = 2,  # 2x or 4x
    current_user: User = Depends(get_current_user)
):
    """Upscale image to higher resolution"""
    # Cost: 2 credits for 2x, 4 credits for 4x
    pass
```

---

### 2.2 Style Transfer
**Priority**: Nice-to-Have  
**Estimated Time**: 5-6 days

#### Integration
**Service**: Replicate.ai (Neural Style Transfer)

```python
async def apply_style_transfer(
    content_image: str,
    style_image: str
):
    """Apply artistic style to image"""
    output = await replicate.run(
        "rossjillian/controlnet:795433b19458d0f4fa172a7ccf93178d2adb1cb8ab2ad6c8faecc48a4e9e5b7",
        input={
            "image": content_image,
            "style": style_image,
            "strength": 0.8
        }
    )
    return output
```

---

### 2.3 Background Removal
**Priority**: Must-Have  
**Estimated Time**: 2-3 days

#### Integration
**Service**: Remove.bg API or Replicate.ai

```python
async def remove_background(image_url: str):
    """Remove background from image"""
    # Option 1: Remove.bg
    response = requests.post(
        'https://api.remove.bg/v1.0/removebg',
        files={'image_url': image_url},
        headers={'X-Api-Key': settings.REMOVEBG_API_KEY}
    )
    
    # Option 2: Replicate (free alternative)
    output = await replicate.run(
        "cjwbw/rembg:fb8af171cfa1616ddcf1242c093f9c46bcada5ad4cf6f2fbe8b81b330ec5c003",
        input={"image": image_url}
    )
    return output
```

#### Pricing
- Remove.bg: $0.20 per image (1 credit)
- Replicate: Free (0.5 credits for processing)

---

### 2.4 Image-to-Image Transformation
**Priority**: Must-Have  
**Estimated Time**: 4-5 days

#### Integration
**Service**: Stable Diffusion img2img

```python
async def image_to_image(
    image_url: str,
    prompt: str,
    strength: float = 0.75
):
    """Transform image based on prompt"""
    output = await replicate.run(
        "stability-ai/stable-diffusion:db21e45d3f7023abc2a46ee38a23973f6dce16bb082a930b0c49861f96d1e5bf",
        input={
            "image": image_url,
            "prompt": prompt,
            "strength": strength,
            "guidance_scale": 7.5
        }
    )
    return output
```

---

## 3️⃣ TEMPLATE SYSTEM

### 3.1 Template Database Schema
**Priority**: Must-Have  
**Estimated Time**: 3-4 days

```python
# backend/app/models/template.py

class TemplateCategory(Base):
    __tablename__ = "template_categories"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    slug = Column(String(100), unique=True)
    icon = Column(String(50))
    display_order = Column(Integer, default=0)

class Template(Base):
    __tablename__ = "templates"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    category_id = Column(Integer, ForeignKey("template_categories.id"))
    
    # Template configuration
    prompt_template = Column(Text, nullable=False)
    negative_prompt = Column(Text)
    style = Column(String(50))
    aspect_ratio = Column(String(20))  # 1:1, 16:9, 9:16, 4:3
    
    # Customizable parameters
    parameters = Column(JSON)  # {color, text, style_intensity, etc.}
    
    # Preview
    preview_image_url = Column(String(500))
    thumbnail_url = Column(String(500))
    
    # Pricing
    is_premium = Column(Boolean, default=False)
    credit_cost = Column(Integer, default=1)
    
    # Stats
    usage_count = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    
    # Creator (for marketplace)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_official = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
```

---

### 3.2 Template Categories
**Priority**: Must-Have  
**Estimated Time**: 2 days

#### Predefined Categories
1. **Social Media** - Instagram posts, Stories, Facebook covers
2. **Marketing** - Ads, banners, promotional graphics
3. **Business** - Logos, business cards, presentations
4. **Education** - Course thumbnails, infographics
5. **Personal** - Avatars, wallpapers, art
6. **E-commerce** - Product mockups, listings

---

### 3.3 Template Marketplace
**Priority**: Nice-to-Have  
**Estimated Time**: 6-7 days

#### Features
- Users can create and sell templates
- Revenue sharing: 70% creator, 30% platform
- Template approval workflow
- Rating and review system
- Featured templates section

---

## 4️⃣ ADVANCED STUDIO FEATURES

### 4.1 Batch Generation
**Priority**: Must-Have  
**Estimated Time**: 4-5 days

```python
@router.post("/studio/generate/batch")
async def batch_generate(
    prompts: List[str],  # Up to 10 prompts
    settings: GenerationSettings,
    current_user: User = Depends(get_current_user)
):
    """Generate multiple images in one request"""
    # Queue all generations
    # Return job_id for tracking
    # Process asynchronously
    pass

@router.get("/studio/batch/{job_id}")
async def get_batch_status(job_id: str):
    """Get batch generation status"""
    pass
```

---

### 4.2 Image History & Versioning
**Priority**: Must-Have  
**Estimated Time**: 3-4 days

```python
class ImageVersion(Base):
    __tablename__ = "image_versions"
    
    id = Column(Integer, primary_key=True)
    original_image_id = Column(Integer, ForeignKey("generated_images.id"))
    version_number = Column(Integer)
    image_url = Column(String(500))
    prompt = Column(Text)
    settings = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
```

---

### 4.3 Collections/Albums
**Priority**: Nice-to-Have  
**Estimated Time**: 4-5 days

```python
class Collection(Base):
    __tablename__ = "collections"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String(200))
    description = Column(Text)
    is_public = Column(Boolean, default=False)
    cover_image_id = Column(Integer, ForeignKey("generated_images.id"))
    
class CollectionImage(Base):
    __tablename__ = "collection_images"
    
    collection_id = Column(Integer, ForeignKey("collections.id"))
    image_id = Column(Integer, ForeignKey("generated_images.id"))
    added_at = Column(DateTime, default=datetime.utcnow)
```

---

## 5️⃣ SOCIAL & ENGAGEMENT

### 5.1 User Profiles & Portfolios
**Priority**: Must-Have  
**Estimated Time**: 5-6 days

#### Enhanced User Profile
- Portfolio showcase
- Bio and social links
- Stats (followers, following, posts, likes)
- Featured collections
- Activity timeline

---

### 5.2 Challenges & Contests
**Priority**: Nice-to-Have  
**Estimated Time**: 7-8 days

```python
class Challenge(Base):
    __tablename__ = "challenges"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    description = Column(Text)
    theme = Column(String(100))
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    prize_credits = Column(Integer)
    
class ChallengeSubmission(Base):
    __tablename__ = "challenge_submissions"
    
    challenge_id = Column(Integer, ForeignKey("challenges.id"))
    image_id = Column(Integer, ForeignKey("generated_images.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    votes_count = Column(Integer, default=0)
```

---

## 6️⃣ MONETIZATION & CREDITS

### 6.1 Credit Packages
**Priority**: Must-Have  
**Estimated Time**: 3-4 days

```python
class CreditPackage(Base):
    __tablename__ = "credit_packages"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    credits = Column(Integer)
    bonus_credits = Column(Integer, default=0)
    price = Column(Float)
    is_popular = Column(Boolean, default=False)
    display_order = Column(Integer)
```

#### Pricing Tiers
| Package | Credits | Bonus | Price | Value |
|---------|---------|-------|-------|-------|
| Starter | 10 | 0 | ₹50 | ₹5/credit |
| Basic | 25 | 5 | ₹100 | ₹4/credit |
| Pro | 60 | 15 | ₹200 | ₹3.33/credit |
| Premium | 150 | 50 | ₹400 | ₹2.67/credit |

---

### 6.2 Subscription Plans
**Priority**: Nice-to-Have  
**Estimated Time**: 5-6 days

| Plan | Monthly Credits | Price | Features |
|------|----------------|-------|----------|
| Free | 5 | ₹0 | Basic features |
| Creator | 50 | ₹299 | Priority queue, HD images |
| Pro | 150 | ₹799 | All features, 4K images |
| Business | 500 | ₹1,999 | API access, white-label |

---

## 📊 IMPLEMENTATION PRIORITY MATRIX

### Must-Have (Phase 2A - Weeks 1-3)
1. Trending Algorithm
2. Following System
3. Search & Filter
4. AI Upscaling
5. Background Removal
6. Template System (Basic)
7. Batch Generation
8. Image History
9. Credit Packages
10. User Profiles

### Nice-to-Have (Phase 2B - Weeks 4-6)
1. Personalized Feed
2. Style Transfer
3. Template Marketplace
4. Collections/Albums
5. Challenges & Contests
6. Subscription Plans

---

## 💰 COST ESTIMATION

### Third-Party Services (Monthly)
- **Replicate.ai**: $50-200 (based on usage)
- **Remove.bg**: $50-100 (500-1000 images)
- **Cloudinary**: $0-50 (free tier sufficient initially)
- **Total**: $100-350/month

### Development Time
- **Phase 2A**: 3 weeks (120 hours)
- **Phase 2B**: 3 weeks (120 hours)
- **Total**: 6 weeks (240 hours)

---

## 🎯 SUCCESS METRICS

### Engagement
- Daily Active Users (DAU)
- Images Generated per User
- Community Posts per Day
- Average Session Duration

### Monetization
- Credit Purchase Conversion Rate
- Average Revenue Per User (ARPU)
- Subscription Retention Rate

### Quality
- User Satisfaction Score
- Feature Adoption Rate
- Bug/Issue Rate

---

## 📝 NEXT STEPS

1. **Review & Approve** this plan
2. **Prioritize** features based on business goals
3. **Set up** third-party service accounts
4. **Begin** Phase 2A development
5. **Test** each feature incrementally
6. **Launch** Phase 2A features
7. **Gather** user feedback
8. **Iterate** and improve
9. **Begin** Phase 2B development

---

**Document Version**: 1.0  
**Last Updated**: October 27, 2025  
**Status**: 📋 Awaiting Approval

