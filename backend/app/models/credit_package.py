from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, JSON
from datetime import datetime

from app.core.database import Base


class CreditPackage(Base):
    """
    Credit Package Model - Purchasable credit packages for AI Studio
    
    Users can buy credits to generate AI images, use premium features, etc.
    """
    __tablename__ = "credit_packages"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # e.g., "Starter Pack", "Pro Pack"
    description = Column(String(500))
    
    # Credits & Pricing
    credits = Column(Integer, nullable=False)  # Number of credits in package
    bonus_credits = Column(Integer, default=0)  # Bonus credits (e.g., buy 100 get 20 free)
    price = Column(Float, nullable=False)  # Price in INR
    
    # Display
    display_order = Column(Integer, default=0)
    badge = Column(String(50))  # e.g., "BEST VALUE", "POPULAR"
    color = Column(String(20))  # Hex color for UI
    
    # Features (stored as JSON array)
    features = Column(JSON, default=[])  # e.g., ["AI Upscaling", "Background Removal"]
    
    # Status
    is_active = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<CreditPackage(id={self.id}, name='{self.name}', credits={self.credits}, price={self.price})>"
    
    @property
    def total_credits(self):
        """Total credits including bonus"""
        return self.credits + self.bonus_credits
    
    @property
    def price_per_credit(self):
        """Price per credit (excluding bonus)"""
        if self.credits > 0:
            return round(self.price / self.credits, 2)
        return 0.0

