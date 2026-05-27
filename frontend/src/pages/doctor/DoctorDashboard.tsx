import { Routes, Route, Navigate } from 'react-router-dom';
import { Box, AppBar, Toolbar, Typography, Button } from '@mui/material';
import { Logout, LocalHospital } from '@mui/icons-material';
import { useAuthStore } from '../../store/authStore';
import { showSuccess } from '../../store/notificationStore';
import DoctorQueuePage from './DoctorQueuePage';
import DoctorConsultationPage from './DoctorConsultationPage';

const DoctorDashboard = () => {
  const { user, logout } = useAuthStore();

  const handleLogout = async () => {
    await logout();
    showSuccess('Logged out successfully');
  };

  return (
    <Box sx={{ minHeight: '100vh', bgcolor: 'background.default' }}>
      {/* App Bar */}
      <AppBar position="static">
        <Toolbar>
          <LocalHospital sx={{ mr: 2 }} />
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Aastha Hospitals - Doctor Dashboard
          </Typography>
          <Typography variant="body2" sx={{ mr: 2 }}>
            Dr. {user?.name}
          </Typography>
          <Button color="inherit" startIcon={<Logout />} onClick={handleLogout}>
            Logout
          </Button>
        </Toolbar>
      </AppBar>

      {/* Main Content */}
      <Routes>
        <Route path="/" element={<DoctorQueuePage />} />
        <Route path="/consultation/:patientId" element={<DoctorConsultationPage />} />
        <Route path="*" element={<Navigate to="/doctor" replace />} />
      </Routes>
    </Box>
  );
};

export default DoctorDashboard;

// Made with Bob
