from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean, Float, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Course(Base):
    """Course model for educational content"""

    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    # Category
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)

    # Package tier requirement
    package_id = Column(Integer, ForeignKey("packages.id"), nullable=False)

    # Individual purchase pricing
    individual_price = Column(Float, nullable=True, default=199.0)  # Price for individual purchase
    available_for_individual_purchase = Column(Boolean, default=True)  # Can be purchased individually

    # Thumbnail
    thumbnail_url = Column(String(500), nullable=True)

    # Course metadata
    difficulty_level = Column(String(50), nullable=True)  # Beginner, Intermediate, Advanced
    duration = Column(String(100), nullable=True)  # e.g., "15 hours", "8 weeks"
    instructor_name = Column(String(200), nullable=True)
    instructor_bio = Column(Text, nullable=True)
    learning_outcomes = Column(JSON, nullable=True)  # Array of learning outcomes
    prerequisites = Column(JSON, nullable=True)  # Array of prerequisite course IDs or descriptions
    tags = Column(JSON, nullable=True)  # Array of tags for search/filtering

    # Display order
    display_order = Column(Integer, default=0)

    # Status
    is_published = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    category = relationship("Category", back_populates="courses")
    package = relationship("Package", back_populates="courses")
    videos = relationship("Video", back_populates="course", cascade="all, delete-orphan")
    modules = relationship("Module", back_populates="course", cascade="all, delete-orphan", order_by="Module.display_order")

    def __repr__(self):
        return f"<Course {self.title}>"

