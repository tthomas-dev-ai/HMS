import apiClient from './client';
import { Prescription } from '../types';

interface CreatePrescriptionRequest {
  patient_id: number;
  appointment_id?: number;
  medicines: string[];
  diagnosis?: string;
  notes?: string;
}

interface UpdatePrescriptionRequest {
  medicines?: string[];
  diagnosis?: string;
  notes?: string;
}

interface SearchPrescriptionsParams {
  patient_id?: number;
  doctor_id?: number;
  start_date?: string;
  end_date?: string;
}

export const prescriptionsApi = {
  create: async (data: CreatePrescriptionRequest): Promise<Prescription> => {
    const response = await apiClient.post('/api/v1/prescriptions/', data);
    return response.data;
  },

  getById: async (id: number): Promise<Prescription> => {
    const response = await apiClient.get(`/api/v1/prescriptions/${id}`);
    return response.data;
  },

  getByPatient: async (patientId: number): Promise<Prescription[]> => {
    const response = await apiClient.get(`/api/v1/prescriptions/patient/${patientId}`);
    return response.data;
  },

  getByDoctor: async (doctorId: number): Promise<Prescription[]> => {
    const response = await apiClient.get(`/api/v1/prescriptions/doctor/${doctorId}`);
    return response.data;
  },

  update: async (id: number, data: UpdatePrescriptionRequest): Promise<Prescription> => {
    const response = await apiClient.patch(`/api/v1/prescriptions/${id}`, data);
    return response.data;
  },

  generatePdf: async (id: number): Promise<Prescription> => {
    const response = await apiClient.post(`/api/v1/prescriptions/${id}/generate-pdf`);
    return response.data;
  },

  downloadPdf: async (id: number): Promise<Blob> => {
    const response = await apiClient.get(`/api/v1/prescriptions/${id}/download-pdf`, {
      responseType: 'blob',
    });
    return response.data;
  },

  search: async (params: SearchPrescriptionsParams): Promise<Prescription[]> => {
    const response = await apiClient.get('/api/v1/prescriptions/search', { params });
    return response.data;
  },
};

// Made with Bob
