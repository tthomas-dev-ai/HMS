"""
Triage Result Model
Stores AI triage analysis results
"""

from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
from app.core.constants import TriageSeverity


class TriageResult(Base):
    """
    Triage result model for storing AI analysis of patient condition.
    Supports nurse override for manual triage decisions.
    """
    __tablename__ = "triage_results"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    vitals_id = Column(Integer, ForeignKey("vitals.id"), nullable=True)
    override_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # Nurse who overrode
    
    # Triage Results
    severity = Column(Enum(TriageSeverity), nullable=False, index=True)  # SEVERE or NORMAL
    ai_response = Column(Text, nullable=True)  # Raw AI response
    confidence_score = Column(Float, nullable=True)  # AI confidence (0-1)
    
    # Override Information
    override_reason = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    patient = relationship("Patient", back_populates="triage_results")
    overrider = relationship("User", foreign_keys=[override_by], back_populates="triage_overrides")
    
    def __repr__(self):
        return f"<TriageResult(id={self.id}, patient_id={self.patient_id}, severity='{self.severity}')>"
    
    def is_overridden(self) -> bool:
        """Check if this triage result was overridden by a nurse"""
        return self.override_by is not None
    
    def to_dict(self):
        """Convert triage result to dictionary"""
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "vitals_id": self.vitals_id,
            "override_by": self.override_by,
            "severity": self.severity.value if isinstance(self.severity, TriageSeverity) else str(self.severity),
            "ai_response": self.ai_response,
            "confidence_score": self.confidence_score,
            "override_reason": self.override_reason,
            "is_overridden": self.is_overridden(),
            "created_at": self.created_at.isoformat() if self.created_at is not None else None
        }

# Made with Bob
