import { Alert, Snackbar, Stack } from '@mui/material';
import { useNotificationStore } from '../../store/notificationStore';

const NotificationContainer = () => {
  const { notifications, removeNotification } = useNotificationStore();

  return (
    <Stack spacing={1} sx={{ position: 'fixed', top: 16, right: 16, zIndex: 9999 }}>
      {notifications.map((notification) => (
        <Snackbar
          key={notification.id}
          open={true}
          autoHideDuration={notification.duration}
          onClose={() => removeNotification(notification.id)}
          anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
        >
          <Alert
            onClose={() => removeNotification(notification.id)}
            severity={notification.type}
            variant="filled"
            sx={{ minWidth: 300 }}
          >
            {notification.message}
          </Alert>
        </Snackbar>
      ))}
    </Stack>
  );
};

export default NotificationContainer;

// Made with Bob
