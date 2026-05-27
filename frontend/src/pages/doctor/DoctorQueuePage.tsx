import { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Typography,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Button,
  CircularProgress,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { useNotificationStore } from '../../store/notificationStore';

interface QueuePatient {
  id: number;
  token_number: number;
  patient_name: string;
  status: string;
  symptoms: string;
  severity?: string;
  waiting_time: string;
}

const DoctorQueuePage = () => {
  const [patients, setPatients] = useState<QueuePatient[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  const { showNotification } = useNotificationStore();

  useEffect(() => {
    fetchQueue();
    // Refresh every 30 seconds
    const interval = setInterval(fetchQueue, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchQueue = async () => {
    try {
      // TODO: Replace with actual API call
      // const response = await appointmentsApi.getDoctorQueue();
      // setPatients(response.data);
      
      // Mock data for now
      setPatients([
        {
          id: 1,
          token_number: 5,
          patient_name: 'John Doe',
          status: 'WAITING',
          symptoms: 'Fever and cough',
          severity: 'NORMAL',
          waiting_time: '15 mins',
        },
      ]);
    } catch (error) {
      showNotification('Failed to load queue', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleStartConsultation = (patientId: number) => {
    navigate(`/doctor/consultation/${patientId}`);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'WAITING':
        return 'warning';
      case 'IN_CONSULTATION':
        return 'info';
      case 'COMPLETED':
        return 'success';
      default:
        return 'default';
    }
  };

  const getSeverityColor = (severity?: string) => {
    switch (severity) {
      case 'SEVERE':
        return 'error';
      case 'NORMAL':
        return 'success';
      default:
        return 'default';
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" gutterBottom>
        Patient Queue
      </Typography>

      <Paper sx={{ mt: 3 }}>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Token</TableCell>
                <TableCell>Patient Name</TableCell>
                <TableCell>Symptoms</TableCell>
                <TableCell>Severity</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Waiting Time</TableCell>
                <TableCell>Action</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {patients.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} align="center">
                    <Typography variant="body2" color="text.secondary" sx={{ py: 3 }}>
                      No patients in queue
                    </Typography>
                  </TableCell>
                </TableRow>
              ) : (
                patients.map((patient) => (
                  <TableRow key={patient.id}>
                    <TableCell>
                      <Chip label={`#${patient.token_number}`} color="primary" size="small" />
                    </TableCell>
                    <TableCell>{patient.patient_name}</TableCell>
                    <TableCell>{patient.symptoms}</TableCell>
                    <TableCell>
                      {patient.severity && (
                        <Chip
                          label={patient.severity}
                          color={getSeverityColor(patient.severity)}
                          size="small"
                        />
                      )}
                    </TableCell>
                    <TableCell>
                      <Chip
                        label={patient.status}
                        color={getStatusColor(patient.status)}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>{patient.waiting_time}</TableCell>
                    <TableCell>
                      <Button
                        variant="contained"
                        size="small"
                        onClick={() => handleStartConsultation(patient.id)}
                        disabled={patient.status !== 'WAITING'}
                      >
                        Start Consultation
                      </Button>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>
    </Container>
  );
};

export default DoctorQueuePage;

// Made with Bob
