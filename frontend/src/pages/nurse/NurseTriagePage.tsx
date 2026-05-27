import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  Button,
  Alert,
  CircularProgress,
  Divider,
  Chip,
  TextField,
  FormControl,
  FormLabel,
  RadioGroup,
  FormControlLabel,
  Radio,
} from '@mui/material';
import {
  ArrowBack,
  Warning,
  CheckCircle,
  Save,
  LocalHospital,
  Person,
  Favorite,
  Thermostat,
  Air,
} from '@mui/icons-material';
import { patientsApi } from '../../api/patients';
import { vitalsApi } from '../../api/vitals';
import { triageApi } from '../../api/triage';
import { Patient, Vitals, Triage, SeverityLevel } from '../../types';
import { severityColors } from '../../theme/muiTheme';
import { showSuccess, showError } from '../../store/notificationStore';

const NurseTriagePage = () => {
  const { patientId } = useParams<{ patientId: string }>();
  const navigate = useNavigate();
  
  const [patient, setPatient] = useState<Patient | null>(null);
  const [vitals, setVitals] = useState<Vitals | null>(null);
  const [triage, setTriage] = useState<Triage | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Override form state
  const [overrideSeverity, setOverrideSeverity] = useState<SeverityLevel | null>(null);
  const [nurseNotes, setNurseNotes] = useState('');
  const [showOverrideForm, setShowOverrideForm] = useState(false);

  useEffect(() => {
    if (patientId) {
      fetchTriageData();
    }
  }, [patientId]);

  const fetchTriageData = async () => {
    try {
      const id = parseInt(patientId!);
      const [patientData, vitalsData, triageData] = await Promise.all([
        patientsApi.getById(id),
        vitalsApi.getLatest(id),
        triageApi.getByPatient(id),
      ]);
      
      setPatient(patientData);
      setVitals(vitalsData);
      setTriage(triageData);
      setError(null);
    } catch (err: any) {
      setError('Failed to load triage information');
      showError('Failed to load triage information');
    } finally {
      setIsLoading(false);
    }
  };

  const handleOverride = async () => {
    if (!overrideSeverity || !nurseNotes.trim()) {
      showError('Please select severity and provide notes');
      return;
    }

    setIsSaving(true);
    try {
      await triageApi.override({
        triage_id: triage!.id,
        severity: overrideSeverity,
        nurse_notes: nurseNotes,
      });
      
      showSuccess('Triage decision overridden successfully');
      
      // Refresh triage data
      await fetchTriageData();
      setShowOverrideForm(false);
      setOverrideSeverity(null);
      setNurseNotes('');
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to override triage';
      showError(errorMessage);
    } finally {
      setIsSaving(false);
    }
  };

  const handleConfirm = () => {
    showSuccess('Triage confirmed. Patient status updated.');
    navigate('/nurse');
  };

  const getSeverityInfo = (severity: SeverityLevel) => {
    const severityMap = {
      [SeverityLevel.SEVERE]: {
        label: 'SEVERE',
        color: severityColors.SEVERE,
        icon: <Warning />,
        message: 'Patient requires immediate emergency care',
        action: 'Move to Emergency Department',
      },
      [SeverityLevel.NORMAL]: {
        label: 'NORMAL',
        color: severityColors.NORMAL,
        icon: <CheckCircle />,
        message: 'Patient can proceed with regular consultation',
        action: 'Continue to Consultation Queue',
      },
      [SeverityLevel.UNKNOWN]: {
        label: 'UNKNOWN',
        color: severityColors.UNKNOWN,
        icon: <Warning />,
        message: 'Unable to determine severity',
        action: 'Manual Assessment Required',
      },
    };

    return severityMap[severity] || severityMap[SeverityLevel.UNKNOWN];
  };

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '80vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !patient || !triage) {
    return (
      <Container maxWidth="md" sx={{ py: 4 }}>
        <Alert severity="error">{error || 'Triage data not found'}</Alert>
        <Button onClick={() => navigate('/nurse')} sx={{ mt: 2 }} startIcon={<ArrowBack />}>
          Back to Queue
        </Button>
      </Container>
    );
  }

  const severityInfo = getSeverityInfo(triage.severity);

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Button
        startIcon={<ArrowBack />}
        onClick={() => navigate('/nurse')}
        sx={{ mb: 3 }}
      >
        Back to Queue
      </Button>

      {/* Patient Information */}
      <Card elevation={3} sx={{ mb: 3 }}>
        <CardContent>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="h6" fontWeight={600}>
              Patient Information
            </Typography>
            <Chip
              label={`Token: ${patient.token_number || 'Pending'}`}
              color="primary"
              sx={{ fontWeight: 600 }}
            />
          </Box>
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
                    {patient.name}
                  </Typography>
                </Box>
              </Box>
            </Grid>

            {patient.symptoms && (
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

      {/* Vitals Display */}
      {vitals && (
        <Card elevation={3} sx={{ mb: 3 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom fontWeight={600}>
              Recorded Vital Signs
            </Typography>
            <Divider sx={{ mb: 2 }} />
            
            <Grid container spacing={2}>
              {vitals.spo2 && (
                <Grid item xs={6} sm={4}>
                  <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'background.default', borderRadius: 2 }}>
                    <Air sx={{ fontSize: 40, color: 'primary.main', mb: 1 }} />
                    <Typography variant="h5" fontWeight={700}>
                      {vitals.spo2}%
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      SpO2
                    </Typography>
                  </Box>
                </Grid>
              )}

              {vitals.heart_rate && (
                <Grid item xs={6} sm={4}>
                  <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'background.default', borderRadius: 2 }}>
                    <Favorite sx={{ fontSize: 40, color: 'error.main', mb: 1 }} />
                    <Typography variant="h5" fontWeight={700}>
                      {vitals.heart_rate}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      Heart Rate (bpm)
                    </Typography>
                  </Box>
                </Grid>
              )}

              {vitals.bp_systolic && vitals.bp_diastolic && (
                <Grid item xs={6} sm={4}>
                  <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'background.default', borderRadius: 2 }}>
                    <LocalHospital sx={{ fontSize: 40, color: 'success.main', mb: 1 }} />
                    <Typography variant="h5" fontWeight={700}>
                      {vitals.bp_systolic}/{vitals.bp_diastolic}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      Blood Pressure (mmHg)
                    </Typography>
                  </Box>
                </Grid>
              )}

              {vitals.temperature && (
                <Grid item xs={6} sm={4}>
                  <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'background.default', borderRadius: 2 }}>
                    <Thermostat sx={{ fontSize: 40, color: 'warning.main', mb: 1 }} />
                    <Typography variant="h5" fontWeight={700}>
                      {vitals.temperature}°F
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      Temperature
                    </Typography>
                  </Box>
                </Grid>
              )}

              {vitals.respiratory_rate && (
                <Grid item xs={6} sm={4}>
                  <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'background.default', borderRadius: 2 }}>
                    <Air sx={{ fontSize: 40, color: 'info.main', mb: 1 }} />
                    <Typography variant="h5" fontWeight={700}>
                      {vitals.respiratory_rate}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      Respiratory Rate (/min)
                    </Typography>
                  </Box>
                </Grid>
              )}
            </Grid>

            {vitals.notes && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="caption" color="text.secondary">
                  Notes
                </Typography>
                <Typography variant="body2">{vitals.notes}</Typography>
              </Box>
            )}
          </CardContent>
        </Card>
      )}

      {/* AI Triage Results */}
      <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
        <Typography variant="h5" gutterBottom fontWeight={600}>
          AI Triage Analysis
        </Typography>
        <Divider sx={{ mb: 3 }} />

        {/* Severity Badge */}
        <Box sx={{ textAlign: 'center', mb: 3 }}>
          <Chip
            icon={severityInfo.icon}
            label={severityInfo.label}
            sx={{
              bgcolor: severityInfo.color,
              color: 'white',
              fontSize: '1.5rem',
              fontWeight: 700,
              py: 3,
              px: 2,
            }}
          />
          <Typography variant="h6" sx={{ mt: 2 }}>
            {severityInfo.message}
          </Typography>
        </Box>

        {/* AI Analysis */}
        {triage.ai_analysis && (
          <Alert severity={triage.severity === SeverityLevel.SEVERE ? 'error' : 'success'} sx={{ mb: 3 }}>
            <Typography variant="subtitle2" fontWeight={600} gutterBottom>
              AI Analysis:
            </Typography>
            <Typography variant="body2">{triage.ai_analysis}</Typography>
          </Alert>
        )}

        {/* Override Information */}
        {triage.nurse_override && (
          <Alert severity="warning" sx={{ mb: 3 }}>
            <Typography variant="subtitle2" fontWeight={600} gutterBottom>
              Nurse Override Applied
            </Typography>
            {triage.nurse_notes && (
              <Typography variant="body2">
                <strong>Notes:</strong> {triage.nurse_notes}
              </Typography>
            )}
          </Alert>
        )}

        {/* Override Form */}
        {!showOverrideForm ? (
          <Box sx={{ textAlign: 'center' }}>
            <Button
              variant="outlined"
              color="warning"
              onClick={() => setShowOverrideForm(true)}
              sx={{ mr: 2 }}
            >
              Override AI Decision
            </Button>
            <Button
              variant="contained"
              color="primary"
              onClick={handleConfirm}
              size="large"
            >
              {severityInfo.action}
            </Button>
          </Box>
        ) : (
          <Box sx={{ mt: 3, p: 3, bgcolor: 'background.default', borderRadius: 2 }}>
            <Typography variant="h6" gutterBottom fontWeight={600}>
              Override AI Triage Decision
            </Typography>
            <Divider sx={{ mb: 3 }} />

            <FormControl component="fieldset" fullWidth sx={{ mb: 3 }}>
              <FormLabel component="legend">Select Severity Level</FormLabel>
              <RadioGroup
                value={overrideSeverity || ''}
                onChange={(e) => setOverrideSeverity(e.target.value as SeverityLevel)}
              >
                <FormControlLabel
                  value={SeverityLevel.SEVERE}
                  control={<Radio />}
                  label={
                    <Box sx={{ display: 'flex', alignItems: 'center' }}>
                      <Warning sx={{ mr: 1, color: severityColors.SEVERE }} />
                      <Typography>SEVERE - Requires immediate emergency care</Typography>
                    </Box>
                  }
                />
                <FormControlLabel
                  value={SeverityLevel.NORMAL}
                  control={<Radio />}
                  label={
                    <Box sx={{ display: 'flex', alignItems: 'center' }}>
                      <CheckCircle sx={{ mr: 1, color: severityColors.NORMAL }} />
                      <Typography>NORMAL - Can proceed with regular consultation</Typography>
                    </Box>
                  }
                />
              </RadioGroup>
            </FormControl>

            <TextField
              fullWidth
              multiline
              rows={4}
              label="Nurse Notes (Required)"
              value={nurseNotes}
              onChange={(e) => setNurseNotes(e.target.value)}
              placeholder="Explain the reason for overriding the AI decision..."
              required
              sx={{ mb: 3 }}
            />

            <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
              <Button
                variant="outlined"
                onClick={() => {
                  setShowOverrideForm(false);
                  setOverrideSeverity(null);
                  setNurseNotes('');
                }}
                disabled={isSaving}
              >
                Cancel
              </Button>
              <Button
                variant="contained"
                color="warning"
                onClick={handleOverride}
                disabled={!overrideSeverity || !nurseNotes.trim() || isSaving}
                startIcon={isSaving ? <CircularProgress size={20} /> : <Save />}
              >
                {isSaving ? 'Saving...' : 'Confirm Override'}
              </Button>
            </Box>
          </Box>
        )}
      </Paper>
    </Container>
  );
};

export default NurseTriagePage;

// Made with Bob
