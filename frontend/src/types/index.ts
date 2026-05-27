// User and Authentication Types
export enum UserRole {
  ADMIN = 'ADMIN',
  DOCTOR = 'DOCTOR',
  NURSE = 'NURSE',
  STAFF = 'STAFF',
  PATIENT = 'PATIENT',
}

export interface User {
  id: number;
  name: string;
  email: string;
  phone: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  user: User;
  session_id: string;
  message: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
  phone: string;
  role: UserRole;
  emergency_contact?: string;
}

// Patient Types
export enum PatientType {
  NEW = 'NEW',
  EXISTING = 'EXISTING',
  GUEST = 'GUEST',
}

export enum PatientStatus {
  REGISTERED = 'REGISTERED',
  BOOKED = 'BOOKED',
  WAITING = 'WAITING',
  IN_CONSULTATION = 'IN_CONSULTATION',
  COMPLETED = 'COMPLETED',
  CANCELLED = 'CANCELLED',
}

export interface Patient {
  id: number;
  user_id?: number;
  patient_type: PatientType;
  name: string;
  email?: string;
  phone?: string;
  emergency_contact?: string;
  symptoms?: string;
  status: PatientStatus;
  token_number?: number;
  queue_position?: number;
  registered_at: string;
  updated_at: string;
}

export interface PatientRegisterRequest {
  patient_type: PatientType;
  
  // For NEW patients (creates user account)
  username?: string;
  email?: string;
  password?: string;
  full_name?: string;
  phone?: string;
  emergency_contact?: string;
  
  // For GUEST patients (no user account)
  guest_name?: string;
  guest_email?: string;
  guest_phone?: string;
  
  // Common fields
  symptoms?: string;
  is_vip?: boolean;
}

// Vitals Types
export enum VitalsSource {
  PATIENT = 'PATIENT',
  NURSE = 'NURSE',
}

export interface Vitals {
  id: number;
  patient_id: number;
  spo2?: number;
  heart_rate?: number;
  bp_systolic?: number;
  bp_diastolic?: number;
  temperature?: number;
  respiratory_rate?: number;
  source: VitalsSource;
  recorded_by?: number;
  recorded_at: string;
  notes?: string;
}

export interface VitalsCreateRequest {
  patient_id: number;
  spo2?: number;
  heart_rate?: number;
  bp_systolic?: number;
  bp_diastolic?: number;
  temperature?: number;
  respiratory_rate?: number;
  notes?: string;
}

// Triage Types
export enum SeverityLevel {
  SEVERE = 'SEVERE',
  NORMAL = 'NORMAL',
  UNKNOWN = 'UNKNOWN',
}

export interface Triage {
  id: number;
  patient_id: number;
  vitals_id?: number;
  severity: SeverityLevel;
  ai_analysis?: string;
  nurse_override: boolean;
  nurse_notes?: string;
  overridden_by?: number;
  created_at: string;
  updated_at: string;
}

export interface TriageAnalysisRequest {
  patient_id: number;
  vitals_id?: number;
}

export interface TriageOverrideRequest {
  triage_id: number;
  severity: SeverityLevel;
  nurse_notes: string;
}

// Appointment Types
export enum AppointmentStatus {
  SCHEDULED = 'SCHEDULED',
  IN_PROGRESS = 'IN_PROGRESS',
  COMPLETED = 'COMPLETED',
  CANCELLED = 'CANCELLED',
  NO_SHOW = 'NO_SHOW',
}

export interface Appointment {
  id: number;
  patient_id: number;
  doctor_id: number;
  status: AppointmentStatus;
  scheduled_time: string;
  started_at?: string;
  completed_at?: string;
  notes?: string;
  created_at: string;
  updated_at: string;
  patient?: Patient;
  doctor?: User;
}

export interface AppointmentCreateRequest {
  patient_id: number;
  doctor_id: number;
  scheduled_time: string;
  notes?: string;
}

// Prescription Types
export interface Medicine {
  name: string;
  dosage: string;
  frequency: string;
  duration: string;
  instructions?: string;
}

export interface Prescription {
  id: number;
  patient_id: number;
  doctor_id: number;
  appointment_id?: number;
  medicines: Medicine[];
  diagnosis?: string;
  notes?: string;
  pdf_path?: string;
  created_at: string;
  updated_at: string;
  patient?: Patient;
  doctor?: User;
}

export interface PrescriptionCreateRequest {
  patient_id: number;
  appointment_id?: number;
  medicines: Medicine[];
  diagnosis?: string;
  notes?: string;
}

// Token Types
export interface Token {
  id: number;
  patient_id: number;
  token_number: number;
  is_priority: boolean;
  assigned_at: string;
  called_at?: string;
  completed_at?: string;
}

// API Response Types
export interface ApiResponse<T> {
  data?: T;
  message?: string;
  error?: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

// Queue Statistics
export interface QueueStats {
  total_waiting: number;
  priority_waiting: number;
  regular_waiting: number;
  average_wait_time?: number;
  next_token?: number;
}

// Dashboard Statistics
export interface DashboardStats {
  total_patients: number;
  waiting_patients: number;
  in_consultation: number;
  completed_today: number;
  severe_cases: number;
}

// Notification Types
export type NotificationType = 'success' | 'error' | 'warning' | 'info';

export interface Notification {
  id: string;
  type: NotificationType;
  message: string;
  duration?: number;
}

// Made with Bob
