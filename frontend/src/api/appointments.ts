import apiClient from './client';
import { Appointment, AppointmentStatus } from '../types';

interface CreateAppointmentRequest {
  patient_id: number;
  doctor_id: number;
  scheduled_time: string;
  notes?: string;
}

interface UpdateAppointmentStatusRequest {
  status: AppointmentStatus;
}

interface RescheduleAppointmentRequest {
  scheduled_time: string;
}

interface AvailableSlotsResponse {
  available_slots: string[];
}

export const appointmentsApi = {
  create: async (data: CreateAppointmentRequest): Promise<Appointment> => {
    const response = await apiClient.post('/api/v1/appointments/', data);
    return response.data;
  },

  getById: async (id: number): Promise<Appointment> => {
    const response = await apiClient.get(`/api/v1/appointments/${id}`);
    return response.data;
  },

  getByPatient: async (patientId: number): Promise<Appointment[]> => {
    const response = await apiClient.get(`/api/v1/appointments/patient/${patientId}`);
    return response.data;
  },

  getByDoctor: async (doctorId: number): Promise<Appointment[]> => {
    const response = await apiClient.get(`/api/v1/appointments/doctor/${doctorId}`);
    return response.data;
  },

  updateStatus: async (id: number, data: UpdateAppointmentStatusRequest): Promise<Appointment> => {
    const response = await apiClient.patch(`/api/v1/appointments/${id}/status`, data);
    return response.data;
  },

  cancel: async (id: number): Promise<Appointment> => {
    const response = await apiClient.post(`/api/v1/appointments/${id}/cancel`);
    return response.data;
  },

  reschedule: async (id: number, data: RescheduleAppointmentRequest): Promise<Appointment> => {
    const response = await apiClient.post(`/api/v1/appointments/${id}/reschedule`, data);
    return response.data;
  },

  getAvailableSlots: async (doctorId: number, date: string): Promise<string[]> => {
    const response = await apiClient.get<AvailableSlotsResponse>(
      `/api/v1/appointments/available-slots/${doctorId}`,
      { params: { date } }
    );
    return response.data.available_slots;
  },
};

// Made with Bob
