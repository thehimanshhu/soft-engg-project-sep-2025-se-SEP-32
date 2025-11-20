<template>
  <div
    class="bg-background-light dark:bg-background-dark min-h-screen grid place-items-center px-4 py-16"
  >
    <div class="w-full max-w-md text-center">
      <div class="space-y-4">
        <svg
          class="animate-spin h-12 w-12 text-primary mx-auto"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle
            class="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            stroke-width="4"
          ></circle>
          <path
            class="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          ></path>
        </svg>
        <p class="text-body">Completing sign in...</p>
      </div>
    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import { toast } from 'vue-sonner';

export default {
  name: 'AuthCallbackView',
  async mounted() {
    try {
      const params = new URLSearchParams(window.location.search);
      const token = params.get('token');
      
      if (!token) {
        throw new Error('No callback token provided');
      }

      const backendUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000';
      const response = await fetch(`${backendUrl}/auth/google/callback?token=${token}`);
      
      if (!response.ok) {
        throw new Error('Failed to retrieve auth data');
      }

      const authData = await response.json();
      const authStore = useAuthStore();

      // Update auth store with Google OAuth data
      authStore.setGoogleAuthData(authData.user, authData.token);

      // Redirect based on role
      const role = authData.user.roles?.[0];
      if (role === 'Support') {
        this.$router.push('/support-dashboard');
      } else if (role === 'HR') {
        this.$router.push('/jobs');
      } else {
        this.$router.push('/home');
      }
    } catch (error) {
      toast.error(error.message || 'Google sign in failed');
      this.$router.push('/login');
    }
  },
};
</script>
