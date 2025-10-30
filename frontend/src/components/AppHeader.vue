<template>
  <header
    class="sticky top-0 z-10 bg-background-light/80 dark:bg-background-dark/80 backdrop-blur-sm"
  >
    <div
      class="flex items-center justify-between h-16 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8"
    >
      <div class="flex items-center">
        <router-link to="/" class="flex items-center">
          <svg
            class="w-8 h-8"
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
      <nav class="hidden md:flex items-center gap-8">
        <router-link
          v-if="authStore.isLoggedIn && !authStore.isSupport"
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary"
          to="/dashboard"
          >Dashboard</router-link
        >
        <router-link
          v-if="authStore.isLoggedIn && !authStore.isSupport"
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary"
          to="/jobs"
          >Jobs</router-link
        >
        <router-link
          v-if="authStore.isSupport"
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary"
          to="/support-dashboard"
          >Support Dashboard</router-link
        >
      </nav>
      <div v-if="!authStore.isLoggedIn" class="flex items-center gap-2">
        <router-link
          to="/login"
          class="px-4 py-2 bg-transparent text-primary border border-primary rounded-lg hover:bg-primary/10 transition-colors text-sm font-medium"
        >
          Log In
        </router-link>
        <router-link
          to="/register"
          class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors text-sm font-medium"
        >
          Sign Up
        </router-link>
      </div>
      <div v-else class="relative">
        <button
          ref="dropdownButton"
          @click="toggleDropdown"
          class="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
        >
          <div
            class="w-8 h-8 bg-primary text-white rounded-full flex items-center justify-center text-sm font-bold"
          >
            {{ authStore.userInitials }}
          </div>
          <ChevronDownIcon class="w-4 h-4 text-gray-600 dark:text-gray-400" />
        </button>
        <div
          ref="dropdown"
          v-show="dropdownOpen"
          @click.stop
          class="absolute right-0 mt-2 w-48 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 z-50"
        >
          <router-link
            v-if="!authStore.isSupport"
            to="/dashboard"
            @click="dropdownOpen = false"
            class="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <ViewGridIcon class="w-4 h-4" />
            Dashboard
          </router-link>
          <router-link
            v-if="!authStore.isSupport"
            :to="authStore.hasProfile ? '/profile' : '/profile-setup'"
            @click="dropdownOpen = false"
            class="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <UserIcon class="w-4 h-4" />
            Profile
          </router-link>
          <router-link
            v-if="authStore.isSupport"
            to="/support-dashboard"
            @click="dropdownOpen = false"
            class="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <ViewGridIcon class="w-4 h-4" />
            Support Dashboard
          </router-link>
          <button
            @click="logout"
            class="flex items-center gap-2 w-full text-left px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <LogoutIcon class="w-4 h-4" />
            Logout
          </button>
        </div>
      </div>
    </div>
  </header>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import {
  UserIcon,
  ArrowRightOnRectangleIcon as LogoutIcon,
  ChevronDownIcon,
  Squares2X2Icon as ViewGridIcon,
} from '@heroicons/vue/24/outline';

export default {
  name: 'AppHeader',
  components: {
    UserIcon,
    LogoutIcon,
    ChevronDownIcon,
    ViewGridIcon,
  },
  data() {
    return {
      dropdownOpen: false,
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
  },
  mounted() {
    document.addEventListener('click', this.handleClickOutside);
  },
  beforeUnmount() {
    document.removeEventListener('click', this.handleClickOutside);
  },
  methods: {
    toggleDropdown() {
      this.dropdownOpen = !this.dropdownOpen;
    },
    handleClickOutside(event) {
      if (
        this.dropdownOpen &&
        this.$refs.dropdown &&
        !this.$refs.dropdown.contains(event.target) &&
        !this.$refs.dropdownButton.contains(event.target)
      ) {
        this.dropdownOpen = false;
      }
    },
    logout() {
      this.authStore.logout();
      this.dropdownOpen = false;
      this.$router.push('/');
    },
  },
};
</script>
