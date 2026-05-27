import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Paper,
  Typography,
  Stepper,
  Step,
  StepLabel,
  Button,
  TextField,
  FormControl,
  FormLabel,
  RadioGroup,
  FormControlLabel,
  Radio,
  Grid,
  Alert,
  CircularProgress,
  Divider,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
} from '@mui/material';
import { PersonAdd, LocalHospital, ArrowBack, Warning, CheckCircle } from '@mui/icons-material';
import { patientsApi } from '../api/patients';
import { PatientType, PatientRegisterRequest } from '../types';
import { showSuccess, showError } from '../store/notificationStore';
import { checkTriage, TriageCheckResponse } from '../api/triage-check';

const steps = ['Patient Type', 'Basic Information', 'Symptoms & Vitals'];

const PatientRegistrationPage = () => {
  const navigate = useNavigate();
  const [activeStep, setActiveStep] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Triage dialog state
  const [triageDialogOpen, setTriageDialogOpen] = useState(false);
  const [triageResult, setTriageResult] = useState<TriageCheckResponse | null>(null);
  const [isCheckingTriage, setIsCheckingTriage] = useState(false);

  // Form state
  const [patientType, setPatientType] = useState<PatientType>(PatientType.NEW);
  const [formData, setFormData] = useState({
    // For NEW patients
    username: '',
    password: '',
    full_name: '',
    email: '',
    phone: '',
    emergency_contact: '',
    // For GUEST patients
    guest_name: '',
    guest_email: '',
    guest_phone: '',
    // Common
    symptoms: '',
    // Vitals (optional)
    spo2: '',
    heart_rate: '',
    bp_systolic: '',
    bp_diastolic: '',
    temperature: '',
    respiratory_rate: '',
  });

  const handleNext = async () => {
    setError(null);
    
    // Validation for each step
    if (activeStep === 0) {
      // Patient type selected, move to next
      setActiveStep((prev) => prev + 1);
    } else if (activeStep === 1) {
      // Validate basic information
      if (patientType === PatientType.NEW) {
        if (!formData.username.trim()) {
          setError('Username is required');
          return;
        }
        if (!formData.password || formData.password.length < 8) {
          setError('Password must be at least 8 characters');
          return;
        }
        if (!formData.full_name.trim()) {
          setError('Full name is required');
          return;
        }
        if (!formData.email || !formData.phone) {
          setError('Email and phone are required for new patient registration');
          return;
        }
      } else if (patientType === PatientType.GUEST) {
        if (!formData.guest_name.trim()) {
          setError('Name is required');
          return;
        }
        if (!formData.guest_email && !formData.guest_phone) {
          setError('Either email or phone is required for guest registration');
          return;
        }
      }
      
      setActiveStep((prev) => prev + 1);
    } else if (activeStep === 2) {
      // Final step - check triage before submitting
      await handleTriageCheck();
    }
  };

  const handleTriageCheck = async () => {
    // Check if any symptoms or vitals are provided
    const hasData = formData.symptoms.trim() ||
                    formData.spo2 ||
                    formData.heart_rate ||
                    formData.bp_systolic ||
                    formData.temperature;

    if (!hasData) {
      // No data to analyze, proceed directly to registration
      handleSubmit();
      return;
    }

    setIsCheckingTriage(true);
    try {
      const triageData = {
        symptoms: formData.symptoms.trim() || undefined,
        spo2: formData.spo2 ? parseFloat(formData.spo2) : undefined,
        heart_rate: formData.heart_rate ? parseInt(formData.heart_rate) : undefined,
        bp_systolic: formData.bp_systolic ? parseInt(formData.bp_systolic) : undefined,
        bp_diastolic: formData.bp_diastolic ? parseInt(formData.bp_diastolic) : undefined,
        temperature: formData.temperature ? parseFloat(formData.temperature) : undefined,
        respiratory_rate: formData.respiratory_rate ? parseInt(formData.respiratory_rate) : undefined,
      };

      const result = await checkTriage(triageData);
      setTriageResult(result);

      if (result.severity === 'SEVERE') {
        // Show warning dialog
        setTriageDialogOpen(true);
      } else {
        // Normal case - proceed with registration
        handleSubmit();
      }
    } catch (err: any) {
      console.error('Triage check failed:', err);
      // If triage service is unavailable, proceed with registration anyway
      showError('Triage service unavailable. Proceeding with registration.');
      handleSubmit();
    } finally {
      setIsCheckingTriage(false);
    }
  };

  const handleTriageDialogClose = (proceedWithBooking: boolean) => {
    setTriageDialogOpen(false);
    if (proceedWithBooking) {
      // User chose to continue with booking despite SEVERE condition
      handleSubmit();
    }
    // If user doesn't proceed, they stay on the form
  };

  const handleBack = () => {
    setError(null);
    setActiveStep((prev) => prev - 1);
  };

  const handleSubmit = async () => {
    setIsLoading(true);
    setError(null);

    try {
      let registrationData: PatientRegisterRequest;

      if (patientType === PatientType.NEW) {
        // NEW patient - create user account
        registrationData = {
          patient_type: PatientType.NEW,
          username: formData.username.trim(),
          password: formData.password,
          full_name: formData.full_name.trim(),
          email: formData.email.trim(),
          phone: formData.phone.trim(),
          emergency_contact: formData.emergency_contact.trim() || undefined,
          symptoms: formData.symptoms.trim() || undefined,
          is_vip: false,
        };
      } else if (patientType === PatientType.GUEST) {
        // GUEST patient - no user account
        registrationData = {
          patient_type: PatientType.GUEST,
          guest_name: formData.guest_name.trim(),
          guest_email: formData.guest_email.trim() || undefined,
          guest_phone: formData.guest_phone.trim() || undefined,
          emergency_contact: formData.emergency_contact.trim() || undefined,
          symptoms: formData.symptoms.trim() || undefined,
          is_vip: false,
        };
      } else {
        // EXISTING patient - requires authentication (not implemented in this form)
        setError('EXISTING patient registration requires login first');
        return;
      }

      const patient = await patientsApi.register(registrationData);
      
      showSuccess(`Registration successful! Your token number is ${patient.token_number || 'pending'}`);
      
      // Redirect to patient dashboard or status page
      navigate(`/patient/status/${patient.id}`);
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Registration failed. Please try again.';
      setError(errorMessage);
      showError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleInputChange = (field: string, value: string) => {
    setFormData((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  const renderStepContent = () => {
    switch (activeStep) {
      case 0:
        return (
          <Box>
            <Typography variant="h6" gutterBottom>
              Select Patient Type
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              Choose the appropriate registration type based on your situation.
            </Typography>

            <FormControl component="fieldset" fullWidth>
              <RadioGroup
                value={patientType}
                onChange={(e) => setPatientType(e.target.value as PatientType)}
              >
                <Paper
                  elevation={patientType === PatientType.NEW ? 3 : 1}
                  sx={{
                    p: 2,
                    mb: 2,
                    cursor: 'pointer',
                    border: patientType === PatientType.NEW ? 2 : 1,
                    borderColor: patientType === PatientType.NEW ? 'primary.main' : 'divider',
                  }}
                  onClick={() => setPatientType(PatientType.NEW)}
                >
                  <FormControlLabel
                    value={PatientType.NEW}
                    control={<Radio />}
                    label={
                      <Box>
                        <Typography variant="subtitle1" fontWeight={600}>
                          New Patient
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          First time visiting our hospital. Complete registration with full details.
                        </Typography>
                      </Box>
                    }
                  />
                </Paper>

                <Paper
                  elevation={patientType === PatientType.EXISTING ? 3 : 1}
                  sx={{
                    p: 2,
                    mb: 2,
                    cursor: 'pointer',
                    border: patientType === PatientType.EXISTING ? 2 : 1,
                    borderColor: patientType === PatientType.EXISTING ? 'primary.main' : 'divider',
                  }}
                  onClick={() => setPatientType(PatientType.EXISTING)}
                >
                  <FormControlLabel
                    value={PatientType.EXISTING}
                    control={<Radio />}
                    label={
                      <Box>
                        <Typography variant="subtitle1" fontWeight={600}>
                          Existing Patient
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Already registered with us. Quick registration using your patient ID.
                        </Typography>
                      </Box>
                    }
                  />
                </Paper>

                <Paper
                  elevation={patientType === PatientType.GUEST ? 3 : 1}
                  sx={{
                    p: 2,
                    cursor: 'pointer',
                    border: patientType === PatientType.GUEST ? 2 : 1,
                    borderColor: patientType === PatientType.GUEST ? 'primary.main' : 'divider',
                  }}
                  onClick={() => setPatientType(PatientType.GUEST)}
                >
                  <FormControlLabel
                    value={PatientType.GUEST}
                    control={<Radio />}
                    label={
                      <Box>
                        <Typography variant="subtitle1" fontWeight={600}>
                          Guest Registration
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Quick registration with minimal information. For emergency or walk-in consultations.
                        </Typography>
                      </Box>
                    }
                  />
                </Paper>
              </RadioGroup>
            </FormControl>
          </Box>
        );

      case 1:
        return (
          <Box>
            <Typography variant="h6" gutterBottom>
              Basic Information
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              {patientType === PatientType.GUEST
                ? 'Provide your name and at least one contact method.'
                : patientType === PatientType.NEW
                ? 'Create your account and provide personal details.'
                : 'Please fill in your personal details accurately.'}
            </Typography>

            <Grid container spacing={2}>
              {patientType === PatientType.NEW && (
                <>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      required
                      label="Username"
                      value={formData.username}
                      onChange={(e) => handleInputChange('username', e.target.value)}
                      placeholder="Choose a username"
                      helperText="For logging into your account"
                    />
                  </Grid>

                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      required
                      label="Password"
                      type="password"
                      value={formData.password}
                      onChange={(e) => handleInputChange('password', e.target.value)}
                      placeholder="At least 8 characters"
                      helperText="Minimum 8 characters"
                    />
                  </Grid>

                  <Grid item xs={12}>
                    <TextField
                      fullWidth
                      required
                      label="Full Name"
                      value={formData.full_name}
                      onChange={(e) => handleInputChange('full_name', e.target.value)}
                      placeholder="Enter your full name"
                    />
                  </Grid>

                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      required
                      label="Email Address"
                      type="email"
                      value={formData.email}
                      onChange={(e) => handleInputChange('email', e.target.value)}
                      placeholder="your.email@example.com"
                    />
                  </Grid>

                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      required
                      label="Phone Number"
                      value={formData.phone}
                      onChange={(e) => handleInputChange('phone', e.target.value)}
                      placeholder="+91-XXXXXXXXXX"
                    />
                  </Grid>

                  <Grid item xs={12}>
                    <TextField
                      fullWidth
                      label="Emergency Contact"
                      value={formData.emergency_contact}
                      onChange={(e) => handleInputChange('emergency_contact', e.target.value)}
                      placeholder="Emergency contact number"
                      helperText="Optional: Contact number of a family member or friend"
                    />
                  </Grid>
                </>
              )}

              {patientType === PatientType.GUEST && (
                <>
                  <Grid item xs={12}>
                    <TextField
                      fullWidth
                      required
                      label="Full Name"
                      value={formData.guest_name}
                      onChange={(e) => handleInputChange('guest_name', e.target.value)}
                      placeholder="Enter your full name"
                    />
                  </Grid>

                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Email Address"
                      type="email"
                      value={formData.guest_email}
                      onChange={(e) => handleInputChange('guest_email', e.target.value)}
                      placeholder="your.email@example.com"
                      helperText="Optional but recommended"
                    />
                  </Grid>

                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Phone Number"
                      value={formData.guest_phone}
                      onChange={(e) => handleInputChange('guest_phone', e.target.value)}
                      placeholder="+91-XXXXXXXXXX"
                      helperText="Optional but recommended"
                    />
                  </Grid>
                </>
              )}
            </Grid>
          </Box>
        );

      case 2:
        return (
          <Box>
            <Typography variant="h6" gutterBottom>
              Symptoms & Vitals (Optional)
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              Providing this information helps our AI system prioritize your consultation.
            </Typography>

            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  multiline
                  rows={3}
                  label="Symptoms"
                  value={formData.symptoms}
                  onChange={(e) => handleInputChange('symptoms', e.target.value)}
                  placeholder="Describe your symptoms (e.g., fever, cough, chest pain)"
                  helperText="Optional: Describe what brings you to the hospital today"
                />
              </Grid>

              <Grid item xs={12}>
                <Divider sx={{ my: 2 }}>
                  <Typography variant="caption" color="text.secondary">
                    Vital Signs (Optional)
                  </Typography>
                </Divider>
              </Grid>

              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="SpO2 (%)"
                  type="number"
                  value={formData.spo2}
                  onChange={(e) => handleInputChange('spo2', e.target.value)}
                  placeholder="95-100"
                  helperText="Oxygen saturation level"
                  inputProps={{ min: 0, max: 100 }}
                />
              </Grid>

              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Heart Rate (bpm)"
                  type="number"
                  value={formData.heart_rate}
                  onChange={(e) => handleInputChange('heart_rate', e.target.value)}
                  placeholder="60-100"
                  helperText="Beats per minute"
                  inputProps={{ min: 0, max: 300 }}
                />
              </Grid>

              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Blood Pressure (Systolic)"
                  type="number"
                  value={formData.bp_systolic}
                  onChange={(e) => handleInputChange('bp_systolic', e.target.value)}
                  placeholder="120"
                  helperText="Upper number (mmHg)"
                  inputProps={{ min: 0, max: 300 }}
                />
              </Grid>

              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Blood Pressure (Diastolic)"
                  type="number"
                  value={formData.bp_diastolic}
                  onChange={(e) => handleInputChange('bp_diastolic', e.target.value)}
                  placeholder="80"
                  helperText="Lower number (mmHg)"
                  inputProps={{ min: 0, max: 200 }}
                />
              </Grid>

              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Temperature (°F)"
                  type="number"
                  value={formData.temperature}
                  onChange={(e) => handleInputChange('temperature', e.target.value)}
                  placeholder="98.6"
                  helperText="Body temperature"
                  inputProps={{ min: 90, max: 110, step: 0.1 }}
                />
              </Grid>

              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Respiratory Rate (breaths/min)"
                  type="number"
                  value={formData.respiratory_rate}
                  onChange={(e) => handleInputChange('respiratory_rate', e.target.value)}
                  placeholder="12-20"
                  helperText="Breaths per minute"
                  inputProps={{ min: 0, max: 100 }}
                />
              </Grid>
            </Grid>

            <Alert severity="info" sx={{ mt: 3 }}>
              <Typography variant="body2">
                <strong>Note:</strong> Vitals will be verified by our nursing staff. If you enter critical values,
                our AI system will prioritize your consultation.
              </Typography>
            </Alert>
          </Box>
        );

      default:
        return null;
    }
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        py: 4,
      }}
    >
      <Container maxWidth="md">
        <Paper elevation={8} sx={{ p: 4, borderRadius: 4 }}>
          {/* Header */}
          <Box sx={{ textAlign: 'center', mb: 4 }}>
            <LocalHospital sx={{ fontSize: 50, color: 'primary.main', mb: 1 }} />
            <Typography variant="h4" component="h1" gutterBottom fontWeight={600}>
              Patient Registration
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Aastha Hospitals - Outpatient Consultation
            </Typography>
          </Box>

          {/* Stepper */}
          <Stepper activeStep={activeStep} sx={{ mb: 4 }}>
            {steps.map((label) => (
              <Step key={label}>
                <StepLabel>{label}</StepLabel>
              </Step>
            ))}
          </Stepper>

          {/* Error Alert */}
          {error && (
            <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
              {error}
            </Alert>
          )}

          {/* Step Content */}
          <Box sx={{ mb: 4 }}>{renderStepContent()}</Box>

          {/* Navigation Buttons */}
          <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
            <Button
              startIcon={<ArrowBack />}
              onClick={() => (activeStep === 0 ? navigate('/') : handleBack())}
              disabled={isLoading}
            >
              {activeStep === 0 ? 'Back to Home' : 'Back'}
            </Button>

            <Button
              variant="contained"
              onClick={handleNext}
              disabled={isLoading || isCheckingTriage}
              startIcon={
                isLoading || isCheckingTriage ? (
                  <CircularProgress size={20} />
                ) : activeStep === 2 ? (
                  <PersonAdd />
                ) : null
              }
              sx={{ minWidth: 120 }}
            >
              {isCheckingTriage
                ? 'Analyzing...'
                : isLoading
                ? 'Processing...'
                : activeStep === 2
                ? 'Register'
                : 'Next'}
            </Button>
          </Box>
        </Paper>

        {/* Triage Warning Dialog */}
        <Dialog
          open={triageDialogOpen}
          onClose={() => setTriageDialogOpen(false)}
          maxWidth="sm"
          fullWidth
        >
          <DialogTitle sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Warning color="error" sx={{ fontSize: 32 }} />
            <Typography variant="h6" component="span">
              Critical Condition Detected
            </Typography>
          </DialogTitle>
          <DialogContent>
            {triageResult && (
              <Box>
                <Alert severity="error" sx={{ mb: 2 }}>
                  <Typography variant="body1" fontWeight={600} gutterBottom>
                    ⚠️ IMMEDIATE MEDICAL ATTENTION REQUIRED
                  </Typography>
                  <Typography variant="body2">
                    Based on the information provided, our AI system has detected signs of a potentially
                    life-threatening condition.
                  </Typography>
                </Alert>

                <Typography variant="body2" paragraph>
                  <strong>Analysis:</strong>
                </Typography>
                <Paper variant="outlined" sx={{ p: 2, mb: 2, bgcolor: 'grey.50' }}>
                  <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap' }}>
                    {triageResult.patient_text}
                  </Typography>
                </Paper>

                <Alert severity="warning" sx={{ mb: 2 }}>
                  <Typography variant="body2" fontWeight={600} gutterBottom>
                    Recommended Action:
                  </Typography>
                  <Typography variant="body2">
                    Please proceed to the <strong>Emergency Department</strong> immediately or call emergency
                    services (108/102).
                  </Typography>
                </Alert>

                <Typography variant="body2" color="text.secondary">
                  If you choose to continue with outpatient booking, you will be assigned a priority token
                  (1-19) for immediate attention. However, emergency care is strongly recommended.
                </Typography>
              </Box>
            )}
          </DialogContent>
          <DialogActions sx={{ p: 2, gap: 1 }}>
            <Button
              variant="outlined"
              color="error"
              onClick={() => {
                setTriageDialogOpen(false);
                window.open('tel:108', '_self'); // Emergency number
              }}
              startIcon={<Warning />}
            >
              Call Emergency (108)
            </Button>
            <Button
              variant="contained"
              color="warning"
              onClick={() => handleTriageDialogClose(true)}
              startIcon={<CheckCircle />}
            >
              Continue with Booking
            </Button>
          </DialogActions>
        </Dialog>
      </Container>
    </Box>
  );
};

export default PatientRegistrationPage;

// Made with Bob
