import { defineStore } from 'pinia';

export const useAuthStore = defineStore('authStore', {
  state: () => ({
    isLoggedIn: false,
    hasProfile: false,
    user: {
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
        return state.user.name.split(' ').map(n => n[0]).join('').toUpperCase();
      }
      return 'U';
    },
  },
  actions: {
    login(user) {
      this.isLoggedIn = true;
      this.user = { ...this.user, ...user };
    },
    setProfile(profile) {
      this.hasProfile = true;
      this.user = { ...this.user, ...profile };
    },
    logout() {
      this.isLoggedIn = false;
      this.hasProfile = false;
      this.user = {
        name: '',
        email: '',
        phone: '',
        experience: 0,
        skills: '',
        summary: '',
      };
    },
  },
});
