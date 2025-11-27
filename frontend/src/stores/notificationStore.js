import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import notificationsData from '../assets/notifications.json';
import { useAuthStore } from './authStore';

export const useNotificationStore = defineStore('notification', () => {
  const notifications = ref([...notificationsData]);
  const dropdownOpen = ref(false);

  const authStore = useAuthStore();

  const getRoleType = () => {
    if (authStore.isHR) return 'hr';
    if (authStore.isSupport) return 'support';
    return 'candidate';
  };

  const filteredNotifications = computed(() => {
    const roleType = getRoleType();
    return notifications.value.filter((notif) =>
      notif.userType.includes(roleType)
    );
  });

  const unreadCount = computed(() => {
    return filteredNotifications.value.filter((n) => !n.read).length;
  });

  const recentNotifications = computed(() => {
    return filteredNotifications.value.slice(0, 5);
  });

  const markAsRead = (id) => {
    const notif = notifications.value.find((n) => n.id === id);
    if (notif) {
      notif.read = true;
    }
  };

  const markAllAsRead = () => {
    filteredNotifications.value.forEach((notif) => {
      notif.read = true;
    });
  };

  const deleteNotification = (id) => {
    const index = notifications.value.findIndex((n) => n.id === id);
    if (index > -1) {
      notifications.value.splice(index, 1);
    }
  };

  const toggleDropdown = () => {
    dropdownOpen.value = !dropdownOpen.value;
  };

  const closeDropdown = () => {
    dropdownOpen.value = false;
  };

  return {
    notifications,
    filteredNotifications,
    unreadCount,
    recentNotifications,
    dropdownOpen,
    markAsRead,
    markAllAsRead,
    deleteNotification,
    toggleDropdown,
    closeDropdown,
  };
});
