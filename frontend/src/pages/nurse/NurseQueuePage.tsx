import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Alert,
  CircularProgress,
  Divider,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Refresh,
  LocalHospital,
  Warning,
  CheckCircle,
  Visibility,
  Edit,
} from '@mui/icons-material';
import { patientsApi } from '../../api/patients';
import { Patient, PatientStatus } from '../../types';
import { statusColors, severityColors } from '../../theme/muiTheme';
import { showError } from '../../store/notificationStore';

const NurseQueuePage = () => {
  const navigate = useNavigate();
  const [patients, setPatients] = useState<Patient[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchQueue();
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchQueue, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchQueue = async () => {
    try {
      const queueData = await patientsApi.getQueue();
      setPatients(queueData);
      setError(null);
    } catch (err: any) {
      const errorMessage = 'Failed to load patient queue';
      setError(errorMessage);
      showError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleRecordVitals = (patientId: number) => {
    navigate(`/nurse/vitals/${patientId}`);
  };

  const handleViewDetails = (patientId: number) => {
    navigate(`/nurse/patient/${patientId}`);
  };

  const getStatusChip = (status: PatientStatus) => {
    return (
      <Chip
        label={status}
        size="small"
        sx={{
          bgcolor: statusColors[status],
          color: 'white',
          fontWeight: 600,
        }}
      />
    );
  };

  const getPriorityBadge = (tokenNumber?: number) => {
    if (!tokenNumber) return null;
    
    const isPriority = tokenNumber >= 1 && tokenNumber <= 19;
    return isPriority ? (
      <Chip
        icon={<Warning />}
        label="PRIORITY"
        size="small"
        color="error"
        sx={{ fontWeight: 600 }}
      />
    ) : null;
  };

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '80vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  const waitingPatients = patients.filter(p => p.status === PatientStatus.WAITING);
  const registeredPatients = patients.filter(p => p.status === PatientStatus.REGISTERED);
  const inConsultation = patients.filter(p => p.status === PatientStatus.IN_CONSULTATION);

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Box>
          <Typography variant="h4" gutterBottom fontWeight={600}>
            Patient Queue
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Manage patient vitals and triage
          </Typography>
        </Box>
        <Button
          variant="outlined"
          startIcon={<Refresh />}
          onClick={fetchQueue}
          disabled={isLoading}
        >
          Refresh
        </Button>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {/* Statistics Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Registered
              </Typography>
              <Typography variant="h3" fontWeight={700}>
                {registeredPatients.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Waiting
              </Typography>
              <Typography variant="h3" fontWeight={700} color="warning.main">
                {waitingPatients.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                In Consultation
              </Typography>
              <Typography variant="h3" fontWeight={700} color="success.main">
                {inConsultation.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Total Queue
              </Typography>
              <Typography variant="h3" fontWeight={700} color="primary.main">
                {patients.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Patient Queue Table */}
      <Paper elevation={3}>
        <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
          <Typography variant="h6" fontWeight={600}>
            Patient List
          </Typography>
        </Box>

        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell><strong>Token</strong></TableCell>
                <TableCell><strong>Name</strong></TableCell>
                <TableCell><strong>Contact</strong></TableCell>
                <TableCell><strong>Status</strong></TableCell>
                <TableCell><strong>Symptoms</strong></TableCell>
                <TableCell><strong>Registered</strong></TableCell>
                <TableCell align="center"><strong>Actions</strong></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {patients.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} align="center">
                    <Box sx={{ py: 4 }}>
                      <CheckCircle sx={{ fontSize: 60, color: 'success.main', mb: 2 }} />
                      <Typography variant="h6" color="text.secondary">
                        No patients in queue
                      </Typography>
                    </Box>
                  </TableCell>
                </TableRow>
              ) : (
                patients.map((patient) => (
                  <TableRow key={patient.id} hover>
                    <TableCell>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Typography variant="h6" fontWeight={700}>
                          {patient.token_number || '-'}
                        </Typography>
                        {getPriorityBadge(patient.token_number)}
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Typography fontWeight={600}>{patient.name}</Typography>
                      <Typography variant="caption" color="text.secondary">
                        ID: {patient.id}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      {patient.phone && (
                        <Typography variant="body2">{patient.phone}</Typography>
                      )}
                      {patient.email && (
                        <Typography variant="caption" color="text.secondary">
                          {patient.email}
                        </Typography>
                      )}
                    </TableCell>
                    <TableCell>{getStatusChip(patient.status)}</TableCell>
                    <TableCell>
                      <Typography
                        variant="body2"
                        sx={{
                          maxWidth: 200,
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap',
                        }}
                      >
                        {patient.symptoms || '-'}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {new Date(patient.registered_at).toLocaleTimeString()}
                      </Typography>
                    </TableCell>
                    <TableCell align="center">
                      <Tooltip title="View Details">
                        <IconButton
                          size="small"
                          color="primary"
                          onClick={() => handleViewDetails(patient.id)}
                        >
                          <Visibility />
                        </IconButton>
                      </Tooltip>
                      <Tooltip title="Record Vitals">
                        <IconButton
                          size="small"
                          color="secondary"
                          onClick={() => handleRecordVitals(patient.id)}
                        >
                          <Edit />
                        </IconButton>
                      </Tooltip>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>

      {/* Auto-refresh Notice */}
      <Alert severity="info" sx={{ mt: 3 }}>
        Queue automatically refreshes every 30 seconds
      </Alert>
    </Container>
  );
};

export default NurseQueuePage;

// Made with Bob
