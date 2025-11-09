import { defineStore } from 'pinia';
import { useApplicationStore } from './applicationStore';
import AuthService from "../Services/authService";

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
    async login(user, role = 'Applicant') {
      const credentials = {
      email: user?.email,
      password: user?.password,
    };
      const result =  await AuthService.login(credentials);
      if (result.success && result.data.token) {
        console.log(result.data)
        this.isLoggedIn = true;
        this.role = role;
        this.role = result.data.user.roles[0].toUpperCase();
        this.user = { ...this.user, ...user };
        localStorage.setItem('auth_isLoggedIn', 'true');
        localStorage.setItem('auth_role', result.data.user.roles[0].toUpperCase());
        localStorage.setItem('auth_user', JSON.stringify(result.data.user));
      }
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
