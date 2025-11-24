import { defineStore } from 'pinia';

export const useLoadingStore = defineStore('loading', {
  state: () => ({
    isLoading: false,
    message: 'Loading...',
  }),

  actions: {
    setLoading(value, message = 'Loading...') {
      this.isLoading = value;
      this.message = message;
    },
    startLoading(message = 'Loading...') {
      this.isLoading = true;
      this.message = message;
    },
    stopLoading() {
      this.isLoading = false;
    },
  },
});
