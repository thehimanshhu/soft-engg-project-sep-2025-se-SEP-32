<template>
  <div
    class="bg-background-light dark:bg-background-dark font-display text-[#6c757d] min-h-screen flex items-center justify-center px-4 sm:px-6 lg:px-8"
  >
    <div class="max-w-md w-full space-y-8 relative">
    <div>
    <h2
    class="mt-6 text-center text-3xl font-extrabold text-gray-900 dark:text-white"
    >
    Sign in
    </h2>
        <p class="mt-4 text-center text-sm text-gray-600 dark:text-gray-400">
        Or
        <router-link
        to="/register"
        class="font-medium text-primary hover:text-primary/80"
        >
        Create a new account
        </router-link>
        </p>
        </div>
      <form
        ref="loginForm"
        class="mt-8 space-y-6"
        @submit.prevent="handleLogin"
      >
        <div class="space-y-4">
          <div>
            <label
              for="email"
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >Email address</label
            >
            <input
              id="email"
              type="email"
              v-model="email"
              placeholder="Enter your email"
              required
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            />
          </div>
          <div>
            <label
              for="password"
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >Password</label
            >
            <input
              id="password"
              type="password"
              v-model="password"
              placeholder="Enter your password"
              required
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            />
          </div>
        </div>

        <div class="flex items-center justify-between">
          <div class="flex items-center">
            <input
              id="remember-me"
              name="remember-me"
              type="checkbox"
              class="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
            />
            <label
              for="remember-me"
              class="ml-2 block text-sm text-gray-900 dark:text-gray-300"
              >Remember me</label
            >
          </div>

          <div class="text-sm">
            <a href="#" class="font-medium text-primary hover:text-primary/80"
              >Forgot your password?</a
            >
          </div>
        </div>



        <div>
          <button
            type="submit"
            :disabled="loading"
            class="w-full flex justify-center py-2 px-4 border border-transparent rounded-lg shadow-sm text-sm font-medium text-white bg-primary hover:bg-primary/90 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {{ loading ? 'Signing in...' : 'Sign in' }}
          </button>
        </div>
      </form>

    </div>

    <!-- Demo Popover Trigger -->
    <div class="fixed bottom-4 right-4 z-20">
      <button
        @click="showRoleSelector = !showRoleSelector"
        class="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 transition-colors"
        aria-label="Demo options"
      >
        <InformationCircleIcon class="w-5 h-5" />
      </button>
      <div
        v-show="showRoleSelector"
        class="absolute bottom-8 right-0 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg p-3 w-48"
        @click.stop
      >
        <p class="text-xs text-gray-600 dark:text-gray-400 mb-2 text-center">Demo Role</p>
        <div class="flex flex-col gap-1">
          <button
            @click="selectedRole = 'applicant'; showRoleSelector = false"
            :class="[
              'px-3 py-2 rounded-md text-sm font-medium transition-colors text-left',
              selectedRole === 'applicant'
                ? 'bg-primary text-white'
                : 'hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            ]"
          >
            Applicant
          </button>
          <button
            @click="selectedRole = 'hr'; showRoleSelector = false"
            :class="[
              'px-3 py-2 rounded-md text-sm font-medium transition-colors text-left',
              selectedRole === 'hr'
                ? 'bg-primary text-white'
                : 'hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            ]"
          >
            HR
          </button>
          <button
            @click="selectedRole = 'support'; showRoleSelector = false"
            :class="[
              'px-3 py-2 rounded-md text-sm font-medium transition-colors text-left',
              selectedRole === 'support'
                ? 'bg-primary text-white'
                : 'hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
            ]"
          >
            Support
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import { InformationCircleIcon } from '@heroicons/vue/24/outline';

export default {
  name: 'LoginView',
  components: {
    InformationCircleIcon,
  },
  data() {
    return {
      email: '',
      password: '',
      selectedRole: 'applicant',
      showRoleSelector: false,
      loading: false,
    };
  },
  methods: {
    handleLogin() {
      if (!this.$refs.loginForm.checkValidity()) {
        return;
      }
      this.loading = true;
      // Simulate login process
      setTimeout(() => {
        this.loading = false;
        const authStore = useAuthStore();
        authStore.login({ name: this.selectedRole === 'support' ? 'Support Agent' : this.selectedRole === 'hr' ? 'HR Manager' : 'Applicant', email: this.email });
        authStore.setRole(this.selectedRole);
        // Simulate successful login
        if (this.selectedRole === 'support') {
          this.$router.push('/support-dashboard');
        } else {
          this.$router.push('/profile-setup');
        }
      }, 1000);
    },
  },
};
</script>
