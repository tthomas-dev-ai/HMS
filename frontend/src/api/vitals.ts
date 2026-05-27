import apiClient from './client';
import { Vitals, VitalsCreateRequest } from '../types';

export const vitalsApi = {
  // Record new vitals
  record: async (vitalsData: VitalsCreateRequest): Promise<Vitals> => {
    const response = await apiClient.post<Vitals>('/api/v1/vitals/', vitalsData);
    return response.data;
  },

  // Get vitals history for a patient
  getHistory: async (patientId: number): Promise<Vitals[]> => {
    const response = await apiClient.get<Vitals[]>(`/api/v1/vitals/patient/${patientId}`);
    return response.data;
  },

  // Get latest vitals for a patient
  getLatest: async (patientId: number): Promise<Vitals> => {
    const response = await apiClient.get<Vitals>(`/api/v1/vitals/patient/${patientId}/latest`);
    return response.data;
  },

  // Get nurse-verified vitals
  getNurseVerified: async (patientId: number): Promise<Vitals[]> => {
    const response = await apiClient.get<Vitals[]>(`/api/v1/vitals/patient/${patientId}/nurse-verified`);
    return response.data;
  },

  // Update vitals
  update: async (vitalsId: number, vitalsData: Partial<VitalsCreateRequest>): Promise<Vitals> => {
    const response = await apiClient.patch<Vitals>(`/api/v1/vitals/${vitalsId}`, vitalsData);
    return response.data;
  },

  // Check for critical vitals
  checkCritical: async (patientId: number): Promise<{ is_critical: boolean; critical_vitals: string[] }> => {
    const response = await apiClient.get(`/api/v1/vitals/patient/${patientId}/critical`);
    return response.data;
  },
};

// Made with Bob
