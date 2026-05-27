import { createTheme } from '@mui/material/styles';

// Hospital brand colors
const PRIMARY_COLOR = '#1976d2'; // Professional blue
const SECONDARY_COLOR = '#dc004e'; // Emergency red
const SUCCESS_COLOR = '#2e7d32'; // Healthy green
const WARNING_COLOR = '#ed6c02'; // Warning orange
const ERROR_COLOR = '#d32f2f'; // Error red
const INFO_COLOR = '#0288d1'; // Info blue

export const muiTheme = createTheme({
  palette: {
    primary: {
      main: PRIMARY_COLOR,
      light: '#4791db',
      dark: '#115293',
      contrastText: '#ffffff',
    },
    secondary: {
      main: SECONDARY_COLOR,
      light: '#e33371',
      dark: '#9a0036',
      contrastText: '#ffffff',
    },
    success: {
      main: SUCCESS_COLOR,
      light: '#4caf50',
      dark: '#1b5e20',
      contrastText: '#ffffff',
    },
    warning: {
      main: WARNING_COLOR,
      light: '#ff9800',
      dark: '#e65100',
      contrastText: '#ffffff',
    },
    error: {
      main: ERROR_COLOR,
      light: '#ef5350',
      dark: '#c62828',
      contrastText: '#ffffff',
    },
    info: {
      main: INFO_COLOR,
      light: '#03a9f4',
      dark: '#01579b',
      contrastText: '#ffffff',
    },
    background: {
      default: '#f5f5f5',
      paper: '#ffffff',
    },
    text: {
      primary: '#212121',
      secondary: '#757575',
      disabled: '#bdbdbd',
    },
  },
  typography: {
    fontFamily: [
      'Roboto',
      'IBM Plex Sans',
      '-apple-system',
      'BlinkMacSystemFont',
      '"Segoe UI"',
      'Arial',
      'sans-serif',
    ].join(','),
    h1: {
      fontSize: '2.5rem',
      fontWeight: 500,
      lineHeight: 1.2,
    },
    h2: {
      fontSize: '2rem',
      fontWeight: 500,
      lineHeight: 1.3,
    },
    h3: {
      fontSize: '1.75rem',
      fontWeight: 500,
      lineHeight: 1.4,
    },
    h4: {
      fontSize: '1.5rem',
      fontWeight: 500,
      lineHeight: 1.4,
    },
    h5: {
      fontSize: '1.25rem',
      fontWeight: 500,
      lineHeight: 1.5,
    },
    h6: {
      fontSize: '1rem',
      fontWeight: 500,
      lineHeight: 1.6,
    },
    body1: {
      fontSize: '1rem',
      lineHeight: 1.5,
    },
    body2: {
      fontSize: '0.875rem',
      lineHeight: 1.43,
    },
    button: {
      textTransform: 'none',
      fontWeight: 500,
    },
  },
  shape: {
    borderRadius: 8,
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          padding: '8px 16px',
          fontSize: '0.875rem',
          fontWeight: 500,
        },
        contained: {
          boxShadow: 'none',
          '&:hover': {
            boxShadow: '0px 2px 4px rgba(0, 0, 0, 0.1)',
          },
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          boxShadow: '0px 2px 8px rgba(0, 0, 0, 0.08)',
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          borderRadius: 8,
        },
        elevation1: {
          boxShadow: '0px 2px 4px rgba(0, 0, 0, 0.08)',
        },
        elevation2: {
          boxShadow: '0px 4px 8px rgba(0, 0, 0, 0.12)',
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            borderRadius: 8,
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 16,
          fontWeight: 500,
        },
      },
    },
    MuiAlert: {
      styleOverrides: {
        root: {
          borderRadius: 8,
        },
        standardSuccess: {
          backgroundColor: '#e8f5e9',
          color: '#2e7d32',
        },
        standardError: {
          backgroundColor: '#ffebee',
          color: '#c62828',
        },
        standardWarning: {
          backgroundColor: '#fff3e0',
          color: '#e65100',
        },
        standardInfo: {
          backgroundColor: '#e3f2fd',
          color: '#01579b',
        },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        root: {
          boxShadow: '0px 2px 4px rgba(0, 0, 0, 0.08)',
        },
      },
    },
    MuiTableCell: {
      styleOverrides: {
        head: {
          fontWeight: 600,
          backgroundColor: '#f5f5f5',
        },
      },
    },
  },
});

// Custom status colors for patient flow
export const statusColors = {
  REGISTERED: '#9e9e9e',
  BOOKED: '#2196f3',
  WAITING: '#ff9800',
  IN_CONSULTATION: '#4caf50',
  COMPLETED: '#8bc34a',
  CANCELLED: '#f44336',
};

// Severity colors for triage
export const severityColors = {
  SEVERE: '#d32f2f',
  NORMAL: '#4caf50',
  UNKNOWN: '#9e9e9e',
};

// Role colors
export const roleColors = {
  ADMIN: '#9c27b0',
  DOCTOR: '#1976d2',
  NURSE: '#00897b',
  STAFF: '#5e35b1',
  PATIENT: '#757575',
};

// Made with Bob
