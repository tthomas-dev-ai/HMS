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
  TextField,
  Divider,
  Chip,
  CircularProgress,
  Alert,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemText,
} from '@mui/material';
import {
  ArrowBack,
  ExpandMore,
  Save,
  Print,
  Add,
  Delete,
  Person,
  Phone,
  Email,
  Favorite,
  Air,
  Thermostat,
  LocalHospital,
  Warning,
  CheckCircle,
} from '@mui/icons-material';
import { patientsApi } from '../../api/patients';
import { vitalsApi } from '../../api/vitals';
import { triageApi } from '../../api/triage';
import { prescriptionsApi } from '../../api/prescriptions';
import { useAuthStore } from '../../store/authStore';
import { Patient, Vitals, Triage, Prescription, SeverityLevel, PatientStatus } from '../../types';
import { severityColors } from '../../theme/muiTheme';
import { showSuccess, showError } from '../../store/notificationStore';

interface Medicine {
  name: string;
  dosage: string;
  frequency: string;
  duration: string;
}

const DoctorConsultationPage = () => {
  const { patientId } = useParams<{ patientId: string }>();
  const navigate = useNavigate();
  const { user } = useAuthStore();
  
  const [patient, setPatient] = useState<Patient | null>(null);
  const [vitalsHistory, setVitalsHistory] = useState<Vitals[]>([]);
  const [latestVitals, setLatestVitals] = useState<Vitals | null>(null);
  const [triage, setTriage] = useState<Triage | null>(null);
  const [prescriptions, setPrescriptions] = useState<Prescription[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Prescription form state
  const [diagnosis, setDiagnosis] = useState('');
  const [medicines, setMedicines] = useState<Medicine[]>([
    { name: '', dosage: '', frequency: '', duration: '' }
  ]);
  const [notes, setNotes] = useState('');
  const [showPrescriptionDialog, setShowPrescriptionDialog] = useState(false);

  useEffect(() => {
    if (patientId) {
      fetchPatientData();
    }
  }, [patientId]);

  const fetchPatientData = async () => {
    try {
      const id = parseInt(patientId!);
      const [patientData, vitalsData, triageData, prescriptionsData] = await Promise.all([
        patientsApi.getById(id),
        vitalsApi.getHistory(id),
        triageApi.getByPatient(id).catch(() => null),
        prescriptionsApi.getByPatient(id).catch(() => []),
      ]);
      
      setPatient(patientData);
      setVitalsHistory(vitalsData);
      setLatestVitals(vitalsData[0] || null);
      setTriage(triageData);
      setPrescriptions(prescriptionsData);
      setError(null);
    } catch (err: any) {
      setError('Failed to load patient information');
      showError('Failed to load patient information');
    } finally {
      setIsLoading(false);
    }
  };

  const handleAddMedicine = () => {
    setMedicines([...medicines, { name: '', dosage: '', frequency: '', duration: '' }]);
  };

  const handleRemoveMedicine = (index: number) => {
    setMedicines(medicines.filter((_, i) => i !== index));
  };

  const handleMedicineChange = (index: number, field: keyof Medicine, value: string) => {
    const updatedMedicines = [...medicines];
    updatedMedicines[index][field] = value;
    setMedicines(updatedMedicines);
  };

  const handleStartConsultation = async () => {
    try {
      await patientsApi.updateStatus(parseInt(patientId!), {
        status: PatientStatus.IN_CONSULTATION,
      });
      showSuccess('Consultation started');
      await fetchPatientData();
    } catch (err: any) {
      showError('Failed to start consultation');
    }
  };

  const handleSavePrescription = async () => {
    if (!diagnosis.trim()) {
      showError('Please enter a diagnosis');
      return;
    }

    const validMedicines = medicines.filter(m => m.name.trim() !== '');
    if (validMedicines.length === 0) {
      showError('Please add at least one medicine');
      return;
    }

    setIsSaving(true);
    try {
      const medicineStrings = validMedicines.map(
        m => `${m.name} - ${m.dosage} - ${m.frequency} - ${m.duration}`
      );

      const prescription = await prescriptionsApi.create({
        patient_id: parseInt(patientId!),
        medicines: medicineStrings,
        diagnosis,
        notes: notes.trim() || undefined,
      });

      showSuccess('Prescription saved successfully');
      setPrescriptions([prescription, ...prescriptions]);
      setShowPrescriptionDialog(false);
      
      // Reset form
      setDiagnosis('');
      setMedicines([{ name: '', dosage: '', frequency: '', duration: '' }]);
      setNotes('');
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to save prescription';
      showError(errorMessage);
    } finally {
      setIsSaving(false);
    }
  };

  const handleGeneratePdf = async (prescriptionId: number) => {
    try {
      await prescriptionsApi.generatePdf(prescriptionId);
      showSuccess('PDF generated successfully');
      
      // Download the PDF
      const blob = await prescriptionsApi.downloadPdf(prescriptionId);
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `prescription_${prescriptionId}.pdf`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err: any) {
      showError('Failed to generate PDF');
    }
  };

  const handleCompleteConsultation = async () => {
    if (prescriptions.length === 0) {
      showError('Please create a prescription before completing consultation');
      return;
    }

    try {
      await patientsApi.updateStatus(parseInt(patientId!), {
        status: PatientStatus.COMPLETED,
      });
      showSuccess('Consultation completed');
      navigate('/doctor');
    } catch (err: any) {
      showError('Failed to complete consultation');
    }
  };

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '80vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !patient) {
    return (
      <Container maxWidth="md" sx={{ py: 4 }}>
        <Alert severity="error">{error || 'Patient not found'}</Alert>
        <Button onClick={() => navigate('/doctor')} sx={{ mt: 2 }} startIcon={<ArrowBack />}>
          Back to Queue
        </Button>
      </Container>
    );
  }

  const getSeverityInfo = (severity: SeverityLevel) => {
    const severityMap = {
      [SeverityLevel.SEVERE]: { label: 'SEVERE', color: severityColors.SEVERE, icon: <Warning /> },
      [SeverityLevel.NORMAL]: { label: 'NORMAL', color: severityColors.NORMAL, icon: <CheckCircle /> },
      [SeverityLevel.UNKNOWN]: { label: 'UNKNOWN', color: severityColors.UNKNOWN, icon: <Warning /> },
    };
    return severityMap[severity] || severityMap[SeverityLevel.UNKNOWN];
  };

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      <Button
        startIcon={<ArrowBack />}
        onClick={() => navigate('/doctor')}
        sx={{ mb: 3 }}
      >
        Back to Queue
      </Button>

      <Grid container spacing={3}>
        {/* Left Column - Patient Info & History */}
        <Grid item xs={12} md={6}>
          {/* Patient Information */}
          <Card elevation={3} sx={{ mb: 3 }}>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6" fontWeight={600}>
                  Patient Information
                </Typography>
                <Chip
                  label={`Token: ${patient.token_number || 'N/A'}`}
                  color="primary"
                  sx={{ fontWeight: 600 }}
                />
              </Box>
              <Divider sx={{ mb: 2 }} />
              
              <Grid container spacing={2}>
                <Grid item xs={12}>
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

                {patient.email && (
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

                {patient.symptoms && (
                  <Grid item xs={12}>
                    <Typography variant="caption" color="text.secondary">
                      Symptoms
                    </Typography>
                    <Typography variant="body2">{patient.symptoms}</Typography>
                  </Grid>
                )}
              </Grid>

              {patient.status === PatientStatus.WAITING && (
                <Button
                  variant="contained"
                  fullWidth
                  sx={{ mt: 2 }}
                  onClick={handleStartConsultation}
                >
                  Start Consultation
                </Button>
              )}
            </CardContent>
          </Card>

          {/* Latest Vitals */}
          {latestVitals && (
            <Card elevation={3} sx={{ mb: 3 }}>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  Latest Vital Signs
                </Typography>
                <Divider sx={{ mb: 2 }} />
                
                <Grid container spacing={2}>
                  {latestVitals.spo2 && (
                    <Grid item xs={6} sm={4}>
                      <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'background.default', borderRadius: 2 }}>
                        <Air sx={{ fontSize: 30, color: 'primary.main', mb: 1 }} />
                        <Typography variant="h6" fontWeight={700}>
                          {latestVitals.spo2}%
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          SpO2
                        </Typography>
                      </Box>
                    </Grid>
                  )}

                  {latestVitals.heart_rate && (
                    <Grid item xs={6} sm={4}>
                      <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'background.default', borderRadius: 2 }}>
                        <Favorite sx={{ fontSize: 30, color: 'error.main', mb: 1 }} />
                        <Typography variant="h6" fontWeight={700}>
                          {latestVitals.heart_rate}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          HR (bpm)
                        </Typography>
                      </Box>
                    </Grid>
                  )}

                  {latestVitals.bp_systolic && latestVitals.bp_diastolic && (
                    <Grid item xs={6} sm={4}>
                      <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'background.default', borderRadius: 2 }}>
                        <LocalHospital sx={{ fontSize: 30, color: 'success.main', mb: 1 }} />
                        <Typography variant="h6" fontWeight={700}>
                          {latestVitals.bp_systolic}/{latestVitals.bp_diastolic}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          BP (mmHg)
                        </Typography>
                      </Box>
                    </Grid>
                  )}

                  {latestVitals.temperature && (
                    <Grid item xs={6} sm={4}>
                      <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'background.default', borderRadius: 2 }}>
                        <Thermostat sx={{ fontSize: 30, color: 'warning.main', mb: 1 }} />
                        <Typography variant="h6" fontWeight={700}>
                          {latestVitals.temperature}°F
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          Temperature
                        </Typography>
                      </Box>
                    </Grid>
                  )}
                </Grid>

                {latestVitals.notes && (
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="caption" color="text.secondary">
                      Notes
                    </Typography>
                    <Typography variant="body2">{latestVitals.notes}</Typography>
                  </Box>
                )}
              </CardContent>
            </Card>
          )}

          {/* Triage Information */}
          {triage && (
            <Card elevation={3} sx={{ mb: 3 }}>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  Triage Assessment
                </Typography>
                <Divider sx={{ mb: 2 }} />
                
                <Box sx={{ textAlign: 'center', mb: 2 }}>
                  <Chip
                    icon={getSeverityInfo(triage.severity).icon}
                    label={getSeverityInfo(triage.severity).label}
                    sx={{
                      bgcolor: getSeverityInfo(triage.severity).color,
                      color: 'white',
                      fontSize: '1rem',
                      fontWeight: 700,
                      py: 2,
                      px: 1,
                    }}
                  />
                </Box>

                {triage.ai_analysis && (
                  <Alert severity={triage.severity === SeverityLevel.SEVERE ? 'error' : 'success'} sx={{ mb: 2 }}>
                    <Typography variant="body2">{triage.ai_analysis}</Typography>
                  </Alert>
                )}

                {triage.nurse_override && triage.nurse_notes && (
                  <Alert severity="warning">
                    <Typography variant="subtitle2" fontWeight={600}>
                      Nurse Override
                    </Typography>
                    <Typography variant="body2">{triage.nurse_notes}</Typography>
                  </Alert>
                )}
              </CardContent>
            </Card>
          )}

          {/* Vitals History */}
          {vitalsHistory.length > 1 && (
            <Accordion>
              <AccordionSummary expandIcon={<ExpandMore />}>
                <Typography variant="h6" fontWeight={600}>
                  Vitals History ({vitalsHistory.length} records)
                </Typography>
              </AccordionSummary>
              <AccordionDetails>
                <List>
                  {vitalsHistory.slice(1).map((vital, index) => (
                    <ListItem key={vital.id} divider>
                      <ListItemText
                        primary={`Record ${index + 2}`}
                        secondary={
                          <>
                            {vital.spo2 && `SpO2: ${vital.spo2}% | `}
                            {vital.heart_rate && `HR: ${vital.heart_rate} bpm | `}
                            {vital.bp_systolic && vital.bp_diastolic && `BP: ${vital.bp_systolic}/${vital.bp_diastolic} mmHg`}
                          </>
                        }
                      />
                    </ListItem>
                  ))}
                </List>
              </AccordionDetails>
            </Accordion>
          )}
        </Grid>

        {/* Right Column - Prescriptions */}
        <Grid item xs={12} md={6}>
          <Card elevation={3}>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6" fontWeight={600}>
                  Prescriptions
                </Typography>
                <Button
                  variant="contained"
                  startIcon={<Add />}
                  onClick={() => setShowPrescriptionDialog(true)}
                  disabled={patient.status !== PatientStatus.IN_CONSULTATION}
                >
                  New Prescription
                </Button>
              </Box>
              <Divider sx={{ mb: 2 }} />

              {prescriptions.length === 0 ? (
                <Box sx={{ textAlign: 'center', py: 4 }}>
                  <Typography variant="body1" color="text.secondary">
                    No prescriptions yet
                  </Typography>
                </Box>
              ) : (
                <Box>
                  {prescriptions.map((prescription) => (
                    <Paper key={prescription.id} elevation={2} sx={{ p: 2, mb: 2 }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 1 }}>
                        <Typography variant="subtitle2" fontWeight={600}>
                          Prescription #{prescription.id}
                        </Typography>
                        <Button
                          size="small"
                          startIcon={<Print />}
                          onClick={() => handleGeneratePdf(prescription.id)}
                        >
                          Download PDF
                        </Button>
                      </Box>
                      
                      {prescription.diagnosis && (
                        <Box sx={{ mb: 1 }}>
                          <Typography variant="caption" color="text.secondary">
                            Diagnosis:
                          </Typography>
                          <Typography variant="body2">{prescription.diagnosis}</Typography>
                        </Box>
                      )}

                      <Box sx={{ mb: 1 }}>
                        <Typography variant="caption" color="text.secondary">
                          Medicines:
                        </Typography>
                        {prescription.medicines.map((medicine, idx) => (
                          <Typography key={idx} variant="body2">
                            • {medicine}
                          </Typography>
                        ))}
                      </Box>

                      {prescription.notes && (
                        <Box>
                          <Typography variant="caption" color="text.secondary">
                            Notes:
                          </Typography>
                          <Typography variant="body2">{prescription.notes}</Typography>
                        </Box>
                      )}
                    </Paper>
                  ))}
                </Box>
              )}

              {patient.status === PatientStatus.IN_CONSULTATION && prescriptions.length > 0 && (
                <Button
                  variant="contained"
                  color="success"
                  fullWidth
                  sx={{ mt: 2 }}
                  onClick={handleCompleteConsultation}
                >
                  Complete Consultation
                </Button>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Prescription Dialog */}
      <Dialog
        open={showPrescriptionDialog}
        onClose={() => setShowPrescriptionDialog(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Create Prescription</DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            <TextField
              fullWidth
              label="Diagnosis"
              value={diagnosis}
              onChange={(e) => setDiagnosis(e.target.value)}
              required
              sx={{ mb: 3 }}
            />

            <Typography variant="subtitle2" gutterBottom fontWeight={600}>
              Medicines
            </Typography>
            {medicines.map((medicine, index) => (
              <Paper key={index} elevation={1} sx={{ p: 2, mb: 2 }}>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Medicine Name"
                      value={medicine.name}
                      onChange={(e) => handleMedicineChange(index, 'name', e.target.value)}
                      required
                    />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Dosage"
                      value={medicine.dosage}
                      onChange={(e) => handleMedicineChange(index, 'dosage', e.target.value)}
                      placeholder="e.g., 500mg"
                      required
                    />
                  </Grid>
                  <Grid item xs={12} sm={5}>
                    <TextField
                      fullWidth
                      label="Frequency"
                      value={medicine.frequency}
                      onChange={(e) => handleMedicineChange(index, 'frequency', e.target.value)}
                      placeholder="e.g., Twice daily"
                      required
                    />
                  </Grid>
                  <Grid item xs={12} sm={5}>
                    <TextField
                      fullWidth
                      label="Duration"
                      value={medicine.duration}
                      onChange={(e) => handleMedicineChange(index, 'duration', e.target.value)}
                      placeholder="e.g., 7 days"
                      required
                    />
                  </Grid>
                  <Grid item xs={12} sm={2}>
                    <IconButton
                      color="error"
                      onClick={() => handleRemoveMedicine(index)}
                      disabled={medicines.length === 1}
                    >
                      <Delete />
                    </IconButton>
                  </Grid>
                </Grid>
              </Paper>
            ))}

            <Button
              startIcon={<Add />}
              onClick={handleAddMedicine}
              sx={{ mb: 3 }}
            >
              Add Medicine
            </Button>

            <TextField
              fullWidth
              label="Additional Notes"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              multiline
              rows={3}
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setShowPrescriptionDialog(false)}>
            Cancel
          </Button>
          <Button
            variant="contained"
            onClick={handleSavePrescription}
            disabled={isSaving}
            startIcon={isSaving ? <CircularProgress size={20} /> : <Save />}
          >
            {isSaving ? 'Saving...' : 'Save Prescription'}
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default DoctorConsultationPage;

// Made with Bob
