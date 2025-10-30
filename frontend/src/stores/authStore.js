import { defineStore } from 'pinia';

export const useAuthStore = defineStore('authStore', {
  state: () => ({
    isLoggedIn: false,
    user: {
      name: '',
      email: '',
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
      this.user = { ...user };
    },
    logout() {
      this.isLoggedIn = false;
      this.user = { name: '', email: '' };
    },
  },
});
