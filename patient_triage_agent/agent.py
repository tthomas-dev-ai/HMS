"""
Patient Triage AI Agent
Analyzes patient vital information and determines severity level using local Llama model.
"""

import os
import json
import re
from typing import Dict, Any, Literal
from datetime import datetime
import requests


class PatientTriageAgent:
    """AI Agent for analyzing patient vital information and determining severity."""
    
    def __init__(self, llm_endpoint: str = "http://localhost:11434"):
        """
        Initialize the Patient Triage Agent.
        
        Args:
            llm_endpoint: URL of the Ollama API endpoint
        """
        self.llm_endpoint = llm_endpoint
        self.model_name = "llama3.2:3b"  # Using Llama 3.2 3B model
        
    def _build_system_prompt(self) -> str:
        """Build the system prompt with medical context."""
        return """You are a medical triage AI assistant. Your role is to analyze patient vital information and determine if the patient requires immediate medical attention.

CRITICAL INDICATORS (SEVERE):
- Chest pain, especially with radiation to arm/jaw
- Difficulty breathing, shortness of breath, respiratory distress
- Altered mental status, confusion, loss of consciousness
- Severe bleeding or hemorrhage
- Stroke symptoms (facial drooping, arm weakness, speech difficulty)
- Severe allergic reactions (anaphylaxis)
- High fever with altered consciousness
- Severe abdominal pain
- Seizures
- Vital signs outside critical ranges:
  * Heart rate: <40 or >130 bpm
  * Blood pressure: Systolic <90 or >180 mmHg
  * Respiratory rate: <10 or >30 breaths/min
  * Oxygen saturation: <90%
  * Temperature: <95°F (35°C) or >104°F (40°C)

NORMAL INDICATORS:
- Stable vital signs within normal ranges
- Minor injuries or complaints
- Routine check-ups
- Mild symptoms without distress

Analyze the patient information and respond with ONLY one word: either "SEVERE" or "NORMAL".
If ANY critical indicator is present, respond "SEVERE".
Consider medical abbreviations and synonyms (e.g., SOB = shortness of breath, CP = chest pain, LOC = loss of consciousness)."""

    def _call_llm(self, prompt: str) -> str:
        """
        Call the local Llama model via Ollama API.
        
        Args:
            prompt: The prompt to send to the model
            
        Returns:
            The model's response text
        """
        try:
            response = requests.post(
                f"{self.llm_endpoint}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,  # Low temperature for consistent medical decisions
                        "top_p": 0.9,
                        "num_predict": 50  # Short response expected
                    }
                },
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            return result.get("response", "").strip()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Error calling LLM: {str(e)}")
    
    def analyze_patient(self, patient_text: str) -> Dict[str, Any]:
        """
        Analyze patient vital information and determine severity.
        
        Args:
            patient_text: Free-form text describing patient condition and vitals
            
        Returns:
            Dictionary containing:
                - severity: "SEVERE" or "NORMAL"
                - confidence: Confidence level
                - reasoning: Brief explanation
                - timestamp: Analysis timestamp
                - raw_response: Raw LLM response
        """
        # Build the full prompt
        system_prompt = self._build_system_prompt()
        full_prompt = f"{system_prompt}\n\nPatient Information:\n{patient_text}\n\nSeverity Assessment:"
        
        # Get LLM response
        raw_response = self._call_llm(full_prompt)
        
        # Parse response to extract severity
        severity = self._extract_severity(raw_response)
        
        # Build result
        result = {
            "severity": severity,
            "patient_text": patient_text,
            "raw_response": raw_response,
            "timestamp": datetime.utcnow().isoformat(),
            "model": self.model_name
        }
        
        return result
    
    def _extract_severity(self, response: str) -> Literal["SEVERE", "NORMAL"]:
        """
        Extract severity level from LLM response.
        
        Args:
            response: Raw LLM response
            
        Returns:
            "SEVERE" or "NORMAL"
        """
        response_upper = response.upper()
        
        # Look for explicit severity markers
        if "SEVERE" in response_upper:
            return "SEVERE"
        elif "NORMAL" in response_upper:
            return "NORMAL"
        
        # Fallback: check for critical keywords
        critical_keywords = [
            "EMERGENCY", "CRITICAL", "URGENT", "IMMEDIATE",
            "LIFE-THREATENING", "UNSTABLE"
        ]
        
        for keyword in critical_keywords:
            if keyword in response_upper:
                return "SEVERE"
        
        # Default to NORMAL if unclear
        return "NORMAL"
    
    def batch_analyze(self, patient_texts: list[str]) -> list[Dict[str, Any]]:
        """
        Analyze multiple patient records.
        
        Args:
            patient_texts: List of patient information texts
            
        Returns:
            List of analysis results
        """
        results = []
        for text in patient_texts:
            try:
                result = self.analyze_patient(text)
                results.append(result)
            except Exception as e:
                results.append({
                    "severity": "ERROR",
                    "patient_text": text,
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat()
                })
        return results


def main():
    """Example usage of the Patient Triage Agent."""
    agent = PatientTriageAgent()
    
    # Example patient cases
    test_cases = [
        "Patient complaining of severe chest pain radiating to left arm, sweating profusely",
        "Routine checkup, BP 120/80, HR 72, feeling well",
        "SOB, O2 sat 85%, respiratory distress",
        "Minor cut on finger, bleeding controlled",
        "Pt with LOC, unresponsive, BP 180/110"
    ]
    
    print("Patient Triage Analysis\n" + "="*50)
    
    for i, case in enumerate(test_cases, 1):
        print(f"\nCase {i}: {case}")
        try:
            result = agent.analyze_patient(case)
            print(f"Severity: {result['severity']}")
            print(f"Response: {result['raw_response']}")
        except Exception as e:
            print(f"Error: {str(e)}")
        print("-" * 50)


if __name__ == "__main__":
    main()

# Made with Bob
