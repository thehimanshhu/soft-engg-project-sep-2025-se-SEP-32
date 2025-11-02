import { defineStore } from 'pinia';
import { useApplicationStore } from './applicationStore';

export const useAuthStore = defineStore('authStore', {
  state: () => ({
    isLoggedIn: JSON.parse(localStorage.getItem('auth_isLoggedIn')) || false,
    hasProfile: JSON.parse(localStorage.getItem('auth_hasProfile')) || false,
    role: localStorage.getItem('auth_role') || 'Applicant',
    user: JSON.parse(localStorage.getItem('auth_user')) || {
      name: '',
      email: '',
      phone: '',
      experience: 0,
      skills: '',
      summary: '',
    },
  }),
  getters: {
    userInitials: (state) => {
      if (state.user.name) {
        return state.user.name
          .split(' ')
          .map((n) => n[0])
          .join('')
          .toUpperCase();
      }
      return 'U';
    },
    isSupport: (state) => state.role === 'Support',
    isHR: (state) => state.role === 'HR',
  },
  actions: {
    login(user, role = 'Applicant') {
      this.isLoggedIn = true;
      this.role = role;
      this.user = { ...this.user, ...user };
      localStorage.setItem('auth_isLoggedIn', 'true');
      localStorage.setItem('auth_role', role);
      localStorage.setItem('auth_user', JSON.stringify(this.user));
    },
    setProfile(profile) {
      this.hasProfile = true;
      this.user = { ...this.user, ...profile };
      localStorage.setItem('auth_hasProfile', 'true');
      localStorage.setItem('auth_user', JSON.stringify(this.user));
    },
    setRole(role) {
      this.role = role;
      localStorage.setItem('auth_role', role);
    },
    logout() {
      this.isLoggedIn = false;
      this.hasProfile = false;
      this.role = 'Applicant';
      this.user = {
        name: '',
        email: '',
        phone: '',
        experience: 0,
        skills: '',
        summary: '',
      };
      localStorage.clear();
      const appStore = useApplicationStore();
      appStore.applications = [];
    },
  },
});
