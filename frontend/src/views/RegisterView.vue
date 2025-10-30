<template>
  <div
    class="bg-background-light dark:bg-background-dark font-display text-[#6c757d] min-h-screen flex items-center justify-center px-4 sm:px-6 lg:px-8"
  >
    <div class="max-w-md w-full space-y-8">
      <div>
        <div class="flex justify-center">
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
        </div>
        <h2
          class="mt-6 text-center text-3xl font-extrabold text-gray-900 dark:text-white font-display leading-extra-tight tracking-extra-tight"
        >
          Create your account
        </h2>
        <p
          class="mt-2 text-center text-sm text-gray-600 dark:text-gray-400 font-sans leading-relaxed"
        >
          Already have an account?
          <router-link
            to="/login"
            class="font-medium text-primary hover:text-primary/80"
          >
            Sign in
          </router-link>
        </p>
      </div>
      <form
        ref="registerForm"
        class="mt-8 space-y-6"
        @submit.prevent="handleRegister"
      >
        <div class="space-y-4">
          <div>
            <label
              for="name"
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >Full Name</label
            >
            <input
              id="name"
              type="text"
              v-model="name"
              placeholder="Enter your full name"
              required
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            />
          </div>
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
              minlength="6"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            />
          </div>
          <div>
            <label
              for="confirmPassword"
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >Confirm Password</label
            >
            <input
              id="confirmPassword"
              type="password"
              v-model="confirmPassword"
              placeholder="Confirm your password"
              required
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            />
          </div>
        </div>

        <div class="flex items-center">
          <input
            id="terms"
            name="terms"
            type="checkbox"
            v-model="acceptTerms"
            class="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
          />
          <label
            for="terms"
            class="ml-2 block text-sm text-gray-900 dark:text-gray-300"
          >
            I agree to the
            <a href="#" class="text-primary hover:text-primary/80"
              >Terms and Conditions</a
            >
          </label>
        </div>

        <div>
          <button
            type="submit"
            :disabled="loading || !acceptTerms"
            class="btn-primary w-full"
          >
            {{ loading ? 'Creating account...' : 'Create account' }}
          </button>
        </div>

        <div class="mt-6">
          <div class="relative">
            <div class="absolute inset-0 flex items-center">
              <div
                class="w-full border-t border-gray-300 dark:border-gray-600"
              ></div>
            </div>
            <div class="relative flex justify-center text-sm">
              <span
                class="px-2 bg-background-light dark:bg-background-dark text-gray-500 dark:text-gray-400"
                >or</span
              >
            </div>
          </div>
          <div class="mt-6">
            <button
              @click="registerWithGoogle"
              class="flex justify-center items-center py-2 px-4 border border-gray-300 dark:border-gray-600 rounded-full bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-gray-500 transition-colors font-medium w-full"
            >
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
              <span class="ml-2">Continue with Google</span>
            </button>
          </div>
        </div>
        <div v-if="errorMessage" class="mt-4 text-red-600 text-sm text-center">
          {{ errorMessage }}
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
        <svg
          class="w-5 h-5"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
          ></path>
        </svg>
      </button>
      <div
        v-show="showRoleSelector"
        class="absolute bottom-8 right-0 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg p-3 w-48"
        @click.stop
      >
        <p class="text-xs text-gray-600 dark:text-gray-400 mb-2 text-center">
          Demo Role
        </p>
        <div class="flex flex-col gap-1">
          <button
            @click="
              selectedRole = 'applicant';
              showRoleSelector = false;
            "
            :class="[
              'px-3 py-2 rounded-md text-sm font-medium transition-colors text-left',
              selectedRole === 'applicant'
                ? 'bg-primary text-white'
                : 'hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300',
            ]"
          >
            Applicant
          </button>
          <button
            @click="
              selectedRole = 'hr';
              showRoleSelector = false;
            "
            :class="[
              'px-3 py-2 rounded-md text-sm font-medium transition-colors text-left',
              selectedRole === 'hr'
                ? 'bg-primary text-white'
                : 'hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300',
            ]"
          >
            HR
          </button>
          <button
            @click="
              selectedRole = 'support';
              showRoleSelector = false;
            "
            :class="[
              'px-3 py-2 rounded-md text-sm font-medium transition-colors text-left',
              selectedRole === 'support'
                ? 'bg-primary text-white'
                : 'hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300',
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

export default {
  name: 'RegisterView',
  data() {
    return {
      name: '',
      email: '',
      password: '',
      confirmPassword: '',
      acceptTerms: false,
      loading: false,
      errorMessage: '',
      selectedRole: 'hr',
      showRoleSelector: false,
    };
  },
  methods: {
    registerWithGoogle() {
      // Simulate Google register
      const authStore = useAuthStore();
      authStore.login({ name: 'Google User', email: 'user@gmail.com' });
      this.$router.push('/profile-setup');
    },
    handleRegister() {
      if (!this.$refs.registerForm.checkValidity()) {
        return;
      }
      if (this.password !== this.confirmPassword) {
        this.errorMessage = 'Passwords do not match.';
        return;
      }
      this.loading = true;
      // Simulate register process
      setTimeout(() => {
        this.loading = false;
        const authStore = useAuthStore();
        authStore.login({
          name:
            this.selectedRole === 'support'
              ? 'Support Agent'
              : this.selectedRole === 'hr'
              ? 'HR Manager'
              : this.name,
          email: this.email,
        });
        authStore.setRole(this.selectedRole);
        // Simulate successful registration
        if (this.selectedRole === 'support') {
          this.$router.push('/support-dashboard');
        } else if (this.selectedRole === 'hr') {
          this.$router.push('/jobs');
        } else {
          this.$router.push('/profile-setup');
        }
      }, 1000);
    },
  },
};
</script>
