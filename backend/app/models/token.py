"""
Token Assignment Model
Manages daily token allocation for patients
"""

from sqlalchemy import Column, Integer, Date, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class TokenAssignment(Base):
    """
    Token assignment model for managing daily patient tokens.
    Tokens 1-19 are reserved for SEVERE/VIP patients.
    Tokens 20+ are for regular patients.
    """
    __tablename__ = "token_assignments"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Key
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Token Information
    token_number = Column(Integer, nullable=False, index=True)
    assigned_date = Column(Date, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    patient = relationship("Patient", back_populates="token_assignments")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('token_number', 'assigned_date', name='uq_token_date'),
    )
    
    def __repr__(self):
        return f"<TokenAssignment(id={self.id}, token={self.token_number}, date='{self.assigned_date}')>"
    
    def is_priority_token(self) -> bool:
        """Check if this is a priority token (1-19)"""
        return 1 <= self.token_number <= 19  # type: ignore
    
    def to_dict(self):
        """Convert token assignment to dictionary"""
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "token_number": self.token_number,
            "assigned_date": self.assigned_date.isoformat() if self.assigned_date is not None else None,
            "is_active": self.is_active,
            "is_priority": self.is_priority_token(),
            "created_at": self.created_at.isoformat() if self.created_at is not None else None
        }

# Made with Bob
