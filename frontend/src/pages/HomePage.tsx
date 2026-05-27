import { Box, Button, Container, Typography, Paper, Grid } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { LocalHospital, PersonAdd, Login } from '@mui/icons-material';
import { useAuthStore } from '../store/authStore';

const HomePage = () => {
  const navigate = useNavigate();
  const { isAuthenticated, user } = useAuthStore();

  const handleRegisterPatient = () => {
    navigate('/patient/register');
  };

  const handleLogin = () => {
    navigate('/login');
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        py: 4,
      }}
    >
      <Container maxWidth="lg">
        <Paper
          elevation={8}
          sx={{
            p: { xs: 3, md: 6 },
            borderRadius: 4,
            textAlign: 'center',
          }}
        >
          {/* Hospital Logo and Branding */}
          <Box sx={{ mb: 4 }}>
            <LocalHospital
              sx={{
                fontSize: 80,
                color: 'primary.main',
                mb: 2,
              }}
            />
            <Typography
              variant="h2"
              component="h1"
              gutterBottom
              sx={{
                fontWeight: 700,
                color: 'primary.main',
                mb: 1,
              }}
            >
              Aastha Hospitals
            </Typography>
            <Typography
              variant="h5"
              color="text.secondary"
              sx={{
                fontStyle: 'italic',
                mb: 4,
              }}
            >
              "Caring for Life, Healing with Heart"
            </Typography>
          </Box>

          {/* Welcome Message */}
          <Typography variant="h6" color="text.secondary" paragraph sx={{ mb: 4 }}>
            Welcome to our advanced Outpatient Registration System with AI-powered triage.
            <br />
            Experience seamless healthcare services with real-time queue management.
          </Typography>

          {/* Action Buttons */}
          <Grid container spacing={3} justifyContent="center" sx={{ mb: 4 }}>
            <Grid item xs={12} sm={6} md={4}>
              <Button
                variant="contained"
                size="large"
                fullWidth
                startIcon={<PersonAdd />}
                onClick={handleRegisterPatient}
                sx={{
                  py: 2,
                  fontSize: '1.1rem',
                  fontWeight: 600,
                  boxShadow: 3,
                  '&:hover': {
                    boxShadow: 6,
                  },
                }}
              >
                Register for Consultation
              </Button>
            </Grid>

            {!isAuthenticated && (
              <Grid item xs={12} sm={6} md={4}>
                <Button
                  variant="outlined"
                  size="large"
                  fullWidth
                  startIcon={<Login />}
                  onClick={handleLogin}
                  sx={{
                    py: 2,
                    fontSize: '1.1rem',
                    fontWeight: 600,
                    borderWidth: 2,
                    '&:hover': {
                      borderWidth: 2,
                    },
                  }}
                >
                  Staff Login
                </Button>
              </Grid>
            )}
          </Grid>

          {/* Features */}
          <Box sx={{ mt: 6 }}>
            <Typography variant="h6" gutterBottom sx={{ mb: 3, fontWeight: 600 }}>
              Our Services
            </Typography>
            <Grid container spacing={3}>
              <Grid item xs={12} md={4}>
                <Paper
                  elevation={2}
                  sx={{
                    p: 3,
                    height: '100%',
                    borderRadius: 2,
                    transition: 'transform 0.2s',
                    '&:hover': {
                      transform: 'translateY(-4px)',
                      boxShadow: 4,
                    },
                  }}
                >
                  <Typography variant="h6" color="primary" gutterBottom>
                    🤖 AI-Powered Triage
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Advanced AI analyzes your vitals to prioritize emergency cases and ensure
                    timely care.
                  </Typography>
                </Paper>
              </Grid>

              <Grid item xs={12} md={4}>
                <Paper
                  elevation={2}
                  sx={{
                    p: 3,
                    height: '100%',
                    borderRadius: 2,
                    transition: 'transform 0.2s',
                    '&:hover': {
                      transform: 'translateY(-4px)',
                      boxShadow: 4,
                    },
                  }}
                >
                  <Typography variant="h6" color="primary" gutterBottom>
                    ⏱️ Real-Time Queue
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Track your position in the queue and estimated wait time in real-time through
                    our dashboard.
                  </Typography>
                </Paper>
              </Grid>

              <Grid item xs={12} md={4}>
                <Paper
                  elevation={2}
                  sx={{
                    p: 3,
                    height: '100%',
                    borderRadius: 2,
                    transition: 'transform 0.2s',
                    '&:hover': {
                      transform: 'translateY(-4px)',
                      boxShadow: 4,
                    },
                  }}
                >
                  <Typography variant="h6" color="primary" gutterBottom>
                    📋 Digital Prescriptions
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Receive digital prescriptions instantly with the option to download and print
                    for your records.
                  </Typography>
                </Paper>
              </Grid>
            </Grid>
          </Box>

          {/* Contact Information */}
          <Box sx={{ mt: 6, pt: 4, borderTop: 1, borderColor: 'divider' }}>
            <Typography variant="body2" color="text.secondary">
              Emergency Contact: +91-1800-XXX-XXXX | Email: info@aasthahospitals.com
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
              Address: 123 Healthcare Avenue, Medical District, City - 123456
            </Typography>
          </Box>
        </Paper>
      </Container>
    </Box>
  );
};

export default HomePage;

// Made with Bob
