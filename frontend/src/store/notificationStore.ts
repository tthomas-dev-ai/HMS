import { create } from 'zustand';
import { Notification, NotificationType } from '../types';

interface NotificationState {
  notifications: Notification[];
  
  // Actions
  addNotification: (type: NotificationType, message: string, duration?: number) => void;
  removeNotification: (id: string) => void;
  clearAll: () => void;
}

export const useNotificationStore = create<NotificationState>((set) => ({
  notifications: [],

  addNotification: (type: NotificationType, message: string, duration: number = 5000) => {
    const id = `${Date.now()}-${Math.random()}`;
    const notification: Notification = {
      id,
      type,
      message,
      duration,
    };

    set((state) => ({
      notifications: [...state.notifications, notification],
    }));

    // Auto-remove after duration
    if (duration > 0) {
      setTimeout(() => {
        set((state) => ({
          notifications: state.notifications.filter((n) => n.id !== id),
        }));
      }, duration);
    }
  },

  removeNotification: (id: string) => {
    set((state) => ({
      notifications: state.notifications.filter((n) => n.id !== id),
    }));
  },

  clearAll: () => {
    set({ notifications: [] });
  },
}));

// Helper functions for common notification types
export const showSuccess = (message: string, duration?: number) => {
  useNotificationStore.getState().addNotification('success', message, duration);
};

export const showError = (message: string, duration?: number) => {
  useNotificationStore.getState().addNotification('error', message, duration);
};

export const showWarning = (message: string, duration?: number) => {
  useNotificationStore.getState().addNotification('warning', message, duration);
};

export const showInfo = (message: string, duration?: number) => {
  useNotificationStore.getState().addNotification('info', message, duration);
};

// Made with Bob
