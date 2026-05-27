import apiClient from './client';
import { Triage, TriageAnalysisRequest, TriageOverrideRequest, SeverityLevel } from '../types';

export const triageApi = {
  // Analyze patient vitals with AI
  analyze: async (data: TriageAnalysisRequest): Promise<Triage> => {
    const response = await apiClient.post<Triage>('/api/v1/triage/analyze', data);
    return response.data;
  },

  // Override AI triage decision (nurse only)
  override: async (data: TriageOverrideRequest): Promise<Triage> => {
    const response = await apiClient.post<Triage>('/api/v1/triage/override', data);
    return response.data;
  },

  // Get triage for a patient
  getByPatient: async (patientId: number): Promise<Triage> => {
    const response = await apiClient.get<Triage>(`/api/v1/triage/patient/${patientId}`);
    return response.data;
  },

  // Get triage by ID
  getById: async (triageId: number): Promise<Triage> => {
    const response = await apiClient.get<Triage>(`/api/v1/triage/${triageId}`);
    return response.data;
  },

  // List severe cases
  listSevere: async (): Promise<Triage[]> => {
    const response = await apiClient.get<Triage[]>('/api/v1/triage/severe');
    return response.data;
  },

  // Get triage statistics
  getStatistics: async (): Promise<{
    total: number;
    severe: number;
    normal: number;
    overridden: number;
  }> => {
    const response = await apiClient.get('/api/v1/triage/statistics');
    return response.data;
  },
};

// Made with Bob
