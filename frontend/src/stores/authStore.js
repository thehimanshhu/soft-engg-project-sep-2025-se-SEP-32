import { defineStore } from 'pinia';
import { useApplicationStore } from './applicationStore';
import authService from '@/services/authService';

export const useAuthStore = defineStore('authStore', {
  state: () => ({
    isLoggedIn: JSON.parse(localStorage.getItem('auth_isLoggedIn')) || false,
    hasProfile: JSON.parse(localStorage.getItem('auth_hasProfile')) || false,
    user: JSON.parse(localStorage.getItem('auth_user')) || {
      id: null,
      name: '',
      email: '',
      phone: '',
      experience: 0,
      skills: '',
      summary: '',
      roles: [],
    },
    loading: false,
    error: null,
    profileCache: JSON.parse(localStorage.getItem('auth_profileCache')) || {},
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
    currentRole: (state) => state.user.roles?.[0]?.toLowerCase() || 'applicant',
    isSupport: (state) => (state.user.roles?.[0]?.toLowerCase() || 'applicant') === 'support',
    isHR: (state) => (state.user.roles?.[0]?.toLowerCase() || 'applicant') === 'hr',
    isApplicant: (state) => (state.user.roles?.[0]?.toLowerCase() || 'applicant') === 'applicant',
  },
  actions: {
    async loginWithCredentials(email, password) {
      this.loading = true;
      this.error = null;
      try {
        const response = await authService.login(email, password);
        this.isLoggedIn = true;
        this.user = response.user;
        // Persist to localStorage
        localStorage.setItem('auth_isLoggedIn', 'true');
        localStorage.setItem('auth_user', JSON.stringify(response.user));
        localStorage.setItem('auth_token', response.token);
        return response;
      } catch (err) {
        this.error = err.message;
        throw err;
      } finally {
        this.loading = false;
      }
    },

    async registerUser(name, email, password, role) {
      this.loading = true;
      this.error = null;
      try {
        const response = await authService.register(name, email, password, role.toLowerCase());
        return response;
      } catch (err) {
        this.error = err.message;
        throw err;
      } finally {
        this.loading = false;
      }
    },

    setProfile(profile) {
      this.hasProfile = true;
      this.user = { ...this.user, ...profile };
      localStorage.setItem('auth_hasProfile', 'true');
      localStorage.setItem('auth_user', JSON.stringify(this.user));
    },

    setGoogleAuthData(user, token) {
      this.isLoggedIn = true;
      this.user = user;
      localStorage.setItem('auth_isLoggedIn', 'true');
      localStorage.setItem('auth_user', JSON.stringify(user));
      localStorage.setItem('auth_token', token);
    },

    cacheProfile(hash, profile) {
      this.profileCache[hash] = profile;
      localStorage.setItem('auth_profileCache', JSON.stringify(this.profileCache));
    },
    getCachedProfile(hash) {
      return this.profileCache[hash] || null;
    },
    clearProfileCache() {
      this.profileCache = {};
      localStorage.removeItem('auth_profileCache');
    },

    logout() {
      this.isLoggedIn = false;
      this.hasProfile = false;
      this.user = {
        id: null,
        name: '',
        email: '',
        phone: '',
        experience: 0,
        skills: '',
        summary: '',
        roles: [],
      };
      this.error = null;
      // Clear localStorage
      localStorage.removeItem('auth_isLoggedIn');
      localStorage.removeItem('auth_user');
      localStorage.removeItem('auth_token');
      // Clear profile cache
      this.clearProfileCache();
      // Clear applications
      const appStore = useApplicationStore();
      appStore.applications = [];
    },
  },
});