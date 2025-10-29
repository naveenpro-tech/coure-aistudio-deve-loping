from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Float, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class Template(Base):
    """
    Template Model - Pre-designed templates for AI image generation
    
    Templates provide starting points for users with pre-configured prompts,
    styles, and settings
    """
    __tablename__ = "templates"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text)
    category = Column(String(100), nullable=False, index=True)  # e.g., "Social Media", "Marketing", "Art"
    
    # Template Configuration
    prompt_template = Column(Text, nullable=False)  # Template with placeholders like {subject}, {style}
    negative_prompt = Column(Text)
    style = Column(String(100))  # e.g., "realistic", "anime", "oil-painting"
    aspect_ratio = Column(String(20), default="1:1")  # e.g., "16:9", "1:1", "9:16"
    
    # AI Model Settings
    model_name = Column(String(100), default="stable-diffusion")
    guidance_scale = Column(Float, default=7.5)
    num_inference_steps = Column(Integer, default=50)
    seed = Column(Integer, nullable=True)
    
    # Additional Settings (stored as JSON)
    settings = Column(JSON, default={})  # For extensibility
    
    # Preview & Metadata
    preview_image_url = Column(String(500))
    thumbnail_url = Column(String(500))
    tags = Column(JSON, default=[])  # Array of tags for search
    
    # Creator & Status
    creator_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    is_public = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)
    is_premium = Column(Boolean, default=False)  # Requires premium subscription
    
    # Engagement Metrics
    usage_count = Column(Integer, default=0)
    likes_count = Column(Integer, default=0)
    rating = Column(Float, default=0.0)  # Average rating 0-5
    rating_count = Column(Integer, default=0)
    
    # Pricing (if template is paid)
    price_credits = Column(Integer, default=0)  # Cost in credits to use template
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    creator = relationship("User", backref="created_templates")
    
    def __repr__(self):
        return f"<Template(id={self.id}, title='{self.title}', category='{self.category}')>"

