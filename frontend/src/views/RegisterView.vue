<template>
  <div
    class="bg-background-light dark:bg-background-dark font-display text-[#6c757d] min-h-screen grid place-items-center px-4 sm:px-6 lg:px-8 py-24"
  >
    <div class="max-w-md w-full space-y-8 relative my-auto">
      <div>
        <router-link to="/" class="flex justify-center cursor-pointer">
          <svg
            class="w-10 h-10 overflow-visible"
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
        <h2 class="mt-6 text-center heading-1">Create your account</h2>
        <p class="mt-2 text-center text-sm text-body">
          Already have an account?
          <router-link to="/login" class="font-medium link">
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
          <div class="grid grid-cols-2 gap-4">
            <div>
              <input
                id="firstName"
                type="text"
                v-model="firstName"
                placeholder="First name"
                required
                class="input"
              />
            </div>
            <div>
              <input
                id="lastName"
                type="text"
                v-model="lastName"
                placeholder="Last name"
                required
                class="input"
              />
            </div>
          </div>
          <div>
            <input
              id="email"
              type="email"
              v-model="email"
              placeholder="Enter your email"
              required
              class="input"
            />
          </div>
          <div>
            <RoleSelector v-model="selectedRole" />
          </div>
          <div class="relative">
            <input
              id="password"
              :type="showPassword ? 'text' : 'password'"
              v-model="password"
              placeholder="Enter your password"
              required
              minlength="6"
              class="input pr-10"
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
          <div class="relative">
            <input
              id="confirmPassword"
              :type="showConfirmPassword ? 'text' : 'password'"
              v-model="confirmPassword"
              placeholder="Confirm your password"
              required
              class="input pr-10"
            />
            <button
              @click="showConfirmPassword = !showConfirmPassword"
              type="button"
              class="absolute inset-y-0 right-0 pr-3 flex items-center text-gray-400 hover:text-gray-600"
            >
              <IconEyeOff v-if="showConfirmPassword" class="h-5 w-5" />
              <IconEye v-else class="h-5 w-5" />
            </button>
          </div>
        </div>

        <!-- <div class="flex items-center">
          <input
            id="terms"
            name="terms"
            type="checkbox"
            v-model="acceptTerms"
            class="h-4 w-4 bg-gray-100 text-primary focus:ring-primary border-gray-300 dark:border-gray-600 rounded-full"
          />
          <label
            for="terms"
            class="ml-2 block text-sm text-gray-700 dark:text-gray-300"
          >
            I agree to the
            <a href="#" class="text-primary hover:text-primary/80"
              >Terms and Conditions</a
            >
          </label>
        </div> -->

        <div>
          <button
            type="submit"
            :disabled="loading"
            class="btn-primary w-full flex justify-center items-center"
          >
            <template v-if="loading">
              <svg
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
              Creating account...
            </template>
            <template v-else> Create account </template>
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
              :disabled="googleLoading"
              type="button"
              class="btn-secondary bg-white w-full flex justify-center items-center"
            >
              <template v-if="googleLoading">
                <svg
                  class="animate-spin -ml-1 mr-3 h-5 w-5"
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
                Signing in...
              </template>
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
                <span class="ml-2">Continue with Google</span>
              </template>
            </button>
          </div>
        </div>
        </form>
        </div>
        </div>
        </template>
<script>
import { useAuthStore } from '../stores/authStore';
import RoleSelector from '../components/RoleSelector.vue';
import { IconEye, IconEyeOff } from '@tabler/icons-vue';
import { toast } from 'vue-sonner';

export default {
  components: { RoleSelector, IconEye, IconEyeOff },
  name: 'RegisterView',
  data() {
    return {
      firstName: '',
      lastName: '',
      email: '',
      password: '',
      confirmPassword: '',
      acceptTerms: false,
      loading: false,
      googleLoading: false,
      selectedRole: '',
      showPassword: false,
      showConfirmPassword: false,
    };
  },
  methods: {
    _handleRegistrationSuccess(authStore) {
      // Validate that selected role matches user's actual role
      const userRole = authStore.user?.roles?.[0];
      const selectedRoleLower = this.selectedRole.toLowerCase();
      
      if (userRole && userRole.toLowerCase() !== selectedRoleLower) {
        toast.error(`Invalid role selection. Your account was created as ${userRole}, not ${this.selectedRole}.`);
        authStore.logout();
        return;
      }

      toast.success('Account created successfully!');

      if (this.selectedRole === 'Support') {
        this.$router.push('/support-dashboard');
      } else if (this.selectedRole === 'HR') {
        this.$router.push('/jobs');
      } else {
        this.$router.push('/profile-setup');
      }
    },

    registerWithGoogle() {
      if (!this.selectedRole) {
        toast.error('Please select a role.');
        return;
      }
      // Redirect to backend OAuth flow
      const backendUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000';
      window.location.href = `${backendUrl}/register/google/${this.selectedRole.toLowerCase()}`;
    },

    async handleRegister() {
      if (!this.$refs.registerForm.checkValidity()) {
        return;
      }
      if (this.password !== this.confirmPassword) {
        toast.error('Passwords do not match.');
        return;
      }
      if (!this.selectedRole) {
        toast.error('Please select a role.');
        return;
      }

      const authStore = useAuthStore();
      const fullName = this.firstName + ' ' + this.lastName;

      try {
        await authStore.registerUser(fullName, this.email, this.password, this.selectedRole);
        // After registration, login the user
        await authStore.loginWithCredentials(this.email, this.password);
        this._handleRegistrationSuccess(authStore);
      } catch (error) {
        toast.error(error.message || 'Registration failed. Please try again.');
      }
    },
  },
};
</script>
