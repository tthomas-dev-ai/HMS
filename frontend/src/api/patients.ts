import apiClient from './client';
import { Patient, PatientRegisterRequest, PatientStatus, PaginatedResponse } from '../types';

export const patientsApi = {
  // Register a new patient
  register: async (patientData: PatientRegisterRequest): Promise<Patient> => {
    const response = await apiClient.post<Patient>('/api/v1/patients/register', patientData);
    return response.data;
  },

  // Get patient by ID
  getById: async (patientId: number): Promise<Patient> => {
    const response = await apiClient.get<Patient>(`/api/v1/patients/${patientId}`);
    return response.data;
  },

  // List all patients with pagination
  list: async (page: number = 1, pageSize: number = 20, status?: PatientStatus): Promise<PaginatedResponse<Patient>> => {
    const params: any = { page, page_size: pageSize };
    if (status) {
      params.status = status;
    }
    const response = await apiClient.get<PaginatedResponse<Patient>>('/api/v1/patients/', { params });
    return response.data;
  },

  // Get queue view
  getQueue: async (): Promise<Patient[]> => {
    const response = await apiClient.get<Patient[]>('/api/v1/patients/queue');
    return response.data;
  },

  // Update patient status
  updateStatus: async (patientId: number, status: PatientStatus): Promise<Patient> => {
    const response = await apiClient.patch<Patient>(`/api/v1/patients/${patientId}/status`, { status });
    return response.data;
  },

  // Update patient information
  update: async (patientId: number, data: Partial<PatientRegisterRequest>): Promise<Patient> => {
    const response = await apiClient.patch<Patient>(`/api/v1/patients/${patientId}`, data);
    return response.data;
  },

  // Get patient's queue position
  getQueuePosition: async (patientId: number): Promise<{ position: number; estimated_wait_time?: number }> => {
    const response = await apiClient.get(`/api/v1/patients/${patientId}/queue-position`);
    return response.data;
  },

  // Search patients
  search: async (query: string): Promise<Patient[]> => {
    const response = await apiClient.get<Patient[]>('/api/v1/patients/search', {
      params: { q: query },
    });
    return response.data;
  },
};

// Made with Bob
