"""
Triage Service
Handles AI-powered patient triage and severity assessment
"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
import httpx
from datetime import datetime

from app.models.triage import TriageResult
from app.models.vitals import Vitals
from app.models.patient import Patient
from app.models.user import User
from app.core.constants import SeverityLevel, UserRole
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    AuthorizationError,
    ExternalServiceError
)
from app.config import settings


class TriageService:
    """Service for handling triage operations"""
    
    TRIAGE_API_URL = "http://localhost:11434/api/generate"
    
    @staticmethod
    async def analyze_patient(
        db: Session,
        patient_id: int,
        vitals: Vitals,
        symptoms: Optional[str] = None
    ) -> TriageResult:
        """
        Analyze patient using AI triage agent.
        
        Args:
            db: Database session
            patient_id: Patient ID
            vitals: Patient vitals
            symptoms: Patient symptoms
            
        Returns:
            Triage result object
            
        Raises:
            NotFoundError: If patient not found
            ExternalServiceError: If AI service fails
        """
        # Verify patient exists
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise NotFoundError(f"Patient with ID {patient_id} not found")
        
        # Prepare vitals data for AI
        vitals_data = {
            "spo2": vitals.spo2,  # type: ignore
            "heart_rate": vitals.heart_rate,  # type: ignore
            "bp_systolic": vitals.bp_systolic,  # type: ignore
            "bp_diastolic": vitals.bp_diastolic,  # type: ignore
            "temperature": vitals.temperature,  # type: ignore
            "respiratory_rate": vitals.respiratory_rate  # type: ignore
        }
        
        # Call AI triage agent
        try:
            ai_response = await TriageService._call_triage_ai(
                vitals_data,
                symptoms or patient.symptoms  # type: ignore
            )
            
            severity = ai_response.get("severity", SeverityLevel.NORMAL)
            confidence = ai_response.get("confidence", 0.0)
            reasoning = ai_response.get("reasoning", "")
            recommendations = ai_response.get("recommendations", [])
            
        except Exception as e:
            # If AI fails, fall back to rule-based triage
            severity, reasoning = TriageService._rule_based_triage(vitals)
            confidence = 0.5
            recommendations = []
        
        # Create triage result
        triage_result = TriageResult(
            patient_id=patient_id,
            vitals_id=vitals.id,  # type: ignore
            severity=severity,
            confidence_score=confidence,
            ai_reasoning=reasoning,
            recommendations=recommendations,
            is_overridden=False
        )
        
        db.add(triage_result)
        db.commit()
        db.refresh(triage_result)
        
        return triage_result
    
    @staticmethod
    async def _call_triage_ai(
        vitals: Dict[str, Any],
        symptoms: Optional[str]
    ) -> Dict[str, Any]:
        """
        Call the AI triage agent API.
        
        Args:
            vitals: Vitals data
            symptoms: Patient symptoms
            
        Returns:
            AI response dictionary
            
        Raises:
            ExternalServiceError: If API call fails
        """
        # Prepare prompt for AI
        prompt = f"""You are a medical triage AI assistant. Analyze the following patient data and determine severity level.

Patient Vitals:
- SpO2: {vitals.get('spo2', 'N/A')}%
- Heart Rate: {vitals.get('heart_rate', 'N/A')} bpm
- Blood Pressure: {vitals.get('bp_systolic', 'N/A')}/{vitals.get('bp_diastolic', 'N/A')} mmHg
- Temperature: {vitals.get('temperature', 'N/A')}°F
- Respiratory Rate: {vitals.get('respiratory_rate', 'N/A')} breaths/min

Symptoms: {symptoms or 'None reported'}

Determine:
1. Severity Level: SEVERE (requires emergency care) or NORMAL (outpatient care)
2. Confidence Score: 0.0 to 1.0
3. Reasoning: Brief explanation
4. Recommendations: List of immediate actions

Respond in JSON format:
{{
  "severity": "SEVERE" or "NORMAL",
  "confidence": 0.0-1.0,
  "reasoning": "explanation",
  "recommendations": ["action1", "action2"]
}}"""

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    TriageService.TRIAGE_API_URL,
                    json={
                        "model": "llama3.2",
                        "prompt": prompt,
                        "stream": False,
                        "format": "json"
                    }
                )
                
                if response.status_code != 200:
                    raise ExternalServiceError(
                        f"Triage AI returned status {response.status_code}"
                    )
                
                result = response.json()
                ai_text = result.get("response", "{}")
                
                # Parse AI response
                import json
                ai_data = json.loads(ai_text)
                
                # Validate and normalize severity
                severity_str = ai_data.get("severity", "NORMAL").upper()
                if severity_str not in ["SEVERE", "NORMAL"]:
                    severity_str = "NORMAL"
                
                return {
                    "severity": SeverityLevel.SEVERE if severity_str == "SEVERE" else SeverityLevel.NORMAL,
                    "confidence": float(ai_data.get("confidence", 0.5)),
                    "reasoning": ai_data.get("reasoning", ""),
                    "recommendations": ai_data.get("recommendations", [])
                }
                
        except httpx.TimeoutException:
            raise ExternalServiceError("Triage AI request timed out")
        except httpx.RequestError as e:
            raise ExternalServiceError(f"Triage AI request failed: {str(e)}")
        except Exception as e:
            raise ExternalServiceError(f"Triage AI error: {str(e)}")
    
    @staticmethod
    def _rule_based_triage(vitals: Vitals) -> tuple[SeverityLevel, str]:
        """
        Fallback rule-based triage when AI is unavailable.
        
        Args:
            vitals: Patient vitals
            
        Returns:
            Tuple of (severity, reasoning)
        """
        critical_reasons = []
        
        # Check critical vitals
        if vitals.spo2 and vitals.spo2 < 90:  # type: ignore
            critical_reasons.append(f"Critical SpO2: {vitals.spo2}%")
        
        if vitals.heart_rate:  # type: ignore
            if vitals.heart_rate < 40 or vitals.heart_rate > 120:  # type: ignore
                critical_reasons.append(f"Abnormal heart rate: {vitals.heart_rate} bpm")
        
        if vitals.bp_systolic:  # type: ignore
            if vitals.bp_systolic < 90 or vitals.bp_systolic > 180:  # type: ignore
                critical_reasons.append(f"Critical BP: {vitals.bp_systolic}/{vitals.bp_diastolic or 'N/A'}")
        
        if vitals.temperature:  # type: ignore
            if vitals.temperature < 95.0 or vitals.temperature > 103.0:  # type: ignore
                critical_reasons.append(f"Critical temperature: {vitals.temperature}°F")
        
        if vitals.respiratory_rate:  # type: ignore
            if vitals.respiratory_rate < 12 or vitals.respiratory_rate > 25:  # type: ignore
                critical_reasons.append(f"Abnormal respiratory rate: {vitals.respiratory_rate} breaths/min")
        
        if critical_reasons:
            return (
                SeverityLevel.SEVERE,
                f"Rule-based triage: {'; '.join(critical_reasons)}"
            )
        else:
            return (
                SeverityLevel.NORMAL,
                "Rule-based triage: All vitals within normal ranges"
            )
    
    @staticmethod
    def override_triage(
        db: Session,
        triage_id: int,
        new_severity: SeverityLevel,
        override_reason: str,
        nurse: User
    ) -> TriageResult:
        """
        Allow nurse to override AI triage decision.
        
        Args:
            db: Database session
            triage_id: Triage result ID
            new_severity: New severity level
            override_reason: Reason for override
            nurse: Nurse user performing override
            
        Returns:
            Updated triage result
            
        Raises:
            NotFoundError: If triage result not found
            AuthorizationError: If user is not a nurse
            ValidationError: If override reason is empty
        """
        # Verify nurse role
        if nurse.role != UserRole.NURSE:  # type: ignore
            raise AuthorizationError("Only nurses can override triage results")
        
        # Get triage result
        triage = db.query(TriageResult).filter(TriageResult.id == triage_id).first()
        if not triage:
            raise NotFoundError(f"Triage result with ID {triage_id} not found")
        
        # Validate override reason
        if not override_reason or not override_reason.strip():
            raise ValidationError("Override reason is required")
        
        # Update triage result
        triage.severity = new_severity  # type: ignore
        triage.is_overridden = True  # type: ignore
        triage.override_reason = override_reason  # type: ignore
        triage.overridden_by_id = nurse.id  # type: ignore
        triage.overridden_at = datetime.utcnow()  # type: ignore
        
        db.commit()
        db.refresh(triage)
        
        return triage
    
    @staticmethod
    def get_triage_by_patient(
        db: Session,
        patient_id: int
    ) -> Optional[TriageResult]:
        """
        Get latest triage result for a patient.
        
        Args:
            db: Database session
            patient_id: Patient ID
            
        Returns:
            Latest triage result or None
        """
        triage = db.query(TriageResult).filter(
            TriageResult.patient_id == patient_id
        ).order_by(TriageResult.created_at.desc()).first()
        
        return triage
    
    @staticmethod
    def get_triage_by_id(
        db: Session,
        triage_id: int
    ) -> TriageResult:
        """
        Get triage result by ID.
        
        Args:
            db: Database session
            triage_id: Triage ID
            
        Returns:
            Triage result
            
        Raises:
            NotFoundError: If triage result not found
        """
        triage = db.query(TriageResult).filter(TriageResult.id == triage_id).first()
        
        if not triage:
            raise NotFoundError(f"Triage result with ID {triage_id} not found")
        
        return triage
    
    @staticmethod
    def get_severe_cases(
        db: Session,
        limit: int = 50
    ) -> list[TriageResult]:
        """
        Get all severe triage cases.
        
        Args:
            db: Database session
            limit: Maximum number of results
            
        Returns:
            List of severe triage results
        """
        triages = db.query(TriageResult).filter(
            TriageResult.severity == SeverityLevel.SEVERE
        ).order_by(TriageResult.created_at.desc()).limit(limit).all()
        
        return triages

# Made with Bob
