/**
 * Triage Check API Client
 * Calls the AI Triage service for pre-registration severity assessment
 */

import axios from 'axios';

const TRIAGE_API_URL = import.meta.env.VITE_TRIAGE_API_URL || 'http://localhost:8001';

export interface TriageCheckRequest {
  symptoms?: string;
  spo2?: number;
  heart_rate?: number;
  bp_systolic?: number;
  bp_diastolic?: number;
  temperature?: number;
  respiratory_rate?: number;
}

export interface TriageCheckResponse {
  severity: 'SEVERE' | 'NORMAL';
  patient_text: string;
  raw_response: string;
  timestamp: string;
  model: string;
  recommendation: string;
}

/**
 * Analyze patient vitals and symptoms before registration
 */
export const checkTriage = async (data: TriageCheckRequest): Promise<TriageCheckResponse> => {
  const response = await axios.post<TriageCheckResponse>(
    `${TRIAGE_API_URL}/api/triage/analyze`,
    data,
    {
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 30000, // 30 second timeout for AI analysis
    }
  );
  return response.data;
};

/**
 * Check if triage service is available
 */
export const checkTriageHealth = async (): Promise<boolean> => {
  try {
    const response = await axios.get(`${TRIAGE_API_URL}/health`, {
      timeout: 5000,
    });
    return response.status === 200;
  } catch (error) {
    console.error('Triage service health check failed:', error);
    return false;
  }
};

// Made with Bob