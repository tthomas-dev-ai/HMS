"""
Session Model
Manages user sessions for authentication
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Session(Base):
    """
    Session model for managing user authentication sessions.
    Uses secure session IDs stored in HTTP-only cookies.
    """
    __tablename__ = "sessions"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Session Data
    session_id = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Expiration
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    
    def __repr__(self):
        return f"<Session(id={self.id}, user_id={self.user_id}, expires_at='{self.expires_at}')>"
    
    def is_expired(self) -> bool:
        """Check if session has expired"""
        from datetime import datetime
        if self.expires_at is None:
            return True
        return datetime.utcnow() > self.expires_at  # type: ignore

# Made with Bob
