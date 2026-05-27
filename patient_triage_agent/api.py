"""
FastAPI wrapper for Patient Triage AI Agent
Provides REST API endpoints for triage analysis
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Literal
import uvicorn
import os

from agent import PatientTriageAgent

# Initialize FastAPI app
app = FastAPI(
    title="Patient Triage AI API",
    description="AI-powered patient triage analysis service",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize triage agent
OLLAMA_ENDPOINT = os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434")
triage_agent = PatientTriageAgent(llm_endpoint=OLLAMA_ENDPOINT)


# Request/Response Models
class TriageRequest(BaseModel):
    """Request model for triage analysis"""
    symptoms: Optional[str] = Field(None, description="Patient symptoms description")
    spo2: Optional[float] = Field(None, ge=0, le=100, description="Oxygen saturation (%)")
    heart_rate: Optional[int] = Field(None, ge=0, le=300, description="Heart rate (bpm)")
    bp_systolic: Optional[int] = Field(None, ge=0, le=300, description="Systolic BP (mmHg)")
    bp_diastolic: Optional[int] = Field(None, ge=0, le=200, description="Diastolic BP (mmHg)")
    temperature: Optional[float] = Field(None, ge=90, le=110, description="Temperature (°F)")
    respiratory_rate: Optional[int] = Field(None, ge=0, le=60, description="Respiratory rate (breaths/min)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "symptoms": "Chest pain radiating to left arm, shortness of breath",
                "spo2": 88.0,
                "heart_rate": 135,
                "bp_systolic": 185,
                "bp_diastolic": 95,
                "temperature": 98.6,
                "respiratory_rate": 28
            }
        }


class TriageResponse(BaseModel):
    """Response model for triage analysis"""
    severity: Literal["SEVERE", "NORMAL"]
    patient_text: str
    raw_response: str
    timestamp: str
    model: str
    recommendation: str


# API Endpoints
@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "service": "Patient Triage AI API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "analyze": "/api/triage/analyze"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test connection to Ollama
        import requests
        response = requests.get(f"{OLLAMA_ENDPOINT}/api/tags", timeout=5)
        ollama_status = "healthy" if response.status_code == 200 else "unhealthy"
    except Exception as e:
        ollama_status = f"unhealthy: {str(e)}"
    
    return {
        "status": "healthy",
        "ollama_endpoint": OLLAMA_ENDPOINT,
        "ollama_status": ollama_status
    }


@app.post("/api/triage/analyze", response_model=TriageResponse)
async def analyze_triage(request: TriageRequest):
    """
    Analyze patient vitals and symptoms to determine severity level.
    
    Returns:
        TriageResponse with severity assessment (SEVERE or NORMAL)
    """
    try:
        # Build patient text from request
        patient_text_parts = []
        
        if request.symptoms:
            patient_text_parts.append(f"Symptoms: {request.symptoms}")
        
        vitals = []
        if request.spo2 is not None:
            vitals.append(f"SpO2: {request.spo2}%")
        if request.heart_rate is not None:
            vitals.append(f"Heart Rate: {request.heart_rate} bpm")
        if request.bp_systolic is not None and request.bp_diastolic is not None:
            vitals.append(f"Blood Pressure: {request.bp_systolic}/{request.bp_diastolic} mmHg")
        if request.temperature is not None:
            vitals.append(f"Temperature: {request.temperature}°F")
        if request.respiratory_rate is not None:
            vitals.append(f"Respiratory Rate: {request.respiratory_rate} breaths/min")
        
        if vitals:
            patient_text_parts.append(f"Vitals: {', '.join(vitals)}")
        
        if not patient_text_parts:
            raise HTTPException(
                status_code=400,
                detail="At least symptoms or one vital sign must be provided"
            )
        
        patient_text = ". ".join(patient_text_parts)
        
        # Analyze with AI agent
        result = triage_agent.analyze_patient(patient_text)
        
        # Add recommendation based on severity
        if result["severity"] == "SEVERE":
            recommendation = (
                "⚠️ IMMEDIATE MEDICAL ATTENTION REQUIRED\n\n"
                "This patient shows signs of a potentially life-threatening condition. "
                "Please proceed to the Emergency Department immediately or call emergency services. "
                "If you choose to continue with outpatient booking, you will be assigned a priority token (1-19)."
            )
        else:
            recommendation = (
                "✓ Suitable for Outpatient Consultation\n\n"
                "Based on the provided information, this patient can proceed with regular outpatient registration. "
                "A token will be assigned for consultation in order of arrival."
            )
        
        return TriageResponse(
            severity=result["severity"],
            patient_text=result["patient_text"],
            raw_response=result["raw_response"],
            timestamp=result["timestamp"],
            model=result["model"],
            recommendation=recommendation
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Triage analysis failed: {str(e)}"
        )


if __name__ == "__main__":
    # Run the API server
    port = int(os.getenv("PORT", "8001"))
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )

# Made with Bob