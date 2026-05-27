import { Routes, Route, Navigate } from 'react-router-dom';
import { Box, AppBar, Toolbar, Typography, Button } from '@mui/material';
import { Logout, LocalHospital } from '@mui/icons-material';
import { useAuthStore } from '../../store/authStore';
import { showSuccess } from '../../store/notificationStore';
import NurseQueuePage from './NurseQueuePage';
import NurseVitalsPage from './NurseVitalsPage';
import NurseTriagePage from './NurseTriagePage';

const NurseDashboard = () => {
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
            Aastha Hospitals - Nurse Dashboard
          </Typography>
          <Typography variant="body2" sx={{ mr: 2 }}>
            {user?.name}
          </Typography>
          <Button color="inherit" startIcon={<Logout />} onClick={handleLogout}>
            Logout
          </Button>
        </Toolbar>
      </AppBar>

      {/* Main Content */}
      <Routes>
        <Route path="/" element={<NurseQueuePage />} />
        <Route path="/vitals/:patientId" element={<NurseVitalsPage />} />
        <Route path="/triage/:patientId" element={<NurseTriagePage />} />
        <Route path="*" element={<Navigate to="/nurse" replace />} />
      </Routes>
    </Box>
  );
};

export default NurseDashboard;

// Made with Bob
