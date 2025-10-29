from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.core.database import Base


class TransactionType(str, enum.Enum):
    """Credit transaction types"""
    PURCHASE = "purchase"  # Bought credits
    USAGE = "usage"  # Used credits for generation
    BONUS = "bonus"  # Bonus credits (referral, promotion)
    REFUND = "refund"  # Refunded credits
    ADMIN_ADJUSTMENT = "admin_adjustment"  # Manual adjustment by admin
    REMIX_REWARD = "remix_reward"  # Reward for content being remixed


class CreditTransaction(Base):
    """
    Credit Transaction Model - Tracks all credit movements
    
    Records every credit purchase, usage, bonus, and refund for audit trail
    """
    __tablename__ = "credit_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Transaction Details
    transaction_type = Column(SQLEnum(TransactionType), nullable=False, index=True)
    amount = Column(Integer, nullable=False)  # Positive for credit, negative for debit
    balance_after = Column(Integer, nullable=False)  # User's balance after this transaction
    
    # Reference
    reference_type = Column(String(50))  # e.g., "image_generation", "credit_package", "referral"
    reference_id = Column(Integer)  # ID of related entity (package_id, generation_id, etc.)
    
    # Description
    description = Column(String(500))  # Human-readable description

    # Additional Data
    extra_data = Column(String(1000))  # JSON string for additional data

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    user = relationship("User", backref="credit_transactions")
    
    def __repr__(self):
        return f"<CreditTransaction(id={self.id}, user_id={self.user_id}, type={self.transaction_type}, amount={self.amount})>"

