import { defineStore } from 'pinia';
import { useApplicationStore } from './applicationStore';
import authService from '@/services/authService';
import apiClient from '@/services/api';

// Factory functions for default states
const createDefaultUser = () => ({
  id: null,
  name: '',
  email: '',
  roles: [],
});

const createDefaultProfile = () => ({
  personal_info: null,
  education: null,
  skills: null,
  professional_experience: null,
  projects: null,
  achievements: null,
  professional_summary: null,
  resume_storage_path: null,
});

export const useAuthStore = defineStore('authStore', {
  state: () => ({
    isLoggedIn: JSON.parse(localStorage.getItem('auth_isLoggedIn')) || false,
    user: JSON.parse(localStorage.getItem('auth_user')) || createDefaultUser(),
    hasProfile: JSON.parse(localStorage.getItem('auth_hasProfile')) || false,
    profile: JSON.parse(localStorage.getItem('auth_profile')) || createDefaultProfile(),

    profileMetadata: {
      saved: JSON.parse(localStorage.getItem('auth_hasProfile')) || false,
      lastSyncedAt: localStorage.getItem('auth_profileSyncedAt') || null,
    },

    extractedDataCache: (() => {
      const cached = localStorage.getItem('auth_extractedDataCache');
      if (cached) {
        try {
          return JSON.parse(cached);
        } catch (e) {
          return { formData: null, structuredData: null };
        }
      }
      return { formData: null, structuredData: null };
    })(),

    loading: false,
    error: null,
  }),

  getters: {
    userInitials: (state) => {
      if (state.user.name) {
        return state.user
          .name.split(' ')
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
    // Helpers
    _persistAuth(user, token) {
      localStorage.setItem('auth_isLoggedIn', 'true');
      localStorage.setItem('auth_user', JSON.stringify(user));
      if (token) localStorage.setItem('auth_token', token);
    },

    _persistProfile() {
      localStorage.setItem('auth_hasProfile', 'true');
      localStorage.setItem('auth_profile', JSON.stringify(this.profile));
      localStorage.setItem('auth_profileSyncedAt', this.profileMetadata.lastSyncedAt);
    },

    _clearAllData() {
      localStorage.removeItem('auth_isLoggedIn');
      localStorage.removeItem('auth_user');
      localStorage.removeItem('auth_token');
      localStorage.removeItem('auth_hasProfile');
      localStorage.removeItem('auth_profile');
      localStorage.removeItem('auth_profileSyncedAt');
      localStorage.removeItem('auth_extractedDataCache');
    },

    // Auth Actions
    async loginWithCredentials(email, password) {
      this.loading = true;
      this.error = null;
      try {
        const response = await authService.login(email, password);
        this.isLoggedIn = true;
        this.user = response.user;
        this._persistAuth(response.user, response.token);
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

    setGoogleAuthData(user, token) {
      this.isLoggedIn = true;
      this.user = user;
      this._persistAuth(user, token);
    },

    logout() {
      this.isLoggedIn = false;
      this.user = createDefaultUser();
      this.hasProfile = false;
      this.profile = createDefaultProfile();
      this.profileMetadata = { saved: false, lastSyncedAt: null };
      this.extractedDataCache = { formData: null, structuredData: null };
      this.error = null;
      this._clearAllData();

      const appStore = useApplicationStore();
      appStore.applications = [];
    },

    // Profile Actions
    setExtractedData(formData, structuredData) {
      this.extractedDataCache = { formData, structuredData };
      localStorage.setItem('auth_extractedDataCache', JSON.stringify({ formData, structuredData }));
    },

    clearExtractedData() {
      this.extractedDataCache = { formData: null, structuredData: null };
      localStorage.removeItem('auth_extractedDataCache');
    },

    commitProfile(structuredData) {
      this.profile = structuredData;
      this.hasProfile = true;
      this.profileMetadata.saved = true;
      this.profileMetadata.lastSyncedAt = new Date().toISOString();
      this._persistProfile();
      this.clearExtractedData();
    },

    async fetchProfile(userId) {
      if (!userId) return;

      this.loading = true;
      this.error = null;
      try {
        const profile = await this.cachedFetch(
          `user-profile-${userId}`,
          async () => {
            const response = await apiClient.get(`/api/profile/${userId}`);
            return response.data.profile;
          }
        );
        if (profile) {
          this.profile = profile;
          this.hasProfile = true;
          this.profileMetadata.saved = true;
          this.profileMetadata.lastSyncedAt = new Date().toISOString();
          this._persistProfile();
        }
      } catch (err) {
        if (err.response?.status === 404) {
          this.hasProfile = false;
        } else {
          this.error = err.message;
        }
      } finally {
        this.loading = false;
      }
    },
  },
});
