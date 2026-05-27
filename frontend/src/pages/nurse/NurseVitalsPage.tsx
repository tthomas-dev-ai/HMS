import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Paper,
  Typography,
  Grid,
  TextField,
  Button,
  Alert,
  CircularProgress,
  Card,
  CardContent,
  Divider,
  Chip,
} from '@mui/material';
import {
  Save,
  ArrowBack,
  Warning,
  CheckCircle,
  Person,
  Phone,
  Email,
} from '@mui/icons-material';
import { patientsApi } from '../../api/patients';
import { vitalsApi } from '../../api/vitals';
import { triageApi } from '../../api/triage';
import { Patient, VitalsCreateRequest } from '../../types';
import { showSuccess, showError } from '../../store/notificationStore';

// Normal vital ranges for validation
const VITAL_RANGES = {
  spo2: { min: 90, max: 100, critical: 92 },
  heart_rate: { min: 60, max: 100, critical_low: 50, critical_high: 120 },
  bp_systolic: { min: 90, max: 140, critical_low: 80, critical_high: 180 },
  bp_diastolic: { min: 60, max: 90, critical_low: 50, critical_high: 110 },
  temperature: { min: 97, max: 99, critical_low: 95, critical_high: 103 },
  respiratory_rate: { min: 12, max: 20, critical_low: 10, critical_high: 30 },
};

const NurseVitalsPage = () => {
  const { patientId } = useParams<{ patientId: string }>();
  const navigate = useNavigate();
  
  const [patient, setPatient] = useState<Patient | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [criticalWarnings, setCriticalWarnings] = useState<string[]>([]);

  const [vitals, setVitals] = useState<VitalsCreateRequest>({
    patient_id: parseInt(patientId || '0'),
    spo2: undefined,
    heart_rate: undefined,
    bp_systolic: undefined,
    bp_diastolic: undefined,
    temperature: undefined,
    respiratory_rate: undefined,
    notes: '',
  });

  useEffect(() => {
    if (patientId) {
      fetchPatient();
    }
  }, [patientId]);

  const fetchPatient = async () => {
    try {
      const patientData = await patientsApi.getById(parseInt(patientId!));
      setPatient(patientData);
      setError(null);
    } catch (err: any) {
      setError('Failed to load patient information');
      showError('Failed to load patient information');
    } finally {
      setIsLoading(false);
    }
  };

  const handleVitalChange = (field: keyof VitalsCreateRequest, value: string) => {
    const numValue = value === '' ? undefined : parseFloat(value);
    
    setVitals((prev) => ({
      ...prev,
      [field]: numValue,
    }));

    // Check for critical values
    if (numValue !== undefined && field !== 'notes') {
      checkCriticalValue(field as string, numValue);
    }
  };

  const checkCriticalValue = (field: string, value: number) => {
    const warnings: string[] = [];
    
    switch (field) {
      case 'spo2':
        if (value < VITAL_RANGES.spo2.critical) {
          warnings.push(`⚠️ SpO2 ${value}% is critically low (normal: ${VITAL_RANGES.spo2.min}-${VITAL_RANGES.spo2.max}%)`);
        }
        break;
      case 'heart_rate':
        if (value < VITAL_RANGES.heart_rate.critical_low) {
          warnings.push(`⚠️ Heart Rate ${value} bpm is critically low (normal: ${VITAL_RANGES.heart_rate.min}-${VITAL_RANGES.heart_rate.max} bpm)`);
        } else if (value > VITAL_RANGES.heart_rate.critical_high) {
          warnings.push(`⚠️ Heart Rate ${value} bpm is critically high (normal: ${VITAL_RANGES.heart_rate.min}-${VITAL_RANGES.heart_rate.max} bpm)`);
        }
        break;
      case 'bp_systolic':
        if (value < VITAL_RANGES.bp_systolic.critical_low) {
          warnings.push(`⚠️ Systolic BP ${value} mmHg is critically low (normal: ${VITAL_RANGES.bp_systolic.min}-${VITAL_RANGES.bp_systolic.max} mmHg)`);
        } else if (value > VITAL_RANGES.bp_systolic.critical_high) {
          warnings.push(`⚠️ Systolic BP ${value} mmHg is critically high (normal: ${VITAL_RANGES.bp_systolic.min}-${VITAL_RANGES.bp_systolic.max} mmHg)`);
        }
        break;
      case 'bp_diastolic':
        if (value < VITAL_RANGES.bp_diastolic.critical_low) {
          warnings.push(`⚠️ Diastolic BP ${value} mmHg is critically low (normal: ${VITAL_RANGES.bp_diastolic.min}-${VITAL_RANGES.bp_diastolic.max} mmHg)`);
        } else if (value > VITAL_RANGES.bp_diastolic.critical_high) {
          warnings.push(`⚠️ Diastolic BP ${value} mmHg is critically high (normal: ${VITAL_RANGES.bp_diastolic.min}-${VITAL_RANGES.bp_diastolic.max} mmHg)`);
        }
        break;
      case 'temperature':
        if (value < VITAL_RANGES.temperature.critical_low) {
          warnings.push(`⚠️ Temperature ${value}°F is critically low (normal: ${VITAL_RANGES.temperature.min}-${VITAL_RANGES.temperature.max}°F)`);
        } else if (value > VITAL_RANGES.temperature.critical_high) {
          warnings.push(`⚠️ Temperature ${value}°F is critically high (normal: ${VITAL_RANGES.temperature.min}-${VITAL_RANGES.temperature.max}°F)`);
        }
        break;
      case 'respiratory_rate':
        if (value < VITAL_RANGES.respiratory_rate.critical_low) {
          warnings.push(`⚠️ Respiratory Rate ${value}/min is critically low (normal: ${VITAL_RANGES.respiratory_rate.min}-${VITAL_RANGES.respiratory_rate.max}/min)`);
        } else if (value > VITAL_RANGES.respiratory_rate.critical_high) {
          warnings.push(`⚠️ Respiratory Rate ${value}/min is critically high (normal: ${VITAL_RANGES.respiratory_rate.min}-${VITAL_RANGES.respiratory_rate.max}/min)`);
        }
        break;
    }

    setCriticalWarnings(warnings);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    setError(null);

    try {
      // Record vitals
      const recordedVitals = await vitalsApi.record(vitals);
      showSuccess('Vitals recorded successfully');

      // Trigger AI triage analysis
      try {
        await triageApi.analyze({
          patient_id: parseInt(patientId!),
          vitals_id: recordedVitals.id,
        });
        showSuccess('AI triage analysis completed');
      } catch (triageError) {
        console.error('Triage analysis failed:', triageError);
        showError('Vitals saved but triage analysis failed');
      }

      // Navigate to triage page
      navigate(`/nurse/triage/${patientId}`);
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to record vitals';
      setError(errorMessage);
      showError(errorMessage);
    } finally {
      setIsSaving(false);
    }
  };

  const isFormValid = () => {
    return (
      vitals.spo2 !== undefined ||
      vitals.heart_rate !== undefined ||
      vitals.bp_systolic !== undefined ||
      vitals.bp_diastolic !== undefined ||
      vitals.temperature !== undefined ||
      vitals.respiratory_rate !== undefined
    );
  };

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '80vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error && !patient) {
    return (
      <Container maxWidth="md" sx={{ py: 4 }}>
        <Alert severity="error">{error}</Alert>
        <Button onClick={() => navigate('/nurse')} sx={{ mt: 2 }} startIcon={<ArrowBack />}>
          Back to Queue
        </Button>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Button
        startIcon={<ArrowBack />}
        onClick={() => navigate('/nurse')}
        sx={{ mb: 3 }}
      >
        Back to Queue
      </Button>

      {/* Patient Information Card */}
      <Card elevation={3} sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom fontWeight={600}>
            Patient Information
          </Typography>
          <Divider sx={{ mb: 2 }} />
          
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6}>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <Person sx={{ mr: 1, color: 'text.secondary' }} />
                <Box>
                  <Typography variant="caption" color="text.secondary">
                    Name
                  </Typography>
                  <Typography variant="body1" fontWeight={600}>
                    {patient?.name}
                  </Typography>
                </Box>
              </Box>
            </Grid>

            <Grid item xs={12} sm={6}>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <Typography variant="caption" color="text.secondary" sx={{ mr: 1 }}>
                  Token:
                </Typography>
                <Chip
                  label={patient?.token_number || 'Pending'}
                  color="primary"
                  size="small"
                  sx={{ fontWeight: 600 }}
                />
              </Box>
            </Grid>

            {patient?.phone && (
              <Grid item xs={12} sm={6}>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <Phone sx={{ mr: 1, color: 'text.secondary' }} />
                  <Box>
                    <Typography variant="caption" color="text.secondary">
                      Phone
                    </Typography>
                    <Typography variant="body2">{patient.phone}</Typography>
                  </Box>
                </Box>
              </Grid>
            )}

            {patient?.email && (
              <Grid item xs={12} sm={6}>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <Email sx={{ mr: 1, color: 'text.secondary' }} />
                  <Box>
                    <Typography variant="caption" color="text.secondary">
                      Email
                    </Typography>
                    <Typography variant="body2">{patient.email}</Typography>
                  </Box>
                </Box>
              </Grid>
            )}

            {patient?.symptoms && (
              <Grid item xs={12}>
                <Typography variant="caption" color="text.secondary">
                  Symptoms
                </Typography>
                <Typography variant="body2">{patient.symptoms}</Typography>
              </Grid>
            )}
          </Grid>
        </CardContent>
      </Card>

      {/* Vitals Entry Form */}
      <Paper elevation={3} sx={{ p: 3 }}>
        <Typography variant="h5" gutterBottom fontWeight={600}>
          Record Vital Signs
        </Typography>
        <Typography variant="body2" color="text.secondary" paragraph>
          Enter the patient's vital signs. Critical values will be highlighted automatically.
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {criticalWarnings.length > 0 && (
          <Alert severity="warning" icon={<Warning />} sx={{ mb: 3 }}>
            <Typography variant="subtitle2" fontWeight={600} gutterBottom>
              Critical Values Detected:
            </Typography>
            {criticalWarnings.map((warning, index) => (
              <Typography key={index} variant="body2">
                {warning}
              </Typography>
            ))}
          </Alert>
        )}

        <form onSubmit={handleSubmit}>
          <Grid container spacing={3}>
            {/* SpO2 */}
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="SpO2 (%)"
                type="number"
                value={vitals.spo2 || ''}
                onChange={(e) => handleVitalChange('spo2', e.target.value)}
                placeholder="95-100"
                helperText={`Normal: ${VITAL_RANGES.spo2.min}-${VITAL_RANGES.spo2.max}%`}
                inputProps={{ min: 0, max: 100, step: 0.1 }}
                error={vitals.spo2 !== undefined && vitals.spo2 < VITAL_RANGES.spo2.critical}
              />
            </Grid>

            {/* Heart Rate */}
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Heart Rate (bpm)"
                type="number"
                value={vitals.heart_rate || ''}
                onChange={(e) => handleVitalChange('heart_rate', e.target.value)}
                placeholder="60-100"
                helperText={`Normal: ${VITAL_RANGES.heart_rate.min}-${VITAL_RANGES.heart_rate.max} bpm`}
                inputProps={{ min: 0, max: 300 }}
                error={
                  vitals.heart_rate !== undefined &&
                  (vitals.heart_rate < VITAL_RANGES.heart_rate.critical_low ||
                    vitals.heart_rate > VITAL_RANGES.heart_rate.critical_high)
                }
              />
            </Grid>

            {/* Blood Pressure - Systolic */}
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Blood Pressure - Systolic (mmHg)"
                type="number"
                value={vitals.bp_systolic || ''}
                onChange={(e) => handleVitalChange('bp_systolic', e.target.value)}
                placeholder="120"
                helperText={`Normal: ${VITAL_RANGES.bp_systolic.min}-${VITAL_RANGES.bp_systolic.max} mmHg`}
                inputProps={{ min: 0, max: 300 }}
                error={
                  vitals.bp_systolic !== undefined &&
                  (vitals.bp_systolic < VITAL_RANGES.bp_systolic.critical_low ||
                    vitals.bp_systolic > VITAL_RANGES.bp_systolic.critical_high)
                }
              />
            </Grid>

            {/* Blood Pressure - Diastolic */}
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Blood Pressure - Diastolic (mmHg)"
                type="number"
                value={vitals.bp_diastolic || ''}
                onChange={(e) => handleVitalChange('bp_diastolic', e.target.value)}
                placeholder="80"
                helperText={`Normal: ${VITAL_RANGES.bp_diastolic.min}-${VITAL_RANGES.bp_diastolic.max} mmHg`}
                inputProps={{ min: 0, max: 200 }}
                error={
                  vitals.bp_diastolic !== undefined &&
                  (vitals.bp_diastolic < VITAL_RANGES.bp_diastolic.critical_low ||
                    vitals.bp_diastolic > VITAL_RANGES.bp_diastolic.critical_high)
                }
              />
            </Grid>

            {/* Temperature */}
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Temperature (°F)"
                type="number"
                value={vitals.temperature || ''}
                onChange={(e) => handleVitalChange('temperature', e.target.value)}
                placeholder="98.6"
                helperText={`Normal: ${VITAL_RANGES.temperature.min}-${VITAL_RANGES.temperature.max}°F`}
                inputProps={{ min: 90, max: 110, step: 0.1 }}
                error={
                  vitals.temperature !== undefined &&
                  (vitals.temperature < VITAL_RANGES.temperature.critical_low ||
                    vitals.temperature > VITAL_RANGES.temperature.critical_high)
                }
              />
            </Grid>

            {/* Respiratory Rate */}
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Respiratory Rate (breaths/min)"
                type="number"
                value={vitals.respiratory_rate || ''}
                onChange={(e) => handleVitalChange('respiratory_rate', e.target.value)}
                placeholder="12-20"
                helperText={`Normal: ${VITAL_RANGES.respiratory_rate.min}-${VITAL_RANGES.respiratory_rate.max}/min`}
                inputProps={{ min: 0, max: 100 }}
                error={
                  vitals.respiratory_rate !== undefined &&
                  (vitals.respiratory_rate < VITAL_RANGES.respiratory_rate.critical_low ||
                    vitals.respiratory_rate > VITAL_RANGES.respiratory_rate.critical_high)
                }
              />
            </Grid>

            {/* Notes */}
            <Grid item xs={12}>
              <TextField
                fullWidth
                multiline
                rows={3}
                label="Notes (Optional)"
                value={vitals.notes || ''}
                onChange={(e) => setVitals((prev) => ({ ...prev, notes: e.target.value }))}
                placeholder="Additional observations or notes..."
                helperText="Any additional information about the patient's condition"
              />
            </Grid>
          </Grid>

          {/* Submit Button */}
          <Box sx={{ mt: 4, display: 'flex', justifyContent: 'space-between' }}>
            <Button
              variant="outlined"
              onClick={() => navigate('/nurse')}
              disabled={isSaving}
            >
              Cancel
            </Button>

            <Button
              type="submit"
              variant="contained"
              size="large"
              disabled={!isFormValid() || isSaving}
              startIcon={isSaving ? <CircularProgress size={20} /> : <Save />}
              sx={{ minWidth: 200 }}
            >
              {isSaving ? 'Saving...' : 'Save & Analyze'}
            </Button>
          </Box>

          <Alert severity="info" sx={{ mt: 3 }}>
            <Typography variant="body2">
              <strong>Note:</strong> After saving, the system will automatically perform AI triage analysis
              to determine the severity level. You will be redirected to review the results.
            </Typography>
          </Alert>
        </form>
      </Paper>
    </Container>
  );
};

export default NurseVitalsPage;

// Made with Bob
