<template>
  <div
    class="bg-background-light dark:bg-background-dark min-h-screen grid place-items-center px-4 py-16"
  >
    <div class="w-full max-w-md space-y-8">
      <!-- Logo -->
      <div class="flex justify-center">
        <router-link to="/" class="block">
          <svg
            class="w-12 h-12"
            viewBox="0 0 1000 1000"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
          >
            <path
              fill="#2563EB"
              fill-rule="evenodd"
              d="M68.692 334.16c-91.59 91.589-91.59 240.085 0 331.674L334.16 931.302c91.589 91.588 240.085 91.588 331.674-.001l265.468-265.467c91.588-91.59 91.588-240.085-.001-331.674L665.834 68.692c-91.59-91.59-240.085-91.59-331.674 0L68.692 334.16Zm431.302 330.06c90.694 0 164.216-73.522 164.216-164.216s-73.522-164.216-164.216-164.216-164.216 73.522-164.216 164.216S409.3 664.22 499.994 664.22Z"
              clip-rule="evenodd"
            />
          </svg>
        </router-link>
      </div>

      <!-- Header -->
      <div class="text-center">
        <h2 class="heading-1">Welcome back</h2>
        <p class="mt-2 text-sm text-body">
          or
          <router-link to="/register" class="font-medium link hover:underline">
            create a new account
          </router-link>
        </p>
      </div>

      <!-- Login Form -->
      <form @submit.prevent="handleLogin" class="space-y-5">
        <div>
          <input
            v-model="email"
            type="email"
            placeholder="Email address"
            required
            class="input w-full"
          />
        </div>
        <div class="relative">
          <input
            v-model="password"
            :type="showPassword ? 'text' : 'password'"
            placeholder="Password"
            required
            class="input w-full pr-10"
          />
          <button
            @click="showPassword = !showPassword"
            type="button"
            class="absolute inset-y-0 right-0 pr-3 flex items-center text-gray-400 hover:text-gray-600"
          >
            <IconEyeOff v-if="showPassword" class="h-5 w-5" />
            <IconEye v-else class="h-5 w-5" />
          </button>
        </div>
        <div>
          <RoleSelector v-model="selectedRole" />
        </div>

        <!-- Forgot Password -->
        <!-- <div class="flex justify-end">
          <router-link
            to="/forgot-password"
            class="text-sm text-primary hover:underline"
          >
            Forgot your password?
          </router-link>
        </div> -->

        <!-- Submit Button -->
        <button
          type="submit"
          :disabled="loading"
          class="btn-primary w-full h-12 flex items-center justify-center text-base font-medium"
        >
          <svg
            v-if="loading"
            class="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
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
          <span v-if="!loading">Sign in</span>
          <span v-else>Signing in...</span>
        </button>
      </form>

      <!-- Divider -->
      <div class="relative">
        <div class="absolute inset-0 flex items-center">
          <div
            class="w-full border-t border-gray-100 dark:border-gray-600"
          ></div>
        </div>
        <div class="relative flex justify-center text-sm">
          <span
            class="px-3 bg-background-light dark:bg-background-dark text-gray-500 dark:text-gray-400"
            >or</span
          >
        </div>
      </div>

      <!-- Google Sign In -->
      <button
        @click="loginWithGoogle"
        :disabled="googleLoading"
        class="btn-secondary bg-white dark:bg-gray-800 w-full h-12 flex items-center justify-center space-x-3 border border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
      >
        <svg
          v-if="googleLoading"
          class="animate-spin h-5 w-5"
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
        <template v-else>
          <svg class="w-5 h-5" viewBox="0 0 24 24">
            <path
              fill="#4285F4"
              d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
            />
            <path
              fill="#34A853"
              d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
            />
            <path
              fill="#FBBC05"
              d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
            />
            <path
              fill="#EA4335"
              d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
            />
          </svg>
          <span class="font-medium">Continue with Google</span>
        </template>
      </button>
      <div v-if="errorMessage" class="mt-4 text-red-600 text-sm text-center">
        {{ errorMessage }}
      </div>
    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import RoleSelector from '../components/RoleSelector.vue';
import { IconEye, IconEyeOff } from '@tabler/icons-vue';

export default {
  name: 'LoginView',
  components: { RoleSelector, IconEye, IconEyeOff },
  data() {
    return {
      email: '',
      password: '',
      selectedRole: '',
      loading: false,
      googleLoading: false,
      showPassword: false,
      errorMessage: '',
    };
  },
  methods: {
    _handleLoginSuccess(authStore) {
      authStore.setRole(this.selectedRole);

      if (this.selectedRole === 'Support') {
        this.$router.push('/support-dashboard');
      } else if (this.selectedRole === 'HR') {
        this.$router.push('/jobs');
      } else {
        this.$router.push('/home');
      }
    },

    loginWithGoogle() {
      if (!this.selectedRole) {
      this.errorMessage = 'Please select a role.';
        return;
      }
      this.googleLoading = true;
      const authStore = useAuthStore();

      setTimeout(() => {
        const name =
          this.selectedRole === 'Support'
            ? 'Support Agent'
            : this.selectedRole === 'HR'
            ? 'HR Manager'
            : 'Google User';

        authStore.login({ name, email: 'user@gmail.com' });
        this._handleLoginSuccess(authStore);
      }, 1200);
    },

    handleLogin() {
      this.errorMessage = '';
      if (!this.email || !this.password) {
        this.errorMessage = 'Please fill in all fields.';
        return;
      }
      if (!this.selectedRole) {
        this.errorMessage = 'Please select a role.';
        return;
      }

      this.loading = true;
      const authStore = useAuthStore();

      setTimeout(() => {
        authStore.login({
          name:
            this.selectedRole === 'Support'
              ? 'Support Agent'
              : this.selectedRole === 'HR'
              ? 'HR Manager'
              : 'Applicant',
          email: this.email,
        });

        this._handleLoginSuccess(authStore);
      }, 1200);
    },
  },
};
</script>
