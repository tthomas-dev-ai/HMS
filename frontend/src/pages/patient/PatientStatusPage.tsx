import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  Chip,
  LinearProgress,
  Button,
  Alert,
  Divider,
} from '@mui/material';
import {
  CheckCircle,
  HourglassEmpty,
  LocalHospital,
  Person,
  Phone,
  Email,
  AccessTime,
  ArrowBack,
} from '@mui/icons-material';
import { patientsApi } from '../../api/patients';
import { Patient, PatientStatus } from '../../types';
import { statusColors } from '../../theme/muiTheme';

const PatientStatusPage = () => {
  const { patientId } = useParams<{ patientId: string }>();
  const navigate = useNavigate();
  const [patient, setPatient] = useState<Patient | null>(null);
  const [queuePosition, setQueuePosition] = useState<number | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (patientId) {
      fetchPatientData();
      // Poll for updates every 30 seconds
      const interval = setInterval(fetchPatientData, 30000);
      return () => clearInterval(interval);
    }
  }, [patientId]);

  const fetchPatientData = async () => {
    try {
      const id = parseInt(patientId!);
      const [patientData, positionData] = await Promise.all([
        patientsApi.getById(id),
        patientsApi.getQueuePosition(id),
      ]);
      
      setPatient(patientData);
      setQueuePosition(positionData.position);
      setError(null);
    } catch (err: any) {
      setError('Failed to load patient information');
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusInfo = (status: PatientStatus) => {
    const statusMap = {
      [PatientStatus.REGISTERED]: {
        label: 'Registered',
        color: statusColors.REGISTERED,
        icon: <CheckCircle />,
        message: 'Your registration is complete. Please wait for your turn.',
      },
      [PatientStatus.BOOKED]: {
        label: 'Booked',
        color: statusColors.BOOKED,
        icon: <CheckCircle />,
        message: 'Your appointment is confirmed.',
      },
      [PatientStatus.WAITING]: {
        label: 'Waiting',
        color: statusColors.WAITING,
        icon: <HourglassEmpty />,
        message: 'Please wait in the waiting area. You will be called soon.',
      },
      [PatientStatus.IN_CONSULTATION]: {
        label: 'In Consultation',
        color: statusColors.IN_CONSULTATION,
        icon: <LocalHospital />,
        message: 'You are currently being consulted by the doctor.',
      },
      [PatientStatus.COMPLETED]: {
        label: 'Completed',
        color: statusColors.COMPLETED,
        icon: <CheckCircle />,
        message: 'Your consultation is complete. Please collect your prescription.',
      },
      [PatientStatus.CANCELLED]: {
        label: 'Cancelled',
        color: statusColors.CANCELLED,
        icon: <CheckCircle />,
        message: 'Your appointment has been cancelled.',
      },
    };

    return statusMap[status] || statusMap[PatientStatus.REGISTERED];
  };

  if (isLoading) {
    return (
      <Box sx={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <LinearProgress sx={{ width: '50%' }} />
      </Box>
    );
  }

  if (error || !patient) {
    return (
      <Container maxWidth="md" sx={{ py: 4 }}>
        <Alert severity="error">{error || 'Patient not found'}</Alert>
        <Button onClick={() => navigate('/')} sx={{ mt: 2 }}>
          Back to Home
        </Button>
      </Container>
    );
  }

  const statusInfo = getStatusInfo(patient.status);

  return (
    <Box sx={{ minHeight: '100vh', bgcolor: 'background.default', py: 4 }}>
      <Container maxWidth="lg">
        <Button
          startIcon={<ArrowBack />}
          onClick={() => navigate('/')}
          sx={{ mb: 3 }}
        >
          Back to Home
        </Button>

        {/* Header Card */}
        <Paper elevation={3} sx={{ p: 3, mb: 3, textAlign: 'center' }}>
          <LocalHospital sx={{ fontSize: 60, color: 'primary.main', mb: 2 }} />
          <Typography variant="h4" gutterBottom fontWeight={600}>
            Patient Status
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Aastha Hospitals - Outpatient Department
          </Typography>
        </Paper>

        <Grid container spacing={3}>
          {/* Token & Status Card */}
          <Grid item xs={12} md={6}>
            <Card elevation={3}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Token Information
                </Typography>
                <Divider sx={{ mb: 2 }} />
                
                <Box sx={{ textAlign: 'center', py: 3 }}>
                  <Typography variant="h2" fontWeight={700} color="primary.main">
                    {patient.token_number || 'Pending'}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Your Token Number
                  </Typography>

                  <Chip
                    label={statusInfo.label}
                    icon={statusInfo.icon}
                    sx={{
                      mt: 2,
                      bgcolor: statusInfo.color,
                      color: 'white',
                      fontWeight: 600,
                      fontSize: '1rem',
                      py: 2,
                    }}
                  />

                  <Alert severity="info" sx={{ mt: 3 }}>
                    {statusInfo.message}
                  </Alert>
                </Box>
              </CardContent>
            </Card>
          </Grid>

          {/* Queue Position Card */}
          <Grid item xs={12} md={6}>
            <Card elevation={3}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Queue Status
                </Typography>
                <Divider sx={{ mb: 2 }} />

                <Box sx={{ textAlign: 'center', py: 3 }}>
                  {queuePosition !== null && queuePosition > 0 ? (
                    <>
                      <Typography variant="h2" fontWeight={700} color="secondary.main">
                        {queuePosition}
                      </Typography>
                      <Typography variant="body2" color="text.secondary" gutterBottom>
                        Patients Ahead of You
                      </Typography>

                      <Box sx={{ mt: 3 }}>
                        <AccessTime sx={{ fontSize: 40, color: 'text.secondary', mb: 1 }} />
                        <Typography variant="body1" color="text.secondary">
                          Estimated Wait Time
                        </Typography>
                        <Typography variant="h5" fontWeight={600}>
                          {queuePosition * 15} minutes
                        </Typography>
                      </Box>
                    </>
                  ) : (
                    <>
                      <CheckCircle sx={{ fontSize: 80, color: 'success.main', mb: 2 }} />
                      <Typography variant="h6" color="success.main">
                        You're Next!
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Please proceed to the consultation room
                      </Typography>
                    </>
                  )}
                </Box>
              </CardContent>
            </Card>
          </Grid>

          {/* Patient Details Card */}
          <Grid item xs={12}>
            <Card elevation={3}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Patient Details
                </Typography>
                <Divider sx={{ mb: 2 }} />

                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6}>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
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

                  {patient.email && (
                    <Grid item xs={12} sm={6}>
                      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                        <Email sx={{ mr: 1, color: 'text.secondary' }} />
                        <Box>
                          <Typography variant="caption" color="text.secondary">
                            Email
                          </Typography>
                          <Typography variant="body1">{patient.email}</Typography>
                        </Box>
                      </Box>
                    </Grid>
                  )}

                  {patient.phone && (
                    <Grid item xs={12} sm={6}>
                      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                        <Phone sx={{ mr: 1, color: 'text.secondary' }} />
                        <Box>
                          <Typography variant="caption" color="text.secondary">
                            Phone
                          </Typography>
                          <Typography variant="body1">{patient.phone}</Typography>
                        </Box>
                      </Box>
                    </Grid>
                  )}

                  <Grid item xs={12} sm={6}>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                      <AccessTime sx={{ mr: 1, color: 'text.secondary' }} />
                      <Box>
                        <Typography variant="caption" color="text.secondary">
                          Registered At
                        </Typography>
                        <Typography variant="body1">
                          {new Date(patient.registered_at).toLocaleString()}
                        </Typography>
                      </Box>
                    </Box>
                  </Grid>
                </Grid>

                {patient.symptoms && (
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="caption" color="text.secondary">
                      Symptoms
                    </Typography>
                    <Typography variant="body1">{patient.symptoms}</Typography>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Auto-refresh Notice */}
        <Alert severity="info" sx={{ mt: 3 }}>
          This page automatically refreshes every 30 seconds to show the latest status.
        </Alert>
      </Container>
    </Box>
  );
};

export default PatientStatusPage;

// Made with Bob
